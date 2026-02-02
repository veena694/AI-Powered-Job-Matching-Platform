from celery import shared_task
from django.contrib.auth import get_user_model
from jobs.models import Job, JobRecommendation
from ai_engine.utils import generate_embeddings, calculate_match_score
import logging
import json

User = get_user_model()
logger = logging.getLogger(__name__)


@shared_task
def generate_job_embeddings(job_id):
    """Generate embeddings for a job description"""
    try:
        job = Job.objects.get(id=job_id)
        
        # Generate embeddings from job description
        embeddings = generate_embeddings(job.description)
        
        # Store as JSON
        job.description_embeddings = json.dumps(embeddings)
        job.save()
        
        logger.info(f"Embeddings generated for job: {job_id}")
        return True
    except Job.DoesNotExist:
        logger.error(f"Job not found: {job_id}")
        return False
    except Exception as e:
        logger.error(f"Error generating job embeddings: {str(e)}")
        return False


@shared_task
def update_job_embeddings():
    """Update embeddings for all jobs (scheduled task)"""
    try:
        jobs = Job.objects.filter(is_active=True)
        count = 0
        
        for job in jobs:
            generate_job_embeddings.delay(str(job.id))
            count += 1
        
        logger.info(f"Queued {count} jobs for embedding update")
        return count
    except Exception as e:
        logger.error(f"Error updating job embeddings: {str(e)}")
        return 0


@shared_task
def generate_recommendations_batch():
    """Generate recommendations for all job seekers with resumes"""
    try:
        from users.models import Resume
        
        resumes = Resume.objects.filter(is_parsed=True).select_related('user')
        count = 0
        
        for resume in resumes:
            user = resume.user
            if user.user_type == 'job_seeker':
                from jobs.tasks import generate_job_recommendations_for_user
                generate_job_recommendations_for_user.delay(str(user.id))
                count += 1
        
        logger.info(f"Queued recommendations for {count} users")
        return count
    except Exception as e:
        logger.error(f"Error generating batch recommendations: {str(e)}")
        return 0


@shared_task
def recalculate_match_scores(user_id=None):
    """Recalculate match scores for applications"""
    try:
        from users.models import JobApplication
        
        if user_id:
            applications = JobApplication.objects.filter(job_seeker_id=user_id)
        else:
            applications = JobApplication.objects.all()
        
        count = 0
        for application in applications:
            if hasattr(application.job_seeker, 'resume'):
                resume = application.job_seeker.resume
                if resume.is_parsed:
                    match_score = calculate_match_score(
                        resume.extracted_text,
                        application.job.description
                    )
                    application.match_score = match_score
                    application.save()
                    count += 1
        
        logger.info(f"Recalculated match scores for {count} applications")
        return count
    except Exception as e:
        logger.error(f"Error recalculating match scores: {str(e)}")
        return 0
