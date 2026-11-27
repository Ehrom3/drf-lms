from rest_framework import serializers
from django.contrib.auth.models import User

class RegisterSerializers(serializers.ModelSerializer):
    email = serializers.CharField(write_only = True)
    password = serializers.CharField(write_only = True)
    password2 = serializers.CharField(write_only = True)
    
    class Meta:
        model = User
        fields = ['username', 'email' ,'password', 'password2']
        
    def validate(self, attrs):
        if attrs ['password'] != attrs['password2']:
            raise serializers.ValidationError({'password2':'Is not correct'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user
    
class LoginSerializers(serializers.ModelSerializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only = True)
    
class RefreshSerializers(serializers.ModelSerializer):
    refresh = serializers.CharField()    

class LogoutSerializers(serializers.ModelSerializer):
    refresh = serializers.CharField()
    