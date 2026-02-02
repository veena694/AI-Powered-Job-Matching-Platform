from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from ai_engine.utils import calculate_match_score, find_skill_gaps, extract_keywords
import logging

User = get_user_model()
logger = logging.getLogger(__name__)


class AIAnalysisViewSet(viewsets.ViewSet):
    """AI-powered analysis endpoints"""
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def analyze_job_fit(self, request):
        """
        Analyze how well a user fits a specific job
        POST data: { job_id: uuid }
        """
        job_id = request.data.get('job_id')
        
        if not job_id:
            return Response(
                {'error': 'job_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from jobs.models import Job
            job = Job.objects.get(id=job_id)
            
            # Get user's resume
            if not hasattr(request.user, 'resume'):
                return Response(
                    {'error': 'No resume found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            resume = request.user.resume
            
            if not resume.is_parsed:
                return Response(
                    {'error': 'Resume not parsed yet'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Calculate match score
            match_score = calculate_match_score(
                resume.extracted_text,
                job.description
            )
            
            # Find skill gaps
            matched_skills, missing_skills = find_skill_gaps(
                resume.extracted_text,
                job.requirements
            )
            
            return Response({
                'job_id': str(job.id),
                'job_title': job.title,
                'match_score': round(match_score, 2),
                'match_percentage': f"{round(match_score)}%",
                'matched_skills': matched_skills[:10],
                'missing_skills': missing_skills[:10],
                'analysis': {
                    'total_matched': len(matched_skills),
                    'total_missing': len(missing_skills),
                    'match_level': self._get_match_level(match_score)
                }
            })
        except Exception as e:
            logger.error(f"Error analyzing job fit: {str(e)}")
            return Response(
                {'error': 'Error analyzing job fit'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def resume_analysis(self, request):
        """
        Analyze user's resume and extract key information
        """
        if not hasattr(request.user, 'resume'):
            return Response(
                {'error': 'No resume found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        resume = request.user.resume
        
        if not resume.is_parsed:
            return Response(
                {'error': 'Resume not parsed yet'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Extract keywords
            keywords = extract_keywords(resume.extracted_text, num_keywords=15)
            
            return Response({
                'resume_id': str(resume.id),
                'is_parsed': resume.is_parsed,
                'key_skills': keywords,
                'total_characters': len(resume.extracted_text),
                'created_at': resume.created_at,
                'updated_at': resume.updated_at
            })
        except Exception as e:
            logger.error(f"Error analyzing resume: {str(e)}")
            return Response(
                {'error': 'Error analyzing resume'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def compare_match_scores(self, request):
        """
        Compare match scores across multiple jobs
        POST data: { job_ids: [uuid, uuid, ...] }
        """
        job_ids = request.data.get('job_ids', [])
        
        if not job_ids:
            return Response(
                {'error': 'job_ids array is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not hasattr(request.user, 'resume'):
            return Response(
                {'error': 'No resume found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        resume = request.user.resume
        
        if not resume.is_parsed:
            return Response(
                {'error': 'Resume not parsed yet'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            from jobs.models import Job
            
            results = []
            jobs = Job.objects.filter(id__in=job_ids)
            
            for job in jobs:
                match_score = calculate_match_score(
                    resume.extracted_text,
                    job.description
                )
                results.append({
                    'job_id': str(job.id),
                    'job_title': job.title,
                    'company': job.company_name,
                    'match_score': round(match_score, 2),
                    'match_level': self._get_match_level(match_score)
                })
            
            # Sort by match score
            results.sort(key=lambda x: x['match_score'], reverse=True)
            
            return Response({
                'total_jobs': len(results),
                'results': results,
                'best_match': results[0] if results else None
            })
        except Exception as e:
            logger.error(f"Error comparing match scores: {str(e)}")
            return Response(
                {'error': 'Error comparing match scores'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @staticmethod
    def _get_match_level(score: float) -> str:
        """Determine match level based on score"""
        if score >= 80:
            return 'Excellent'
        elif score >= 60:
            return 'Good'
        elif score >= 40:
            return 'Fair'
        else:
            return 'Poor'
