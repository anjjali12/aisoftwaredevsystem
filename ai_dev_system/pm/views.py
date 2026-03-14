from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponseForbidden

from datetime import date



from .models import User, Project, Task, ChatMessage
from .forms import (
    CustomUserCreationForm,
    CustomUserChangeForm,
    ProjectForm,
    TaskForm,
    EmployeeProfileForm
)
from django.db.models import Q


# ---------- Automatic Project Status Update ----------
def update_project_status():

    projects = Project.objects.all()

    for project in projects:

        if project.end_date < date.today():

            if project.status != "completed":

                project.status = "completed"
                project.save()

                for member in project.team_members.all():
                    member.availability = "free"
                    member.save()

        else:

            if project.status != "active":

                project.status = "active"
                project.save()

                for member in project.team_members.all():
                    member.availability = "occupied"
                    member.save()


# ---------- Role Checks ----------
def is_admin(user):
    return user.is_authenticated and user.role == 'admin'


def is_project_manager(user):
    return user.is_authenticated and user.role == 'project_manager'


def is_employee(user):
    return user.is_authenticated and user.role == 'employee'


# ---------- Home & Auth ----------
def home(request):
    return render(request, 'home.html')


def login_view(request):

    if request.method == 'POST':

        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:

            login(request, user)

            if user.role == 'admin':
                return redirect('admin_dashboard')

            elif user.role == 'project_manager':
                return redirect('pm_dashboard')

            else:
                return redirect('employee_dashboard')

        else:
            messages.error(request, 'Invalid credentials')

    return render(request, 'home.html')


def logout_view(request):
    logout(request)
    return redirect('home')


def register(request):

    if request.method == 'POST':

        form = CustomUserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()
            login(request, user)

            if user.role == 'admin':
                return redirect('admin_dashboard')

            elif user.role == 'project_manager':
                return redirect('pm_dashboard')

            else:
                return redirect('employee_dashboard')

    else:
        form = CustomUserCreationForm()

    return render(request, 'registration/register.html', {'form': form})


# ---------- Chat Room ----------
@login_required
def chat_room(request, project_id):

    project = get_object_or_404(Project, id=project_id)

    if request.user.role == 'project_manager' and project.created_by == request.user:

        chat_messages = ChatMessage.objects.filter(project=project).order_by('timestamp')

        return render(request, 'pm/chat_room.html', {
            'project': project,
            'messages': chat_messages
        })

    if request.user.role == 'employee' and request.user in project.team_members.all():

        chat_messages = ChatMessage.objects.filter(project=project).order_by('timestamp')

        return render(request, 'pm/chat_room.html', {
            'project': project,
            'messages': chat_messages
        })

    return HttpResponseForbidden("You are not allowed to access this chat room.")


# ---------- Admin ----------
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):

    update_project_status()

    return render(request, 'admin/admin_dashboard.html')


@login_required
@user_passes_test(is_admin)
def user_management(request):

    users = User.objects.all()

    return render(request, 'admin/user_management.html', {'users': users})


@login_required
@user_passes_test(is_admin)
def add_user(request):

    if request.method == 'POST':

        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'User added successfully')
            return redirect('user_management')

    else:
        form = CustomUserCreationForm()

    return render(request, 'admin/add_user.html', {'form': form})


@login_required
@user_passes_test(is_admin)
def edit_user(request, user_id):

    user = get_object_or_404(User, pk=user_id)

    if request.method == 'POST':

        form = CustomUserChangeForm(request.POST, instance=user)

        if form.is_valid():
            form.save()
            messages.success(request, 'User updated successfully')
            return redirect('user_management')

    else:
        form = CustomUserChangeForm(instance=user)

    return render(request, 'admin/edit_user.html', {'form': form})


@login_required
@user_passes_test(is_admin)
def delete_user(request, user_id):

    user = get_object_or_404(User, pk=user_id)

    if user == request.user:
        messages.error(request, "You cannot delete yourself.")
        return redirect('user_management')

    if request.method == 'POST':
        user.delete()
        messages.success(request, 'User deleted successfully')
        return redirect('user_management')

    return render(request, 'admin/delete_user.html', {'user': user})


# ---------- Project Manager Dashboard ----------
@login_required
@user_passes_test(is_project_manager)
def pm_dashboard(request):

    update_project_status()

    projects = Project.objects.filter(created_by=request.user)
    tasks = Task.objects.filter(project__created_by=request.user)

    context = {
        'total_projects': projects.count(),
        'completed_tasks': tasks.filter(status='completed').count(),
        'in_progress_tasks': tasks.filter(status='in_progress').count(),
        'pending_tasks': tasks.filter(status='pending').count(),
    }

    return render(request, 'pm/pm_dashboard.html', context)


# ---------- Project Manager Functions ----------
@login_required
@user_passes_test(is_project_manager)
def create_project(request):

    if request.method == 'POST':

        form = ProjectForm(request.POST)

        if form.is_valid():

            project = form.save(commit=False)
            project.created_by = request.user
            project.save()

            messages.success(request, 'Project created successfully')
            return redirect('view_projects')

    else:
        form = ProjectForm()

    return render(request, 'pm/create_project.html', {'form': form})


@login_required
@user_passes_test(is_project_manager)
def view_projects(request):

    update_project_status()

    projects = Project.objects.filter(created_by=request.user)

    return render(request, 'pm/view_projects.html', {'projects': projects})


@login_required
@user_passes_test(is_project_manager)
def edit_project(request, pk):

    project = get_object_or_404(Project, pk=pk, created_by=request.user)

    if request.method == 'POST':

        form = ProjectForm(request.POST, instance=project)

        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated')
            return redirect('view_projects')

    else:
        form = ProjectForm(instance=project)

    return render(request, 'pm/edit_project.html', {'form': form})


@login_required
@user_passes_test(is_project_manager)
def team_list(request):

    employees = User.objects.filter(role='employee')

    return render(request, 'pm/team_list.html', {'employees': employees})


@login_required
@user_passes_test(is_project_manager)
def add_team_member(request):

    if request.method == 'POST':

        form = CustomUserCreationForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)
            user.role = 'employee'
            user.save()

            messages.success(request, 'Employee added successfully')
            return redirect('team_list')

    else:
        form = CustomUserCreationForm()

    return render(request, 'pm/add_team_member.html', {'form': form})


@login_required
@user_passes_test(is_project_manager)
def remove_member(request, user_id):

    employee = get_object_or_404(User, pk=user_id, role='employee')

    if request.method == 'POST':

        employee.delete()
        messages.success(request, 'Employee removed successfully')
        return redirect('team_list')

    return render(request, 'pm/remove_member.html', {'employee': employee})


# ---------- Assign Team ----------
@login_required
@user_passes_test(is_project_manager)
def assign_team_to_project(request):

    update_project_status()

    projects = Project.objects.filter(created_by=request.user)
    selected_project_id = request.GET.get('project')

    employees = User.objects.filter(role='employee', availability='free')

    if request.method == 'POST':

        project_id = request.POST.get('project')
        employee_ids = request.POST.getlist('employees')

        project = get_object_or_404(Project, pk=project_id, created_by=request.user)

        project.team_members.set(employee_ids)

        for emp_id in employee_ids:
            emp = User.objects.get(id=emp_id)
            emp.availability = "occupied"
            emp.save()

        messages.success(request, 'Team assigned successfully')

        return redirect('pm_dashboard')

    return render(request, 'pm/assign_team_to_project.html', {
        'projects': projects,
        'employees': employees,
        'selected_project_id': selected_project_id
    })


@login_required
@user_passes_test(is_project_manager)
def change_team(request):
    return redirect('assign_team_to_project')


@login_required
@user_passes_test(is_project_manager)
def create_task(request):

    if request.method == 'POST':

        form = TaskForm(request.POST)
        form.fields['project'].queryset = Project.objects.filter(created_by=request.user)

        if form.is_valid():

            task = form.save(commit=False)
            task.created_by = request.user
            task.save()

            messages.success(request, 'Task created')

            return redirect('task_list')

    else:

        form = TaskForm()
        form.fields['project'].queryset = Project.objects.filter(created_by=request.user)

    return render(request, 'pm/create_task.html', {'form': form})


@login_required
@user_passes_test(is_project_manager)
def task_list(request):

    tasks = Task.objects.filter(project__created_by=request.user)

    return render(request, 'pm/task_list.html', {'tasks': tasks})


# ---------- Employee ----------
@login_required
@user_passes_test(is_employee)
def employee_dashboard(request):

    update_project_status()

    tasks = Task.objects.filter(assigned_to=request.user)
    projects = request.user.projects_assigned.filter(status="active")

    context = {
        'tasks': tasks,
        'projects': projects,
        'total_tasks': tasks.count(),
        'completed_count': tasks.filter(status='completed').count(),
        'in_progress_count': tasks.filter(status='in_progress').count(),
        'todo_count': tasks.filter(status='pending').count(),
    }

    return render(request, 'employee/employee_dashboard.html', context)

@login_required
@user_passes_test(is_project_manager)
def search_bot(request):

    query = request.GET.get("query")
    results = []
    summary = None

    if query:

        q = query.lower()

        # ---------- SUMMARY ----------
        if "summary" in q:

            name = q.split()[-1]

            try:
                emp = User.objects.get(username__icontains=name, role="employee")

                summary = f"""
Name: {emp.username}
Role: {emp.get_employee_role_display()}

Skills: {emp.skills}
Projects: {emp.previous_projects}
Experience: {emp.work_experience}
Education: {emp.education}
Certifications: {emp.certifications}
"""

            except User.DoesNotExist:
                summary = "Employee not found."

        # ---------- SEARCH ----------
        else:

            if "frontend" in q:
                results = User.objects.filter(role="employee", employee_role="frontend")

            elif "backend" in q:
                results = User.objects.filter(role="employee", employee_role="backend")

            elif "qa" in q:
                results = User.objects.filter(role="employee", employee_role="qa")

            elif "business analyst" in q or "ba" in q:
                results = User.objects.filter(role="employee", employee_role="ba")

            elif "devops" in q:
                results = User.objects.filter(role="employee", employee_role="devops")

            else:
                results = User.objects.filter(role="employee").filter(
                    Q(username__icontains=query) |
                    Q(employee_role__icontains=query) |
                    Q(skills__icontains=query) |
                    Q(previous_projects__icontains=query) |
                    Q(work_experience__icontains=query) |
                    Q(area_of_interest__icontains=query) |
                    Q(bio__icontains=query)
                )

    return render(request, "pm/search_bot.html", {
        "results": results,
        "summary": summary,
        "query": query
    })
# ---------- Employee Task List ----------

# ---------- Update Task Status ----------
@login_required
@user_passes_test(is_employee)
def update_task_status(request, task_id):

    task = get_object_or_404(Task, id=task_id, assigned_to=request.user)

    if request.method == "POST":

        status = request.POST.get("status")

        if status in ["pending", "in_progress", "completed"]:
            task.status = status
            task.save()

    return redirect("employee_tasks")
@login_required
@user_passes_test(is_employee)
def employee_tasks(request):

    tasks = Task.objects.filter(assigned_to=request.user)

    return render(
        request,
        'employee/tasks.html',
        {
            'tasks': tasks
        }
    )
@login_required
@user_passes_test(is_employee)
def employee_profile(request):

    if request.method == 'POST':

        form = EmployeeProfileForm(request.POST, instance=request.user)

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('employee_dashboard')

    else:
        form = EmployeeProfileForm(instance=request.user)

    return render(request, 'employee/employee_profile.html', {'form': form})