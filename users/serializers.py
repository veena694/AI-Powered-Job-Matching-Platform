from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import UserProfile, Resume, SavedJob, JobApplication

User = get_user_model()


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('email', 'password', 'password_confirm', 'user_type', 'first_name', 'last_name')
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password': 'Passwords do not match'})
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            user_type=validated_data['user_type'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
        )
        UserProfile.objects.create(user=user)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_type = serializers.CharField(source='user.user_type', read_only=True)
    
    class Meta:
        model = UserProfile
        fields = (
            'id', 'user_email', 'user_type', 'bio', 'phone_number', 'location',
            'years_of_experience', 'skills', 'education', 'company_name',
            'company_size', 'company_website', 'profile_photo', 'created_at'
        )
        read_only_fields = ('id', 'created_at', 'user_email', 'user_type')


class ResumeSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    
    class Meta:
        model = Resume
        fields = ('id', 'user_email', 'resume_file', 'is_parsed', 'created_at')
        read_only_fields = ('id', 'created_at', 'extracted_text', 'embeddings', 'is_parsed')


class SavedJobSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source='job.title', read_only=True)
    job_company = serializers.CharField(source='job.company_name', read_only=True)
    job_id = serializers.UUIDField(source='job.id', read_only=True)
    
    class Meta:
        model = SavedJob
        fields = ('id', 'job_id', 'job_title', 'job_company', 'saved_at')
        read_only_fields = ('id', 'saved_at')


class JobApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source='job.title', read_only=True)
    company_name = serializers.CharField(source='job.company_name', read_only=True)
    applicant_name = serializers.CharField(source='job_seeker.get_full_name', read_only=True)
    
    class Meta:
        model = JobApplication
        fields = (
            'id', 'job_id', 'job_title', 'company_name', 'applicant_name',
            'status', 'cover_letter', 'match_score', 'applied_at'
        )
        read_only_fields = ('id', 'applied_at', 'match_score')


class UserDetailSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    resume = ResumeSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'email', 'user_type', 'first_name', 'last_name', 'profile', 'resume')
        read_only_fields = ('id', 'email', 'user_type')
