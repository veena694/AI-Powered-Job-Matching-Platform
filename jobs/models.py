from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class Job(models.Model):
    EXPERIENCE_LEVEL_CHOICES = (
        ('entry', 'Entry Level'),
        ('junior', 'Junior'),
        ('mid', 'Mid-Level'),
        ('senior', 'Senior'),
        ('lead', 'Lead'),
        ('executive', 'Executive'),
    )
    
    JOB_TYPE_CHOICES = (
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('freelance', 'Freelance'),
        ('internship', 'Internship'),
    )
    
    LOCATION_TYPE_CHOICES = (
        ('onsite', 'On-site'),
        ('remote', 'Remote'),
        ('hybrid', 'Hybrid'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jobs')
    
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    requirements = models.TextField()
    responsibilities = models.TextField()
    
    # Job Details
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES)
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_LEVEL_CHOICES)
    location_type = models.CharField(max_length=20, choices=LOCATION_TYPE_CHOICES)
    location = models.CharField(max_length=255)
    
    # Salary
    salary_min = models.IntegerField(null=True, blank=True)
    salary_max = models.IntegerField(null=True, blank=True)
    currency = models.CharField(max_length=10, default='INR')
    
    # Skills Required
    required_skills = models.TextField(help_text="Comma-separated skills")
    preferred_skills = models.TextField(blank=True, null=True, help_text="Comma-separated skills")
    
    # Company Info
    company_name = models.CharField(max_length=255)
    company_logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    
    # AI Features
    description_embeddings = models.TextField(
        blank=True,
        null=True,
        help_text="JSON string of embeddings for AI matching"
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deadline = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Job"
        verbose_name_plural = "Jobs"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['is_active', '-created_at']),
            models.Index(fields=['employer']),
            models.Index(fields=['experience_level']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.company_name}"


class JobCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Job Category"
        verbose_name_plural = "Job Categories"
    
    def __str__(self):
        return self.name


class JobJobCategory(models.Model):
    """Through model for Job to Category relationship"""
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='categories')
    category = models.ForeignKey(JobCategory, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ('job', 'category')
    
    def __str__(self):
        return f"{self.job.title} - {self.category.name}"


class JobRecommendation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job_seeker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_recommendations')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='recommended_to')
    
    match_score = models.FloatField(help_text="AI-calculated match score (0-100)")
    reason = models.TextField(blank=True, null=True, help_text="Why this job was recommended")
    
    is_viewed = models.BooleanField(default=False)
    is_interested = models.BooleanField(default=False)
    is_dismissed = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    viewed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ('job_seeker', 'job')
        verbose_name = "Job Recommendation"
        verbose_name_plural = "Job Recommendations"
        ordering = ['-match_score']
    
    def __str__(self):
        return f"{self.job_seeker.email} - {self.job.title} ({self.match_score}%)"
