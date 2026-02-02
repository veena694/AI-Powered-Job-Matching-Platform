from rest_framework import viewsets, status, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils.text import slugify
from django_filters.rest_framework import DjangoFilterBackend
from .models import Job, JobCategory, JobRecommendation, JobJobCategory
from .serializers import (
    JobListSerializer, JobDetailSerializer, JobCreateUpdateSerializer,
    JobCategorySerializer, JobRecommendationSerializer
)
import logging

logger = logging.getLogger(__name__)


class JobCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """View job categories"""
    queryset = JobCategory.objects.all()
    serializer_class = JobCategorySerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'


class JobViewSet(viewsets.ModelViewSet):
    """
    Job management and discovery
    - List and search jobs
    - Create and manage job postings
    - Get recommendations
    """
    queryset = Job.objects.filter(is_active=True).select_related('employer')
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['job_type', 'experience_level', 'location_type', 'location']
    search_fields = ['title', 'description', 'company_name', 'required_skills']
    ordering_fields = ['created_at', 'salary_max', 'salary_min']
    ordering = ['-created_at']
    lookup_field = 'id'
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return JobDetailSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return JobCreateUpdateSerializer
        return JobListSerializer
    
    def perform_create(self, serializer):
        """Create job with current user as employer"""
        if self.request.user.user_type != 'employer':
            raise permissions.PermissionDenied('Only employers can post jobs')
        
        job = serializer.save(
            employer=self.request.user,
            slug=slugify(serializer.validated_data['title'])
        )
        
        # Trigger AI embedding generation
        from ai_engine.tasks import generate_job_embeddings
        generate_job_embeddings.delay(str(job.id))
    
    def perform_update(self, serializer):
        """Update job only if user is the employer"""
        job = self.get_object()
        if job.employer != self.request.user:
            raise permissions.PermissionDenied('You can only edit your own job postings')
        
        serializer.save()
        
        # Regenerate embeddings
        from ai_engine.tasks import generate_job_embeddings
        generate_job_embeddings.delay(str(job.id))
    
    def perform_destroy(self, instance):
        """Soft delete by marking as inactive"""
        if instance.employer != self.request.user:
            raise permissions.PermissionDenied('You can only delete your own job postings')
        
        instance.is_active = False
        instance.save()
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_postings(self, request):
        """Get current user's job postings"""
        if request.user.user_type != 'employer':
            return Response(
                {'error': 'Only employers can view job postings'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        jobs = Job.objects.filter(employer=request.user).order_by('-created_at')
        serializer = JobListSerializer(jobs, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def recommendations(self, request):
        """Get AI-powered job recommendations"""
        if request.user.user_type != 'job_seeker':
            return Response(
                {'error': 'Only job seekers can get recommendations'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get recommendations
        recommendations = JobRecommendation.objects.filter(
            job_seeker=request.user,
            is_dismissed=False
        ).order_by('-match_score')[:20]
        
        serializer = JobRecommendationSerializer(recommendations, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def view_recommendation(self, request, id=None):
        """Mark recommendation as viewed"""
        try:
            recommendation = JobRecommendation.objects.get(
                job_seeker=request.user,
                job_id=id
            )
            recommendation.is_viewed = True
            recommendation.viewed_at = __import__('django.utils.timezone', fromlist=['now']).now()
            recommendation.save()
            
            return Response({'message': 'Recommendation marked as viewed'})
        except JobRecommendation.DoesNotExist:
            return Response(
                {'error': 'Recommendation not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def dismiss_recommendation(self, request, id=None):
        """Dismiss a job recommendation"""
        try:
            recommendation = JobRecommendation.objects.get(
                job_seeker=request.user,
                job_id=id
            )
            recommendation.is_dismissed = True
            recommendation.save()
            
            return Response({'message': 'Recommendation dismissed'})
        except JobRecommendation.DoesNotExist:
            return Response(
                {'error': 'Recommendation not found'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def mark_interested(self, request, id=None):
        """Mark job as interested"""
        try:
            recommendation = JobRecommendation.objects.get(
                job_seeker=request.user,
                job_id=id
            )
            recommendation.is_interested = True
            recommendation.save()
            
            return Response({'message': 'Marked as interested'})
        except JobRecommendation.DoesNotExist:
            return Response(
                {'error': 'Recommendation not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class JobRecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    """View job recommendations"""
    serializer_class = JobRecommendationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return JobRecommendation.objects.filter(
            job_seeker=self.request.user
        ).order_by('-match_score')
