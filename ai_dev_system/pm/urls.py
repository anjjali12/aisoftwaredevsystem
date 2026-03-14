from django.urls import path
from . import views

urlpatterns = [

    # ---------- Home / Authentication ----------
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),

    # ---------- Admin ----------
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('user-management/', views.user_management, name='user_management'),
    path('add-user/', views.add_user, name='add_user'),
    path('user/edit/<int:user_id>/', views.edit_user, name='edit_user'),
    path('user/delete/<int:user_id>/', views.delete_user, name='delete_user'),

    # ---------- Project Manager ----------
    path('pm-dashboard/', views.pm_dashboard, name='pm_dashboard'),
    path('create-project/', views.create_project, name='create_project'),
    path('view-projects/', views.view_projects, name='view_projects'),
    path('edit-project/<int:pk>/', views.edit_project, name='edit_project'),

    path('team-list/', views.team_list, name='team_list'),
    path('add-team-member/', views.add_team_member, name='add_team_member'),
    path('remove-member/<int:user_id>/', views.remove_member, name='remove_member'),

    path('assign-team-to-project/', views.assign_team_to_project, name='assign_team_to_project'),
    path('change-team/', views.change_team, name='change_team'),

    path('create-task/', views.create_task, name='create_task'),
    path('task-list/', views.task_list, name='task_list'),

    # ---------- AI Search Bot (NEW) ----------
    path('search-bot/', views.search_bot, name='search_bot'),

    # ---------- Employee ----------
    path('employee-dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('employee-tasks/', views.employee_tasks, name='employee_tasks'),
    path('task/update/<int:task_id>/', views.update_task_status, name='update_task_status'),

    # Employee profile
    path('employee-profile/', views.employee_profile, name='employee_profile'),

    # ---------- Chat ----------
    path('chat/<int:project_id>/', views.chat_room, name='chat_room'),
]
