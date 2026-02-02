# JobMatch AI-Powered Platform - Complete Setup Guide

## Project Overview
JobMatch is a production-ready Django REST API backend for an AI-powered job matching platform. It combines Django's robust backend with AI/ML for resume-to-job matching using NLP models.

### Key Features
- User authentication (Job Seekers & Employers) with JWT
- Job posting and management
- Resume parsing and embedding generation
- AI-powered job-to-resume matching (60%+ match required)
- Real-time notifications via WebSocket
- Daily job recommendations
- Advanced search and filtering
- Comprehensive admin dashboard

### Tech Stack
- **Backend**: Django 4.2 + Django REST Framework
- **Database**: PostgreSQL 15
- **Cache/Message Queue**: Redis 7
- **Task Queue**: Celery + Celery Beat
- **AI/ML**: scikit-learn, OpenAI (optional), TF-IDF embeddings
- **Real-time**: Django Channels + WebSocket
- **Authentication**: JWT + Django-Allauth
- **Documentation**: drf-spectacular (Swagger/ReDoc)

---

## Installation & Setup

### Prerequisites
- Python 3.11+
- Docker & Docker Compose (recommended) OR
- PostgreSQL 15
- Redis 7
- Virtual Environment

### Option 1: Setup with Docker Compose (Recommended)

```bash
# 1. Clone/Navigate to project
cd jobmatch_platform

# 2. Copy environment file
cp .env.example .env

# 3. Build and start containers
docker-compose up --build

# 4. In another terminal, run migrations
docker-compose exec web python manage.py migrate

# 5. Create superuser (admin)
docker-compose exec web python manage.py createsuperuser

# 6. Create initial job categories
docker-compose exec web python manage.py shell
>>> from jobs.models import JobCategory
>>> JobCategory.objects.create(name='Technology', slug='technology')
>>> JobCategory.objects.create(name='Finance', slug='finance')
>>> JobCategory.objects.create(name='Healthcare', slug='healthcare')
>>> JobCategory.objects.create(name='Education', slug='education')
```

**Access Points:**
- API: http://localhost:8000/api/
- Swagger Docs: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/
- Admin Panel: http://localhost:8000/admin/

### Option 2: Manual Setup (Development)

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy and configure .env
cp .env.example .env
# Edit .env with your settings

# 4. Install PostgreSQL and create database
# macOS: brew install postgresql
# Ubuntu: sudo apt-get install postgresql postgresql-contrib
# Windows: Download from https://www.postgresql.org/download/windows/

# Create database
createdb jobmatch_db -U postgres

# 5. Install Redis
# macOS: brew install redis
# Ubuntu: sudo apt-get install redis-server
# Windows: https://github.com/microsoftarchive/redis/releases

# 6. Run migrations
python manage.py migrate

# 7. Create superuser
python manage.py createsuperuser

# 8. Create initial data (categories, etc)
python manage.py shell
>>> from jobs.models import JobCategory
>>> JobCategory.objects.create(name='Technology', slug='technology')
>>> JobCategory.objects.create(name='Finance', slug='finance')

# 9. Start development servers (in separate terminals)

# Terminal 1: Django development server
python manage.py runserver

# Terminal 2: Celery worker
celery -A jobmatch_project worker -l info

# Terminal 3: Celery Beat (scheduler)
celery -A jobmatch_project beat -l info

# Terminal 4: Redis (if not running as service)
redis-server
```

---

## API Endpoints Overview

### Authentication
```
POST   /api/auth/registration/          Register new user
POST   /api/auth/login/                 Login (returns JWT token)
POST   /api/auth/logout/                Logout
POST   /api/auth/token/refresh/         Refresh JWT token
```

### User Management
```
GET    /api/users/profile/my_profile/   Get current user profile
PUT    /api/users/profile/my_profile/   Update profile
POST   /api/users/resume/upload/        Upload resume (PDF/DOCX)
GET    /api/users/resume/upload/        Get resume details
GET    /api/users/saved-jobs/list/      Get saved jobs
POST   /api/users/saved-jobs/save/      Save a job
DELETE /api/users/saved-jobs/unsave/    Remove saved job
GET    /api/users/applications/my_applications/  Get user's applications
POST   /api/users/applications/apply/   Apply for a job
```

### Job Management
```
GET    /api/jobs/                       List all active jobs
GET    /api/jobs/{id}/                  Get job details
POST   /api/jobs/                       Create job posting (employers only)
PUT    /api/jobs/{id}/                  Update job (owner only)
DELETE /api/jobs/{id}/                  Delete/deactivate job (owner only)
GET    /api/jobs/my_postings/           Get employer's job postings
GET    /api/jobs/recommendations/       Get personalized job recommendations
POST   /api/jobs/{id}/view_recommendation/      Mark recommendation as viewed
POST   /api/jobs/{id}/dismiss_recommendation/   Dismiss recommendation
POST   /api/jobs/{id}/mark_interested/          Mark job as interested
GET    /api/jobs/categories/            List job categories
```

### AI Analysis
```
POST   /api/ai/analysis/analyze_job_fit/        Analyze resume-job fit
GET    /api/ai/analysis/resume_analysis/        Analyze resume & extract skills
POST   /api/ai/analysis/compare_match_scores/   Compare match scores across jobs
```

### Notifications
```
GET    /api/notifications/list/         Get user's notifications
POST   /api/notifications/mark_read/    Mark notifications as read
POST   /api/notifications/mark_all_read/  Mark all as read
POST   /api/notifications/preferences/  Get/update notification preferences
DELETE /api/notifications/delete/       Delete notifications
```

---

## Usage Examples

### 1. User Registration
```bash
curl -X POST http://localhost:8000/api/auth/registration/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "jobseeker@example.com",
    "password": "securepassword123",
    "password_confirm": "securepassword123",
    "user_type": "job_seeker",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### 2. Upload Resume
```bash
curl -X POST http://localhost:8000/api/users/resume/upload/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "resume_file=@resume.pdf"
```

### 3. Get Job Recommendations
```bash
curl -X GET http://localhost:8000/api/jobs/recommendations/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 4. Analyze Job Fit
```bash
curl -X POST http://localhost:8000/api/ai/analysis/analyze_job_fit/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "job-uuid-here"
  }'
```

### 5. Apply for Job
```bash
curl -X POST http://localhost:8000/api/users/applications/apply/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": "job-uuid-here",
    "cover_letter": "I am interested in this position because..."
  }'
```

---

## WebSocket Real-Time Notifications

### Connect to Notifications
```javascript
// Frontend JavaScript
const userId = 'current-user-id';
const ws = new WebSocket(`ws://localhost:8000/ws/notifications/${userId}/`);

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('Notification:', data);
    // Handle notification display
};

ws.onopen = function(event) {
    ws.send(JSON.stringify({type: 'ping'}));
};
```

---

## Database Schema

### Key Models
1. **CustomUser** - User accounts (Job Seeker/Employer)
2. **UserProfile** - Extended user information
3. **Resume** - Resume documents with parsed text & embeddings
4. **Job** - Job postings with AI embeddings
5. **JobApplication** - Application tracking with match scores
6. **JobRecommendation** - AI-generated recommendations
7. **SavedJob** - Bookmarked jobs
8. **Notification** - User notifications
9. **NotificationPreference** - User notification settings

---

## Celery Tasks

### Async Background Tasks
```python
# Resume parsing & embedding generation
parse_and_embed_resume(resume_id)

# Generate job recommendations for user
generate_job_recommendations_for_user(user_id)

# Daily job recommendations email
send_daily_recommendations()

# Update job embeddings
update_job_embeddings()

# Recalculate match scores
recalculate_match_scores(user_id=None)
```

### Scheduled Tasks (Celery Beat)
- **9 AM Daily**: Send daily recommendations to all active job seekers
- **Midnight Daily**: Update job embeddings for search optimization

---

## AI/ML Features

### Match Score Calculation (Hybrid)
1. **TF-IDF Similarity** (60% weight) - Fast, free, effective
   - Extracts key terms from resume and job description
   - Compares using cosine similarity
   - Works offline

2. **OpenAI Embeddings** (40% weight) - Semantic understanding
   - Uses text-embedding-ada-002 model
   - Understands context and meaning
   - Optional (requires API key)

### Final Score = (TF-IDF × 0.6) + (Semantic × 0.4)
- **80+**: Excellent match
- **60-79**: Good match
- **40-59**: Fair match
- **<40**: Poor match

### Resume Parsing
- Extracts text from PDF and DOCX documents
- Automatically generates TF-IDF embeddings
- Extracts key skills and experience

---

## Database Migrations

```bash
# Create new migration
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Revert to previous state
python manage.py migrate app_name 0001

# Show migration status
python manage.py showmigrations
```

---

## Admin Dashboard

Access at: http://localhost:8000/admin/

**Default superuser**: Use credentials created with `createsuperuser` command

### Manage:
- Users (Custom user model with job seeker/employer types)
- Job postings and categories
- Applications and recommendations
- Notifications and preferences
- View statistics and analytics

---

## Environment Variables

Create `.env` file (copy from `.env.example`):

```env
# Core
DEBUG=False  # Set to True for development
SECRET_KEY=your-very-secure-secret-key-change-this
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DB_ENGINE=django.db.backends.postgresql
DB_NAME=jobmatch_db
DB_USER=jobmatch_user
DB_PASSWORD=secure_password_here
DB_HOST=localhost
DB_PORT=5432

# Redis/Celery
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0

# OpenAI (optional)
OPENAI_API_KEY=sk-your-openai-api-key

# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-specific-password
```

---

## Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test users

# Run with coverage
pip install coverage
coverage run --source='.' manage.py test
coverage report
```

---

## Deployment

### Production Checklist
- [ ] Set `DEBUG=False`
- [ ] Configure strong `SECRET_KEY`
- [ ] Set up PostgreSQL production database
- [ ] Configure Redis with password authentication
- [ ] Set up SSL/HTTPS certificates
- [ ] Configure static file serving (AWS S3, CloudFront)
- [ ] Set up email service (SendGrid, AWS SES)
- [ ] Configure OpenAI API key (optional)
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy
- [ ] Run security checks: `python manage.py check --deploy`

### Deploy with Gunicorn & Nginx

```bash
# Collect static files
python manage.py collectstatic --noinput

# Run with Gunicorn
gunicorn jobmatch_project.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers 4 \
  --worker-class sync \
  --timeout 60
```

### Heroku Deployment
```bash
heroku create jobmatch-app
heroku addons:create heroku-postgresql:standard-0
heroku addons:create heroku-redis:premium-0
git push heroku main
heroku run python manage.py migrate
```

---

## Troubleshooting

### Issue: Import errors
**Solution**: Make sure all apps are in INSTALLED_APPS in settings.py

### Issue: Database connection error
**Solution**: Verify PostgreSQL is running and credentials in .env are correct
```bash
psql -U jobmatch_user -d jobmatch_db  # Test connection
```

### Issue: Celery tasks not running
**Solution**: Verify Redis is running
```bash
redis-cli ping  # Should return PONG
```

### Issue: Static files not loading
**Solution**: Run collectstatic
```bash
python manage.py collectstatic --noinput
```

### Issue: Resume parsing fails
**Solution**: Ensure file format is correct (PDF or DOCX) and file size is reasonable (<5MB)

---

## Performance Optimization

1. **Database Indexing** - Already configured in models
2. **Pagination** - Default 20 items per page
3. **Caching** - Redis configured for session/cache
4. **Async Tasks** - CPU-intensive tasks run in Celery
5. **Connection Pooling** - Configured in Django settings

---

## Security Features

- JWT authentication with refresh tokens
- CORS configuration
- CSRF protection
- Password hashing with Django's built-in system
- Email verification (optional)
- Rate limiting ready (install django-ratelimit)
- SQL injection protection (ORM usage)
- XSS protection

---

## Monitoring & Logging

Logs are written to `logs/django.log`

```python
# In your code
import logging
logger = logging.getLogger(__name__)
logger.info('User registered')
logger.error('Error parsing resume')
```

---

## Support & Additional Resources

- Django Documentation: https://docs.djangoproject.com/
- Django REST Framework: https://www.django-rest-framework.org/
- Celery Documentation: https://docs.celeryproject.org/
- scikit-learn: https://scikit-learn.org/
- OpenAI API: https://platform.openai.com/docs/

---

## License
MIT License

## Author
JobMatch AI Platform Team
