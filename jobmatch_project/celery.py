import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobmatch_project.settings')

app = Celery('jobmatch_project')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Celery Beat Schedule
app.conf.beat_schedule = {
    'send-job-recommendations-daily': {
        'task': 'jobs.tasks.send_daily_recommendations',
        'schedule': crontab(hour=9, minute=0),  # 9 AM daily
    },
    'update-job-embeddings': {
        'task': 'ai_engine.tasks.update_job_embeddings',
        'schedule': crontab(hour=0, minute=0),  # Midnight daily
    },
}
