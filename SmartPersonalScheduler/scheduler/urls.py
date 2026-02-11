from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('create-task/', views.create_task, name='create_task'),
    path('update-task/<int:pk>/', views.update_task, name='update_task'),
    path('delete-task/<int:pk>/', views.delete_task, name='delete_task'),
    path('toggle-task/<int:pk>/', views.toggle_task, name='toggle_task'),
    path('calendar/', views.calendar_view, name='calendar'),
    path('profile/', views.profile, name='profile'),
    path('', views.dashboard, name='home'),
]
