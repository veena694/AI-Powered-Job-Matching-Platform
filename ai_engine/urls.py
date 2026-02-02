from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AIAnalysisViewSet

router = DefaultRouter()
router.register('analysis', AIAnalysisViewSet, basename='analysis')

urlpatterns = [
    path('', include(router.urls)),
]
