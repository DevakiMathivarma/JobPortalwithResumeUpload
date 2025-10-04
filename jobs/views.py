# jobs/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from django.urls import reverse
from .forms import SignUpForm, ResumeForm, JobPostForm, ShortlistForm, InterviewScheduleForm
from .models import JobPost, Resume, Shortlist, InterviewSchedule, Profile
from django.contrib.auth.models import User
from django.db import IntegrityError

def home(request):
    jobs = JobPost.objects.filter(is_active=True).order_by('-created_at')
    return render(request, 'jobs/home.html', {'jobs': jobs})

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import  Application, Resume
from .forms import ResumeForm, ApplicationForm



from django.contrib import messages

@login_required
def apply_job(request, job_id):
    job = get_object_or_404(JobPost, id=job_id)
    resume = Resume.objects.filter(owner=request.user).last()  # latest resume

    if request.method == "POST":
        if not resume:
            messages.error(request, "You need to upload a resume before applying.")
            return redirect("upload_resume")
        Application.objects.create(job=job, applicant=request.user, resume=resume)
        messages.success(request, "Applied successfully!")
        return redirect("my_applications")

    return render(request, "jobs/apply_job.html", {"job": job, "resume": resume})


@login_required
def my_applications(request):
    apps = Application.objects.filter(applicant=request.user)
    return render(request, "jobs/my_applications.html", {"applications": apps})


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # refresh_from_db to access profile
            user.refresh_from_db()
            raw_password = form.cleaned_data.get('password1')
            user = authenticate(username=user.username, password=raw_password)
            login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def upload_resume(request):
    if request.user.profile.role != 'jobseeker':
        messages.error(request, "Only job seekers can upload resumes.")
        return redirect('home')
    if request.method == 'POST':
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.owner = request.user
            resume.save()
            messages.success(request, "Resume uploaded.")
            return redirect('my_resumes')
    else:
        form = ResumeForm()
    return render(request, 'jobs/upload_resume.html', {'form': form})

@login_required
def my_resumes(request):
    resumes = Resume.objects.filter(owner=request.user).order_by('-uploaded_at')
    return render(request, 'jobs/my_resumes.html', {'resumes': resumes})

@login_required
def post_job(request):
    if request.user.profile.role != 'employer':
        messages.error(request, "Only employers can post jobs.")
        return redirect('home')
    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.employer = request.user
            job.save()
            messages.success(request, "Job posted.")
            return redirect('job_detail', pk=job.id)
    else:
        form = JobPostForm()
    return render(request, 'jobs/post_job.html', {'form': form})

def job_detail(request, pk):
    job = get_object_or_404(JobPost, pk=pk)
    can_shortlist = request.user.is_authenticated and request.user.profile.role == 'employer' and job.employer == request.user
    resumes = Resume.objects.filter(owner__profile__role='jobseeker')[:50]  # simple candidate set for employer
    shortlisted = job.shortlists.all()
    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'can_shortlist': can_shortlist,
        'resumes': resumes,
        'shortlisted': shortlisted,
    })

@login_required
def shortlist_candidate(request, job_pk, candidate_pk):
    job = get_object_or_404(JobPost, pk=job_pk)
    candidate = get_object_or_404(User, pk=candidate_pk)
    if request.user.profile.role != 'employer' or job.employer != request.user:
        messages.error(request, "Only the employer who posted the job can shortlist.")
        return redirect('job_detail', pk=job.pk)
    try:
        Shortlist.objects.create(job=job, candidate=candidate)
        messages.success(request, f"{candidate.username} shortlisted.")
    except IntegrityError:
        messages.warning(request, f"{candidate.username} is already shortlisted.")
    return redirect('job_detail', pk=job.pk)

@login_required
def view_shortlist(request, job_pk):
    job = get_object_or_404(JobPost, pk=job_pk)
    if request.user.profile.role != 'employer' or job.employer != request.user:
        messages.error(request, "Access denied.")
        return redirect('home')
    shortlists = job.shortlists.select_related('candidate')
    return render(request, 'jobs/view_shortlist.html', {'job': job, 'shortlists': shortlists})

@login_required
def schedule_interview(request, job_pk, candidate_pk):
    job = get_object_or_404(JobPost, pk=job_pk)
    candidate = get_object_or_404(User, pk=candidate_pk)
    if request.user.profile.role != 'employer' or job.employer != request.user:
        messages.error(request, "Only the employer can schedule interviews.")
        return redirect('job_detail', pk=job.pk)

    if request.method == 'POST':
        form = InterviewScheduleForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.job = job
            interview.candidate = candidate
            interview.scheduled_by = request.user
            interview.save()
            messages.success(request, "Interview scheduled.")
            return redirect('view_shortlist', job_pk=job.pk)
    else:
        form = InterviewScheduleForm()
    return render(request, 'jobs/schedule_interview.html', {'form': form, 'job': job, 'candidate': candidate})
from django.db import models

@login_required
def my_interviews(request):
    # both candidate and employer can view scheduled interviews they are related to
    interviews = InterviewSchedule.objects.filter(models.Q(candidate=request.user) | models.Q(scheduled_by=request.user)).order_by('-scheduled_at')
    return render(request, 'jobs/my_interviews.html', {'interviews': interviews})
