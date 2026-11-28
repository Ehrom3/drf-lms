from django.db import migrations, models


def clear_old_codes(apps, schema_editor):
    email_code = apps.get_model("accounts", "EmailCode")
    email_code.objects.using(schema_editor.connection.alias).all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_squashed_0002_alter_customuser_options_and_more"),
    ]

    operations = [
        migrations.RunPython(clear_old_codes, reverse_code=migrations.RunPython.noop),
        migrations.AddField(
            model_name="emailcode",
            name="code",
            field=models.CharField(default="", max_length=6),
            preserve_default=False,
        ),
        migrations.RemoveField(model_name="emailcode", name="code_hash"),
        migrations.RemoveField(model_name="emailcode", name="sent_at"),
        migrations.RemoveField(model_name="emailcode", name="expires_at"),
        migrations.RemoveField(model_name="emailcode", name="attempts"),
    ]
