# JobMatch API Documentation

## Base URL
```
http://localhost:8000/api/
```

## Authentication
All requests (except registration and public endpoints) require a JWT token in the header:
```
Authorization: Bearer {your_jwt_token}
```

---

## 1. Authentication Endpoints

### Register
```http
POST /auth/registration/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123",
  "password_confirm": "securepassword123",
  "user_type": "job_seeker",  # or "employer"
  "first_name": "John",
  "last_name": "Doe"
}

Response (201):
{
  "email": "user@example.com",
  "user_type": "job_seeker",
  "message": "Registration successful"
}
```

### Login
```http
POST /auth/login/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}

Response (200):
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "user_type": "job_seeker"
  }
}
```

### Refresh Token
```http
POST /auth/token/refresh/
Content-Type: application/json

{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}

Response (200):
{
  "access": "new_access_token"
}
```

---

## 2. User Profile Endpoints

### Get Current User Profile
```http
GET /users/profile/my_profile/
Authorization: Bearer {token}

Response (200):
{
  "id": "uuid",
  "user_email": "user@example.com",
  "user_type": "job_seeker",
  "bio": "Experienced software engineer",
  "phone_number": "+1234567890",
  "location": "San Francisco, CA",
  "years_of_experience": 5,
  "skills": "Python, Django, React, PostgreSQL",
  "education": "BS Computer Science",
  "profile_photo": null,
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Update Profile
```http
PUT /users/profile/my_profile/
Authorization: Bearer {token}
Content-Type: application/json

{
  "bio": "Updated bio",
  "years_of_experience": 6,
  "location": "New York, NY"
}

Response (200):
{
  "id": "uuid",
  "user_email": "user@example.com",
  ...
}
```

---

## 3. Resume Management

### Upload Resume
```http
POST /users/resume/upload/
Authorization: Bearer {token}
Content-Type: multipart/form-data

Form Data:
  resume_file: (binary file - PDF or DOCX)

Response (201):
{
  "id": "uuid",
  "user_email": "user@example.com",
  "resume_file": "/media/resumes/resume_abc123.pdf",
  "is_parsed": true,
  "created_at": "2024-01-15T11:00:00Z"
}
```

### Get Resume
```http
GET /users/resume/upload/
Authorization: Bearer {token}

Response (200):
{
  "id": "uuid",
  "user_email": "user@example.com",
  "resume_file": "/media/resumes/resume_abc123.pdf",
  "is_parsed": true,
  "created_at": "2024-01-15T11:00:00Z"
}
```

---

## 4. Job Management

### List All Active Jobs (Public)
```http
GET /jobs/?page=1&job_type=full_time&experience_level=mid&location=New%20York

Query Parameters:
  - page: Pagination page number (default 1)
  - job_type: full_time, part_time, contract, freelance, internship
  - experience_level: entry, junior, mid, senior, lead, executive
  - location_type: onsite, remote, hybrid
  - location: City/Region
  - search: Search in title, description, company name

Response (200):
{
  "count": 45,
  "next": "http://localhost:8000/api/jobs/?page=2",
  "previous": null,
  "results": [
    {
      "id": "uuid",
      "title": "Senior Python Developer",
      "company_name": "Tech Corp",
      "location": "New York, NY",
      "job_type": "full_time",
      "experience_level": "senior",
      "salary_min": 120000,
      "salary_max": 150000,
      "currency": "USD",
      "categories": [
        {"id": "uuid", "name": "Technology", "slug": "technology"}
      ],
      "is_featured": true,
      "created_at": "2024-01-10T09:00:00Z"
    }
  ]
}
```

### Get Job Details
```http
GET /jobs/{job_id}/
Authorization: Bearer {token} (optional)

Response (200):
{
  "id": "uuid",
  "title": "Senior Python Developer",
  "slug": "senior-python-developer",
  "description": "We are looking for...",
  "requirements": "5+ years experience with Python...",
  "responsibilities": "Design and develop APIs...",
  "job_type": "full_time",
  "experience_level": "senior",
  "location_type": "hybrid",
  "location": "New York, NY",
  "salary_min": 120000,
  "salary_max": 150000,
  "currency": "USD",
  "required_skills": "Python, Django, PostgreSQL, REST APIs",
  "preferred_skills": "AWS, Docker, Kubernetes",
  "company_name": "Tech Corp",
  "company_logo": "/media/logos/tech_corp.png",
  "categories": [...],
  "employer_name": "John Smith",
  "employer_email": "employer@techcorp.com",
  "is_active": true,
  "is_featured": true,
  "created_at": "2024-01-10T09:00:00Z",
  "updated_at": "2024-01-12T14:30:00Z",
  "deadline": "2024-02-15T23:59:59Z"
}
```

### Create Job Posting (Employers Only)
```http
POST /jobs/
Authorization: Bearer {token}
Content-Type: application/json

{
  "title": "Senior Python Developer",
  "description": "We are looking for experienced Python developers...",
  "requirements": "5+ years experience, strong Django knowledge",
  "responsibilities": "Design and develop REST APIs, mentor junior developers",
  "job_type": "full_time",
  "experience_level": "senior",
  "location_type": "hybrid",
  "location": "New York, NY",
  "salary_min": 120000,
  "salary_max": 150000,
  "currency": "USD",
  "required_skills": "Python, Django, PostgreSQL, REST APIs",
  "preferred_skills": "AWS, Docker, Kubernetes",
  "company_name": "Tech Corp",
  "deadline": "2024-02-15T23:59:59Z",
  "categories": ["tech-uuid", "backend-uuid"]
}

Response (201):
{
  "id": "uuid",
  "title": "Senior Python Developer",
  "slug": "senior-python-developer",
  ...
}
```

### Update Job (Owner Only)
```http
PUT /jobs/{job_id}/
Authorization: Bearer {token}
Content-Type: application/json

{
  "title": "Updated title",
  "salary_max": 160000
  # ... other fields
}

Response (200):
{
  ...
}
```

### Delete Job (Owner Only)
```http
DELETE /jobs/{job_id}/
Authorization: Bearer {token}

Response (204): No content
```

### Get Employer's Job Postings
```http
GET /jobs/my_postings/
Authorization: Bearer {token}

Response (200):
{
  "results": [...]
}
```

---

## 5. Job Recommendations

### Get Personalized Recommendations
```http
GET /jobs/recommendations/
Authorization: Bearer {token}

Response (200):
{
  "results": [
    {
      "id": "uuid",
      "job": {
        "id": "uuid",
        "title": "Python Developer",
        "company_name": "Tech Corp",
        "location": "Remote",
        ...
      },
      "match_score": 87.5,
      "reason": "Matched based on your Python and Django skills",
      "is_viewed": false,
      "is_interested": false,
      "is_dismissed": false,
      "created_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

### Mark Recommendation as Viewed
```http
POST /jobs/{job_id}/view_recommendation/
Authorization: Bearer {token}

Response (200):
{
  "message": "Recommendation marked as viewed"
}
```

### Dismiss Recommendation
```http
POST /jobs/{job_id}/dismiss_recommendation/
Authorization: Bearer {token}

Response (200):
{
  "message": "Recommendation dismissed"
}
```

### Mark Job as Interested
```http
POST /jobs/{job_id}/mark_interested/
Authorization: Bearer {token}

Response (200):
{
  "message": "Marked as interested"
}
```

---

## 6. AI Analysis

### Analyze Job Fit
```http
POST /ai/analysis/analyze_job_fit/
Authorization: Bearer {token}
Content-Type: application/json

{
  "job_id": "job-uuid"
}

Response (200):
{
  "job_id": "uuid",
  "job_title": "Senior Python Developer",
  "match_score": 87.5,
  "match_percentage": "87%",
  "matched_skills": ["Python", "Django", "REST APIs", "PostgreSQL", ...],
  "missing_skills": ["Kubernetes", "AWS", ...],
  "analysis": {
    "total_matched": 12,
    "total_missing": 3,
    "match_level": "Excellent"
  }
}
```

### Analyze Resume
```http
GET /ai/analysis/resume_analysis/
Authorization: Bearer {token}

Response (200):
{
  "resume_id": "uuid",
  "is_parsed": true,
  "key_skills": ["Python", "Django", "PostgreSQL", ...],
  "total_characters": 15234,
  "created_at": "2024-01-15T11:00:00Z",
  "updated_at": "2024-01-15T11:05:00Z"
}
```

### Compare Match Scores Across Jobs
```http
POST /ai/analysis/compare_match_scores/
Authorization: Bearer {token}
Content-Type: application/json

{
  "job_ids": ["uuid1", "uuid2", "uuid3"]
}

Response (200):
{
  "total_jobs": 3,
  "results": [
    {
      "job_id": "uuid1",
      "job_title": "Senior Python Developer",
      "company": "Tech Corp",
      "match_score": 87.5,
      "match_level": "Excellent"
    },
    {
      "job_id": "uuid2",
      "job_title": "Python Developer",
      "company": "StartUp Inc",
      "match_score": 72.3,
      "match_level": "Good"
    }
  ],
  "best_match": {
    "job_id": "uuid1",
    "job_title": "Senior Python Developer",
    ...
  }
}
```

---

## 7. Job Applications

### Apply for Job
```http
POST /users/applications/apply/
Authorization: Bearer {token}
Content-Type: application/json

{
  "job_id": "job-uuid",
  "cover_letter": "I am very interested in this position..."
}

Response (201):
{
  "id": "uuid",
  "job_id": "uuid",
  "job_title": "Senior Python Developer",
  "company_name": "Tech Corp",
  "applicant_name": "John Doe",
  "status": "pending",
  "cover_letter": "I am very interested...",
  "match_score": 87.5,
  "applied_at": "2024-01-15T14:00:00Z"
}
```

### Get My Applications
```http
GET /users/applications/my_applications/
Authorization: Bearer {token}

Response (200):
{
  "results": [
    {
      "id": "uuid",
      "job_id": "uuid",
      "job_title": "Senior Python Developer",
      "company_name": "Tech Corp",
      "applicant_name": "John Doe",
      "status": "pending",
      "match_score": 87.5,
      "applied_at": "2024-01-15T14:00:00Z"
    }
  ]
}
```

---

## 8. Saved Jobs

### Save Job
```http
POST /users/saved-jobs/save/
Authorization: Bearer {token}
Content-Type: application/json

{
  "job_id": "job-uuid"
}

Response (201):
{
  "message": "Job saved successfully"
}
```

### Get Saved Jobs
```http
GET /users/saved-jobs/list/
Authorization: Bearer {token}

Response (200):
{
  "results": [
    {
      "id": "uuid",
      "job_id": "uuid",
      "job_title": "Senior Python Developer",
      "job_company": "Tech Corp",
      "saved_at": "2024-01-15T12:00:00Z"
    }
  ]
}
```

### Remove Saved Job
```http
DELETE /users/saved-jobs/unsave/
Authorization: Bearer {token}
Content-Type: application/json

{
  "job_id": "job-uuid"
}

Response (200):
{
  "message": "Job removed from saved"
}
```

---

## 9. Notifications

### Get Notifications
```http
GET /notifications/list/?unread_only=false
Authorization: Bearer {token}

Query Parameters:
  - unread_only: true/false

Response (200):
{
  "total": 15,
  "unread": 3,
  "notifications": [
    {
      "id": "uuid",
      "title": "Application Status Update",
      "message": "Your application for Senior Python Developer has been reviewed",
      "notification_type": "application",
      "is_read": false,
      "created_at": "2024-01-15T15:00:00Z"
    }
  ]
}
```

### Mark as Read
```http
POST /notifications/mark_read/
Authorization: Bearer {token}
Content-Type: application/json

{
  "notification_ids": ["uuid1", "uuid2"]
}

Response (200):
{
  "message": "2 notifications marked as read"
}
```

### Mark All as Read
```http
POST /notifications/mark_all_read/
Authorization: Bearer {token}

Response (200):
{
  "message": "15 notifications marked as read"
}
```

### Get/Update Notification Preferences
```http
GET /notifications/preferences/
Authorization: Bearer {token}

Response (200):
{
  "email_job_recommendations": true,
  "email_application_updates": true,
  "email_messages": true,
  "email_weekly_digest": true,
  "push_job_recommendations": true,
  "push_application_updates": true,
  "push_messages": true,
  "inapp_all": true
}

PUT /notifications/preferences/
Authorization: Bearer {token}
Content-Type: application/json

{
  "email_job_recommendations": false,
  "push_messages": true
}

Response (200):
{
  ...
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Job ID required"
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

### 500 Internal Server Error
```json
{
  "error": "An internal server error occurred"
}
```

---

## Rate Limiting (Optional)
To enable rate limiting, install `django-ratelimit` and configure in settings.

---

## Testing Endpoints with cURL

```bash
# Register
curl -X POST http://localhost:8000/api/auth/registration/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123456","password_confirm":"test123456","user_type":"job_seeker"}'

# Login
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123456"}'

# Get profile (replace TOKEN with actual token)
curl -X GET http://localhost:8000/api/users/profile/my_profile/ \
  -H "Authorization: Bearer TOKEN"
```

---

## WebSocket Connection

```javascript
// Connect to notifications
const userId = 'your-user-id';
const ws = new WebSocket(`ws://localhost:8000/ws/notifications/${userId}/`);

ws.onopen = () => {
  console.log('Connected');
  ws.send(JSON.stringify({type: 'ping'}));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Notification:', data);
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('Disconnected');
};
```

---

## Response Time Benchmarks

- List jobs: ~200ms
- Get job details: ~100ms
- Analyze job fit (with TF-IDF): ~500ms
- Analyze job fit (with OpenAI): ~2000ms
- Get recommendations: ~1000ms
- Apply for job: ~300ms

---

## Version Info
- API Version: 1.0.0
- Last Updated: 2024-01-15
