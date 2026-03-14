from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from datetime import date


class User(AbstractUser):

    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('project_manager', 'Project Manager'),
        ('employee', 'Employee'),
    )

    EMPLOYEE_ROLE_CHOICES = (
        ('frontend', 'Frontend Developer'),
        ('backend', 'Backend Developer'),
        ('qa', 'QA Engineer'),
        ('ba', 'Business Analyst'),
        ('devops', 'DevOps Engineer'),
    )

    AVAILABILITY_CHOICES = (
        ('free', 'Free'),
        ('occupied', 'Occupied'),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')

    employee_role = models.CharField(
        max_length=20,
        choices=EMPLOYEE_ROLE_CHOICES,
        blank=True,
        null=True
    )

    availability = models.CharField(
        max_length=10,
        choices=AVAILABILITY_CHOICES,
        default='free'
    )

    skills = models.TextField(blank=True, help_text="Comma separated skills")
    work_experience = models.TextField(blank=True)
    area_of_interest = models.TextField(blank=True)

    education = models.TextField(blank=True)
    certifications = models.TextField(blank=True)
    previous_projects = models.TextField(blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Project(models.Model):

    STATUS_CHOICES = (
        ('active', 'Active'),
        ('completed', 'Completed'),
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    start_date = models.DateField()
    end_date = models.DateField()

    requirements = models.TextField()

    technology = models.CharField(
        max_length=200,
        help_text="e.g. Python, Django, React"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='projects_created',
        limit_choices_to={'role': 'project_manager'}
    )

    team_members = models.ManyToManyField(
        User,
        related_name='projects_assigned',
        blank=True,
        limit_choices_to={'role': 'employee'}
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        """
        Automatically update project status based on deadline.
        """

        if self.end_date < date.today():
            self.status = 'completed'
        else:
            self.status = 'active'

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Task(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='tasks'
    )

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tasks',
        limit_choices_to={'role': 'employee'}
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tasks_created',
        limit_choices_to={'role': 'project_manager'}
    )

    deadline = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class ChatMessage(models.Model):

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='messages'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    message = models.TextField()

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}: {self.message}"