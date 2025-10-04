# jobs/management/commands/load_sample_data.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from jobs.models import JobPost, Resume, Profile
from django.core.files.base import ContentFile
import io

class Command(BaseCommand):
    help = "Create sample users, employers, jobseekers, jobposts and sample resumes"

    def handle(self, *args, **options):
        # Employers
        emp, created = User.objects.get_or_create(username='acme_hr', defaults={'email':'hr@acme.com'})
        if created:
            emp.set_password('password123')
            emp.save()
            emp.profile.role = 'employer'
            emp.profile.company = 'ACME Corp'
            emp.profile.save()
        # Jobseekers
        js, created = User.objects.get_or_create(username='alice', defaults={'email':'alice@example.com'})
        if created:
            js.set_password('password123')
            js.save()
            js.profile.role = 'jobseeker'
            js.profile.save()

        js2, created = User.objects.get_or_create(username='bob', defaults={'email':'bob@example.com'})
        if created:
            js2.set_password('password123')
            js2.save()
            js2.profile.role = 'jobseeker'
            js2.profile.save()

        # Job posts
        JobPost.objects.get_or_create(employer=emp, title='Backend Developer', defaults={
            'description':'Work on APIs and DB. Experience with Django/Flask preferred.',
            'location':'Remote',
        })
        JobPost.objects.get_or_create(employer=emp, title='Frontend Developer', defaults={
            'description':'React/JS work. Good UX sense.',
            'location':'Bangalore',
        })

        # Sample resume files (tiny text file saved as .txt)
        from jobs.models import Resume
        if not Resume.objects.filter(owner=js).exists():
            sample = ContentFile(b"Alice resume sample content", name='alice_resume.txt')
            Resume.objects.create(owner=js, file=sample, title='Alice CV')

        if not Resume.objects.filter(owner=js2).exists():
            sample = ContentFile(b"Bob resume sample content", name='bob_resume.txt')
            Resume.objects.create(owner=js2, file=sample, title='Bob CV')

        self.stdout.write(self.style.SUCCESS("Sample data created: employer acme_hr (pass:password123), jobseekers alice,bob (pass:password123)"))
