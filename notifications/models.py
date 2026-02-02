from django.db import models
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('application', 'Application Update'),
        ('recommendation', 'Job Recommendation'),
        ('message', 'Message'),
        ('system', 'System'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    
    # Related object IDs
    related_job_id = models.UUIDField(null=True, blank=True)
    related_application_id = models.UUIDField(null=True, blank=True)
    
    is_read = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.email}"


class NotificationPreference(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='notification_preference')
    
    # Email Notifications
    email_job_recommendations = models.BooleanField(default=True)
    email_application_updates = models.BooleanField(default=True)
    email_messages = models.BooleanField(default=True)
    email_weekly_digest = models.BooleanField(default=True)
    
    # Push Notifications
    push_job_recommendations = models.BooleanField(default=True)
    push_application_updates = models.BooleanField(default=True)
    push_messages = models.BooleanField(default=True)
    
    # In-app Notifications
    inapp_all = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Notification Preference"
        verbose_name_plural = "Notification Preferences"
    
    def __str__(self):
        return f"Notification Preferences - {self.user.email}"
