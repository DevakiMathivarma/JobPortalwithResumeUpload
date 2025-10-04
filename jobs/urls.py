# jobs/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('upload-resume/', views.upload_resume, name='upload_resume'),
    path('my-resumes/', views.my_resumes, name='my_resumes'),
    path('post-job/', views.post_job, name='post_job'),
    path('job/<int:pk>/', views.job_detail, name='job_detail'),
    path('job/<int:job_pk>/shortlist/', views.view_shortlist, name='view_shortlist'),
    path('job/<int:job_pk>/shortlist/<int:candidate_pk>/add/', views.shortlist_candidate, name='shortlist_candidate'),
    path('job/<int:job_pk>/interview/<int:candidate_pk>/schedule/', views.schedule_interview, name='schedule_interview'),
    path('my-interviews/', views.my_interviews, name='my_interviews'),
    path('', views.home, name="home"),
    path('apply/<int:job_id>/', views.apply_job, name="apply_job"),
    path('my_applications/', views.my_applications, name="my_applications"),

]
