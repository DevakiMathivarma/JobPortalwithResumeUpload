# jobs/admin.py
from django.contrib import admin
from .models import Profile, Resume, JobPost, Shortlist, InterviewSchedule

admin.site.register(Profile)
admin.site.register(Resume)
admin.site.register(JobPost)
admin.site.register(Shortlist)
admin.site.register(InterviewSchedule)
