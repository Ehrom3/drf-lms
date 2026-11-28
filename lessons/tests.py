from tempfile import TemporaryDirectory

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APITestCase

from accounts.models import CustomUser

from .models import Category, Courses, Purchase, Resourses


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class CourseTests(APITestCase):
    def setUp(self):
        self.author = CustomUser.objects.create_user("author", email="author@example.com")
        self.buyer = CustomUser.objects.create_user("buyer", email="buyer@example.com")
        self.admin = CustomUser.objects.create_user("admin", email="admin@example.com", is_staff=True)
        self.category = Category.objects.create(title="Programming")
        self.resource = Resourses.objects.create(title="Lesson", author=self.author, video="courses/video.mp4")
        self.course = self.create_course("Python basics", 40)

    def create_course(self, title, price, **kwargs):
        category = kwargs.pop("category", self.category)
        return Courses.objects.create(
            title=title, description="Learn Python", author=self.author,
            resourses=self.resource, category=category, price=price, **kwargs,
        )

    def test_only_admin_can_moderate_and_public_list_shows_approved(self):
        url = f"/api/course/{self.course.pk}/moderate/"
        detail_url = f"/api/course/{self.course.pk}/"
        self.assertEqual(self.client.get("/api/list/").data["count"], 0)
        self.assertEqual(self.client.get(detail_url).status_code, 401)
        self.client.force_authenticate(self.author)
        self.assertEqual(self.client.patch(url, {"status": "ACCEPTED"}).status_code, 403)

        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.patch(url, {"status": "REJECTED"}).status_code, 200)
        self.assertEqual(self.client.get("/api/list/").data["count"], 0)
        self.assertEqual(self.client.patch(url, {"status": "ACCEPTED"}).status_code, 200)
        self.assertEqual(self.client.get("/api/list/").data["count"], 1)

        self.client.force_authenticate(self.buyer)
        self.assertEqual(self.client.patch(detail_url, {"price": 1}).status_code, 403)
        self.assertEqual(self.client.get(f"/api/course/{self.course.pk}/video/").status_code, 404)

        self.client.force_authenticate(self.author)
        updated = self.client.patch(detail_url, {"price": 50, "status": "ACCEPTED"})
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["status"], "PENDING")

    def test_buy_course_and_show_it_in_profile(self):
        url = f"/api/course/{self.course.pk}/buy/"
        self.assertEqual(self.client.post(url).status_code, 401)
        self.client.force_authenticate(self.buyer)
        self.assertEqual(self.client.post(url).status_code, 404)

        Courses.objects.filter(pk=self.course.pk).update(status=Courses.Status.ACCEPTED)
        bought = self.client.post(url, {"price": 1})
        self.assertEqual(bought.status_code, 201)
        self.assertEqual(bought.data["paid_price"], 40)
        self.assertEqual(bought.data["balance"], 60)
        self.assertEqual(self.client.post(url).status_code, 400)

        expensive = self.create_course("Expensive", 70, status=Courses.Status.ACCEPTED)
        self.assertEqual(self.client.post(f"/api/course/{expensive.pk}/buy/").status_code, 400)
        self.assertEqual(Purchase.objects.count(), 1)
        self.buyer.refresh_from_db()
        self.assertEqual(self.buyer.balance, 60)
        profile = self.client.get("/profile/")
        self.assertEqual([course["id"] for course in profile.data["purchased_courses"]], [self.course.pk])

        self.client.force_authenticate(self.author)
        deletion = self.client.delete(f"/api/course/{self.course.pk}/")
        self.assertEqual(deletion.status_code, 400)
        self.assertTrue(Purchase.objects.filter(course=self.course, user=self.buyer).exists())

    def test_search_filter_sort_and_paginate(self):
        for price in range(20, 31):
            self.create_course(f"Django {price}", price, status=Courses.Status.ACCEPTED)
        design = Category.objects.create(title="Design")
        self.create_course("Django design", 50, status=Courses.Status.ACCEPTED, category=design)
        response = self.client.get("/api/list/", {
            "search": "Django", "category": self.category.pk,
            "ordering": "-price",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 11)
        self.assertEqual([course["price"] for course in response.data["results"]], list(range(30, 20, -1)))
        self.assertIsNotNone(response.data["next"])

    def test_video_can_be_downloaded_after_purchase(self):
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            self.client.force_authenticate(self.author)
            upload = self.client.post("/api/resourse/", {
                "title": "Video",
                "description": "Lesson video",
                "video": SimpleUploadedFile("lesson.mp4", b"test video"),
            }, format="multipart")
            self.assertEqual(upload.status_code, 201)
            self.assertNotIn("video", upload.data)
            submitted = self.client.post("/api/course/", {
                "title": "Video Course",
                "description": "Learn Python",
                "resourses": upload.data["id"],
                "category": self.category.pk,
                "price": 20,
                "status": "ACCEPTED",
            })
            self.assertEqual(submitted.status_code, 201)
            self.assertEqual(submitted.data["status"], "PENDING")
            course_id = submitted.data["id"]

            self.client.force_authenticate(self.admin)
            self.assertEqual(self.client.patch(f"/api/course/{course_id}/moderate/", {"status": "ACCEPTED"}).status_code, 200)
            self.client.force_authenticate(self.buyer)
            self.assertEqual(self.client.get(f"/api/resourse/{upload.data['id']}/").status_code, 404)
            self.assertEqual(self.client.get(f"/api/course/{course_id}/video/").status_code, 404)
            self.assertEqual(self.client.post(f"/api/course/{course_id}/buy/").status_code, 201)
            video = self.client.get(f"/api/course/{course_id}/video/")
            self.assertEqual(video.status_code, 200)
            self.assertEqual(b"".join(video.streaming_content), b"test video")
            video.close()
