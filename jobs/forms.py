# jobs/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import Resume, JobPost, Shortlist, InterviewSchedule, Profile
from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import Resume, Application   # <-- this line is required

class SignUpForm(UserCreationForm):
    role = forms.ChoiceField(choices=(('jobseeker','Job Seeker'),('employer','Employer')), required=True)
    company = forms.CharField(required=False)

    class Meta:
        model = User
        fields = ('username','email','password1','password2','role','company')

    def save(self, commit=True):
        user = super().save(commit=commit)
        role = self.cleaned_data.get('role')
        company = self.cleaned_data.get('company', '')
        user.profile.role = role
        user.profile.company = company
        if commit:
            user.profile.save()
        return user

class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ('title', 'file')

class JobPostForm(forms.ModelForm):
    class Meta:
        model = JobPost
        fields = ('title','description','location','is_active')

class ShortlistForm(forms.ModelForm):
    class Meta:
        model = Shortlist
        fields = ('note',)

class InterviewScheduleForm(forms.ModelForm):
    scheduled_at = forms.DateTimeField(widget=forms.DateTimeInput(attrs={'type':'datetime-local'}))
    class Meta:
        model = InterviewSchedule
        fields = ('scheduled_at','location','notes')

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = []  