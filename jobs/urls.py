from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import JobViewSet, JobCategoryViewSet, JobRecommendationViewSet

router = DefaultRouter()
router.register('', JobViewSet, basename='job')
router.register('categories', JobCategoryViewSet, basename='category')
router.register('recommendations', JobRecommendationViewSet, basename='recommendation')

urlpatterns = [
    path('', include(router.urls)),
]
