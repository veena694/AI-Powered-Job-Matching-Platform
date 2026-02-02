from rest_framework import serializers
from .models import Job, JobCategory, JobRecommendation, JobJobCategory


class JobCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = JobCategory
        fields = ('id', 'name', 'slug')


class JobListSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(read_only=True)
    categories = JobCategorySerializer(read_only=True, many=True)
    
    class Meta:
        model = Job
        fields = (
            'id', 'title', 'company_name', 'location', 'job_type',
            'experience_level', 'salary_min', 'salary_max', 'currency',
            'categories', 'is_featured', 'created_at'
        )


class JobDetailSerializer(serializers.ModelSerializer):
    categories = JobCategorySerializer(read_only=True, many=True)
    employer_name = serializers.CharField(source='employer.get_full_name', read_only=True)
    employer_email = serializers.EmailField(source='employer.email', read_only=True)
    
    class Meta:
        model = Job
        fields = (
            'id', 'title', 'slug', 'description', 'requirements', 'responsibilities',
            'job_type', 'experience_level', 'location_type', 'location',
            'salary_min', 'salary_max', 'currency', 'required_skills',
            'preferred_skills', 'company_name', 'company_logo', 'categories',
            'employer_name', 'employer_email', 'is_active', 'is_featured',
            'created_at', 'updated_at', 'deadline'
        )
        read_only_fields = ('id', 'slug', 'created_at', 'updated_at')


class JobCreateUpdateSerializer(serializers.ModelSerializer):
    categories = serializers.PrimaryKeyRelatedField(
        queryset=JobCategory.objects.all(),
        many=True,
        write_only=True
    )
    
    class Meta:
        model = Job
        fields = (
            'title', 'description', 'requirements', 'responsibilities',
            'job_type', 'experience_level', 'location_type', 'location',
            'salary_min', 'salary_max', 'currency', 'required_skills',
            'preferred_skills', 'company_name', 'company_logo', 'categories',
            'deadline'
        )
    
    def create(self, validated_data):
        categories = validated_data.pop('categories', [])
        job = Job.objects.create(**validated_data)
        
        for category in categories:
            JobJobCategory.objects.create(job=job, category=category)
        
        return job
    
    def update(self, instance, validated_data):
        categories = validated_data.pop('categories', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if categories is not None:
            instance.categories.clear()
            for category in categories:
                JobJobCategory.objects.create(job=instance, category=category)
        
        return instance


class JobRecommendationSerializer(serializers.ModelSerializer):
    job = JobListSerializer(read_only=True)
    
    class Meta:
        model = JobRecommendation
        fields = (
            'id', 'job', 'match_score', 'reason', 'is_viewed',
            'is_interested', 'is_dismissed', 'created_at'
        )
        read_only_fields = ('id', 'created_at')
