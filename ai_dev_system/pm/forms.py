from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User, Project, Task


# ---------- Create User Form (Registration / Add User) ----------
class CustomUserCreationForm(UserCreationForm):

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            'username',
            'email',
            'role',
            'employee_role',
            'skills',
            'work_experience',
            'area_of_interest',
            'education',
            'certifications',
            'previous_projects',
            'bio',
        )


# ---------- Update User Form (Admin Edit User) ----------
class CustomUserChangeForm(UserChangeForm):

    password = None

    class Meta:
        model = User
        fields = (
            'username',
            'email',
            'role',
            'employee_role',
            'availability',
            'skills',
            'work_experience',
            'area_of_interest',
            'education',
            'certifications',
            'previous_projects',
            'bio',
        )


# ---------- Employee Profile Update Form ----------
class EmployeeProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = (
            'employee_role',
            'availability',
            'skills',
            'work_experience',
            'area_of_interest',
            'education',
            'certifications',
            'previous_projects',
            'bio',
        )

        widgets = {
            'employee_role': forms.Select(attrs={'class': 'form-control'}),
            'availability': forms.Select(attrs={'class': 'form-control'}),
            'skills': forms.Textarea(attrs={'class': 'form-control'}),
            'work_experience': forms.TextInput(attrs={'class': 'form-control'}),
            'area_of_interest': forms.TextInput(attrs={'class': 'form-control'}),
            'education': forms.TextInput(attrs={'class': 'form-control'}),
            'certifications': forms.Textarea(attrs={'class': 'form-control'}),
            'previous_projects': forms.Textarea(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control'}),
        }


# ---------- Project Form ----------
class ProjectForm(forms.ModelForm):

    class Meta:
        model = Project
        fields = (
            'title',
            'description',
            'start_date',
            'end_date',
            'requirements',
            'technology',
        )

        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'requirements': forms.Textarea(attrs={'class': 'form-control'}),
            'technology': forms.TextInput(attrs={'class': 'form-control'}),
        }


# ---------- Task Form ----------
class TaskForm(forms.ModelForm):

    class Meta:
        model = Task
        fields = (
            'title',
            'description',
            'project',
            'assigned_to',
            'deadline',
            'status',
        )

        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control'}),
            'project': forms.Select(attrs={'class': 'form-control'}),
            'assigned_to': forms.Select(attrs={'class': 'form-control'}),
            'deadline': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Only available employees can be assigned tasks
        self.fields['assigned_to'].queryset = User.objects.filter(
            role='employee',
            availability='free'
        )