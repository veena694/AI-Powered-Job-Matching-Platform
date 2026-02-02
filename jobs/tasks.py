from celery import shared_task
from django.contrib.auth import get_user_model
from .models import Job, JobRecommendation
from notifications.models import Notification
from ai_engine.utils import calculate_match_score
import logging

User = get_user_model()
logger = logging.getLogger(__name__)


@shared_task
def parse_and_embed_resume(resume_id):
    """Parse resume and generate embeddings"""
    from users.models import Resume
    
    try:
        resume = Resume.objects.get(id=resume_id)
        from ai_engine.utils import parse_resume, generate_embeddings
        
        # Parse resume
        extracted_text = parse_resume(resume.resume_file.path)
        resume.extracted_text = extracted_text
        
        # Generate embeddings
        embeddings = generate_embeddings(extracted_text)
        resume.embeddings = str(embeddings)
        resume.is_parsed = True
        resume.save()
        
        logger.info(f"Resume parsed successfully: {resume_id}")
        return True
    except Exception as e:
        logger.error(f"Error parsing resume {resume_id}: {str(e)}")
        return False


@shared_task
def generate_job_recommendations_for_user(user_id):
    """Generate job recommendations for a specific user"""
    try:
        user = User.objects.get(id=user_id)
        
        if user.user_type != 'job_seeker' or not hasattr(user, 'resume'):
            return False
        
        if not user.resume.is_parsed:
            return False
        
        resume_text = user.resume.extracted_text
        jobs = Job.objects.filter(is_active=True)
        
        for job in jobs:
            # Check if recommendation already exists
            if JobRecommendation.objects.filter(job_seeker=user, job=job).exists():
                continue
            
            # Calculate match score
            match_score = calculate_match_score(resume_text, job.description)
            
            # Only create recommendations for high scores
            if match_score >= 60:
                JobRecommendation.objects.create(
                    job_seeker=user,
                    job=job,
                    match_score=match_score,
                    reason=f"Matched based on your skills and experience"
                )
        
        logger.info(f"Recommendations generated for user: {user_id}")
        return True
    except Exception as e:
        logger.error(f"Error generating recommendations for user {user_id}: {str(e)}")
        return False


@shared_task
def send_daily_recommendations():
    """Send daily job recommendations to all active job seekers"""
    try:
        job_seekers = User.objects.filter(
            user_type='job_seeker',
            is_active=True
        )
        
        for job_seeker in job_seekers:
            # Get top 5 unviewed recommendations
            recommendations = JobRecommendation.objects.filter(
                job_seeker=job_seeker,
                is_viewed=False,
                is_dismissed=False
            ).order_by('-match_score')[:5]
            
            if recommendations.exists():
                job_titles = ', '.join([r.job.title for r in recommendations])
                
                Notification.objects.create(
                    user=job_seeker,
                    title="Daily Job Recommendations",
                    message=f"Check out these jobs matching your profile: {job_titles}",
                    notification_type='recommendation'
                )
        
        logger.info("Daily recommendations sent")
        return True
    except Exception as e:
        logger.error(f"Error sending daily recommendations: {str(e)}")
        return False
