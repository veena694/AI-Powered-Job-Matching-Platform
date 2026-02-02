from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserRegistrationViewSet, UserProfileViewSet, ResumeViewSet, SavedJobViewSet, JobApplicationViewSet

router = DefaultRouter()
router.register('register', UserRegistrationViewSet, basename='register')
router.register('profile', UserProfileViewSet, basename='profile')
router.register('resume', ResumeViewSet, basename='resume')
router.register('saved-jobs', SavedJobViewSet, basename='saved-jobs')
router.register('applications', JobApplicationViewSet, basename='applications')

urlpatterns = [
    path('', include(router.urls)),
]
