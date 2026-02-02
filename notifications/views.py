from rest_framework import serializers, viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Notification, NotificationPreference
from django.utils import timezone


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'title', 'message', 'notification_type', 'is_read', 'created_at')
        read_only_fields = ('id', 'created_at')


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationPreference
        fields = (
            'email_job_recommendations', 'email_application_updates',
            'email_messages', 'email_weekly_digest', 'push_job_recommendations',
            'push_application_updates', 'push_messages', 'inapp_all'
        )


class NotificationViewSet(viewsets.ViewSet):
    """Manage user notifications"""
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def list(self, request):
        """Get user's notifications"""
        notifications = Notification.objects.filter(user=request.user)
        
        # Filter by read status if specified
        unread_only = request.query_params.get('unread_only', 'false').lower() == 'true'
        if unread_only:
            notifications = notifications.filter(is_read=False)
        
        serializer = NotificationSerializer(notifications, many=True)
        return Response({
            'total': notifications.count(),
            'unread': notifications.filter(is_read=False).count(),
            'notifications': serializer.data
        })
    
    @action(detail=False, methods=['post'])
    def mark_read(self, request):
        """Mark notification(s) as read"""
        notification_ids = request.data.get('notification_ids', [])
        
        if not notification_ids:
            return Response(
                {'error': 'notification_ids is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        notifications = Notification.objects.filter(
            id__in=notification_ids,
            user=request.user
        )
        
        notifications.update(is_read=True, read_at=timezone.now())
        
        return Response({
            'message': f'{notifications.count()} notifications marked as read'
        })
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read"""
        notifications = Notification.objects.filter(
            user=request.user,
            is_read=False
        )
        
        count = notifications.count()
        notifications.update(is_read=True, read_at=timezone.now())
        
        return Response({
            'message': f'{count} notifications marked as read'
        })
    
    @action(detail=False, methods=['delete'])
    def delete(self, request):
        """Delete notification(s)"""
        notification_ids = request.data.get('notification_ids', [])
        
        if not notification_ids:
            return Response(
                {'error': 'notification_ids is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        deleted_count, _ = Notification.objects.filter(
            id__in=notification_ids,
            user=request.user
        ).delete()
        
        return Response({
            'message': f'{deleted_count} notifications deleted'
        })
    
    @action(detail=False, methods=['get', 'put', 'patch'])
    def preferences(self, request):
        """Get or update notification preferences"""
        try:
            preference = request.user.notification_preference
        except NotificationPreference.DoesNotExist:
            preference = NotificationPreference.objects.create(user=request.user)
        
        if request.method in ['PUT', 'PATCH']:
            serializer = NotificationPreferenceSerializer(
                preference,
                data=request.data,
                partial=(request.method == 'PATCH')
            )
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = NotificationPreferenceSerializer(preference)
        return Response(serializer.data)
