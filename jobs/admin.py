from django.contrib import admin
from .models import Job, JobCategory, JobRecommendation, JobJobCategory


class JobJobCategoryInline(admin.TabularInline):
    model = JobJobCategory
    extra = 1


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company_name', 'employer', 'job_type', 'is_active', 'created_at')
    list_filter = ('job_type', 'experience_level', 'is_active', 'created_at')
    search_fields = ('title', 'company_name', 'description')
    readonly_fields = ('id', 'slug', 'created_at', 'updated_at')
    inlines = [JobJobCategoryInline]
    fieldsets = (
        ('Basic Info', {
            'fields': ('id', 'employer', 'title', 'slug', 'company_name', 'company_logo')
        }),
        ('Job Details', {
            'fields': ('job_type', 'experience_level', 'location_type', 'location')
        }),
        ('Description', {
            'fields': ('description', 'requirements', 'responsibilities')
        }),
        ('Skills', {
            'fields': ('required_skills', 'preferred_skills')
        }),
        ('Compensation', {
            'fields': ('salary_min', 'salary_max', 'currency')
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured', 'deadline')
        }),
        ('AI Features', {
            'fields': ('description_embeddings',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(JobCategory)
class JobCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    readonly_fields = ('id', 'created_at')


@admin.register(JobRecommendation)
class JobRecommendationAdmin(admin.ModelAdmin):
    list_display = ('job_seeker', 'job', 'match_score', 'is_viewed', 'is_interested')
    list_filter = ('is_viewed', 'is_interested', 'is_dismissed', 'created_at')
    search_fields = ('job_seeker__email', 'job__title')
    readonly_fields = ('id', 'created_at', 'viewed_at')
