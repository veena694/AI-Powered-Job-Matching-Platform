from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import Notification, NotificationPreference
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

User = get_user_model()


@receiver(post_save, sender=Notification)
def send_websocket_notification(sender, instance, created, **kwargs):
    """Send notification via WebSocket when created"""
    if created:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f'notifications_{instance.user_id}',
            {
                'type': 'notification_message',
                'id': str(instance.id),
                'title': instance.title,
                'message': instance.message,
                'notification_type': instance.notification_type,
                'created_at': instance.created_at.isoformat()
            }
        )


@receiver(post_save, sender=User)
def create_notification_preference(sender, instance, created, **kwargs):
    """Create notification preferences when user is created"""
    if created:
        NotificationPreference.objects.get_or_create(user=instance)
