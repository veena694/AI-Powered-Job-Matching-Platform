from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.contrib.auth import get_user_model
from .models import UserProfile, Resume, SavedJob, JobApplication
from .serializers import (
    UserRegistrationSerializer, UserProfileSerializer, ResumeSerializer,
    SavedJobSerializer, JobApplicationSerializer, UserDetailSerializer
)
from ..jobs.models import Job
from ..ai_engine.utils import parse_resume, calculate_match_score
import logging

User = get_user_model()
logger = logging.getLogger(__name__)


class UserRegistrationViewSet(viewsets.ViewSet):
    """Handle user registration"""
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {
                    'email': user.email,
                    'user_type': user.user_type,
                    'message': 'Registration successful'
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileViewSet(viewsets.ViewSet):
    """Handle user profile operations"""
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get', 'put', 'patch'])
    def my_profile(self, request):
        """Get or update current user profile"""
        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            return Response(
                {'error': 'Profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if request.method in ['PUT', 'PATCH']:
            serializer = UserProfileSerializer(
                profile,
                data=request.data,
                partial=(request.method == 'PATCH')
            )
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)


class ResumeViewSet(viewsets.ViewSet):
    """Handle resume uploads and parsing"""
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)
    
    @action(detail=False, methods=['post', 'get'])
    def upload(self, request):
        """Upload or get resume"""
        if request.method == 'GET':
            try:
                resume = request.user.resume
                serializer = ResumeSerializer(resume)
                return Response(serializer.data)
            except Resume.DoesNotExist:
                return Response(
                    {'message': 'No resume uploaded'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        # POST - Upload resume
        if 'resume_file' not in request.FILES:
            return Response(
                {'error': 'No resume file provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            resume, created = Resume.objects.get_or_create(user=request.user)
            resume.resume_file = request.FILES['resume_file']
            resume.save()
            
            # Parse resume asynchronously
            from jobs.tasks import parse_and_embed_resume
            parse_and_embed_resume.delay(str(resume.id))
            
            return Response(
                ResumeSerializer(resume).data,
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
            )
        except Exception as e:
            logger.error(f"Resume upload error: {str(e)}")
            return Response(
                {'error': 'Failed to upload resume'},
                status=status.HTTP_400_BAD_REQUEST
            )


class SavedJobViewSet(viewsets.ViewSet):
    """Manage saved jobs"""
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def list(self, request):
        """Get all saved jobs"""
        saved_jobs = SavedJob.objects.filter(user=request.user).select_related('job')
        serializer = SavedJobSerializer(saved_jobs, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def save(self, request):
        """Save a job"""
        job_id = request.data.get('job_id')
        
        try:
            job = Job.objects.get(id=job_id)
            saved_job, created = SavedJob.objects.get_or_create(
                user=request.user,
                job=job
            )
            
            return Response(
                {'message': 'Job saved successfully' if created else 'Job already saved'},
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
            )
        except Job.DoesNotExist:
            return Response(
                {'error': 'Job not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['delete'])
    def unsave(self, request):
        """Remove saved job"""
        job_id = request.data.get('job_id')
        
        try:
            saved_job = SavedJob.objects.get(user=request.user, job_id=job_id)
            saved_job.delete()
            return Response({'message': 'Job removed from saved'})
        except SavedJob.DoesNotExist:
            return Response(
                {'error': 'Saved job not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class JobApplicationViewSet(viewsets.ViewSet):
    """Manage job applications"""
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def my_applications(self, request):
        """Get user's applications"""
        applications = JobApplication.objects.filter(
            job_seeker=request.user
        ).select_related('job')
        serializer = JobApplicationSerializer(applications, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def apply(self, request):
        """Apply for a job"""
        job_id = request.data.get('job_id')
        cover_letter = request.data.get('cover_letter', '')
        
        if not job_id:
            return Response(
                {'error': 'Job ID required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            job = Job.objects.get(id=job_id)
            
            # Check if already applied
            existing = JobApplication.objects.filter(
                job_seeker=request.user,
                job=job
            ).exists()
            
            if existing:
                return Response(
                    {'error': 'Already applied to this job'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Calculate match score
            match_score = 0.0
            if hasattr(request.user, 'resume') and request.user.resume.is_parsed:
                match_score = calculate_match_score(
                    request.user.resume.extracted_text,
                    job.description
                )
            
            application = JobApplication.objects.create(
                job_seeker=request.user,
                job=job,
                cover_letter=cover_letter,
                match_score=match_score
            )
            
            return Response(
                JobApplicationSerializer(application).data,
                status=status.HTTP_201_CREATED
            )
        except Job.DoesNotExist:
            return Response(
                {'error': 'Job not found'},
                status=status.HTTP_404_NOT_FOUND
            )
