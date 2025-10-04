# jobs/models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

ROLE_CHOICES = (
    ('jobseeker', 'Job Seeker'),
    ('employer', 'Employer'),
)

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='jobseeker')
    company = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Resume(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    file = models.FileField(upload_to='resumes/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255, default='Resume')

    def __str__(self):
        return f"Resume {self.title} by {self.owner.username}"


class JobPost(models.Model):
    employer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jobposts')
    title = models.CharField(max_length=255)
    description = models.TextField()
    location = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} at {self.employer.username}"


class Shortlist(models.Model):
    job = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='shortlists')
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shortlistings')
    shortlisted_at = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True)

    class Meta:
        unique_together = ('job', 'candidate')

    def __str__(self):
        return f"{self.candidate.username} shortlisted for {self.job.title}"


class InterviewSchedule(models.Model):
    job = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='interviews')
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name='interviews')
    scheduled_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='scheduled_interviews')
    scheduled_at = models.DateTimeField()
    location = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Interview: {self.candidate.username} for {self.job.title} at {self.scheduled_at}"
class Application(models.Model):
    job = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name="applications")
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name="applications")
    resume = models.ForeignKey(Resume, on_delete=models.SET_NULL, null=True, blank=True)
    applied_on = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[
        ("Applied", "Applied"),
        ("Shortlisted", "Shortlisted"),
        ("Rejected", "Rejected"),
        ("Interview Scheduled", "Interview Scheduled"),
    ], default="Applied")


