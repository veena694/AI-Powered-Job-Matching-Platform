from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import consumers
from .views import NotificationViewSet

router = DefaultRouter()
router.register('', NotificationViewSet, basename='notification')

urlpatterns = [
    path('', include(router.urls)),
]

# WebSocket routing
websocket_urlpatterns = [
    path('ws/notifications/<str:user_id>/', consumers.NotificationConsumer.as_asgi()),
]
