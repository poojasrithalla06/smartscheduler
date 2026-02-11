from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Task
from .forms import TaskForm, UserUpdateForm
import calendar
from datetime import datetime, date, timedelta
from django.db.models import Q

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Account created successfully! Welcome {user.username}.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Registration failed. Please correct the errors below.')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def dashboard(request):
    tasks = Task.objects.filter(user=request.user)
    
    # --- Search and Filtering ---
    query = request.GET.get('q')
    priority = request.GET.get('priority')
    status = request.GET.get('status')
    sort = request.GET.get('sort', 'due_date') # Default sort

    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if priority:
        tasks = tasks.filter(priority=priority)
    if status:
        completed = True if status == 'completed' else False
        tasks = tasks.filter(completed=completed)
    
    if sort:
        tasks = tasks.order_by(sort)
    # ----------------------------

    # Calculate stats
    total_tasks = tasks.count()
    pending_count = tasks.filter(completed=False).count()
    completed_count = tasks.filter(completed=True).count()
    high_priority_count = tasks.filter(priority='high', completed=False).count()
    
    progress = 0
    if total_tasks > 0:
        progress = int((completed_count / total_tasks) * 100)

    # Get next due task for circular timer
    next_due_task = Task.objects.filter(user=request.user, completed=False, due_date__isnull=False, due_date__gte=datetime.now()).order_by('due_date').first()

    context = {
        'tasks': tasks,
        'pending_count': pending_count,
        'completed_count': completed_count,
        'high_priority_count': high_priority_count,
        'progress': progress,
        'next_due_task': next_due_task,
        'search_query': query,
        # Flags for template selection to avoid '==' issues
        'priority_high': priority == 'high',
        'priority_medium': priority == 'medium',
        'priority_low': priority == 'low',
        'status_pending': status == 'pending',
        'status_completed': status == 'completed',
        'sort_due_date': sort == 'due_date',
        'sort_due_date_desc': sort == '-due_date',
        'sort_priority': sort == 'priority',
    }
    return render(request, 'scheduler/dashboard.html', context)

@login_required
def profile(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        if u_form.is_valid():
            u_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)

    context = {
        'u_form': u_form,
    }
    return render(request, 'scheduler/profile.html', context)

@login_required
def calendar_view(request):
    # Get current year and month from GET params or default to today
    today = date.today()
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))
    
    # helper for prev/next navigation
    first = date(year, month, 1)
    prev_month = first - timedelta(days=1)
    next_month = first + timedelta(days=32)
    
    # Get tasks for this month to highlight days
    # Filtering efficiently for the month
    tasks = Task.objects.filter(
        user=request.user, 
        due_date__year=year, 
        due_date__month=month
    )
    
    # Group tasks by day: {1: True, 5: True, ...}
    days_with_tasks = set()
    for t in tasks:
        if t.due_date:
            days_with_tasks.add(t.due_date.day)

    # Create calendar
    cal = calendar.monthcalendar(year, month)
    
    context = {
        'calendar': cal,
        'year': year,
        'month': month,
        'month_name': calendar.month_name[month],
        'days_with_tasks': days_with_tasks,
        'prev_year': prev_month.year,
        'prev_month': prev_month.month,
        'next_year': next_month.year,
        'next_month': next_month.month,
    }
    return render(request, 'scheduler/calendar.html', context)

@login_required
def create_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, 'Task created successfully!')
            return redirect('dashboard')
    else:
        form = TaskForm()
    return render(request, 'scheduler/task_form.html', {'form': form, 'title': 'Create Task'})

@login_required
def update_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully!')
            return redirect('dashboard')
    else:
        form = TaskForm(instance=task)
    return render(request, 'scheduler/task_form.html', {'form': form, 'title': 'Update Task'})

@login_required
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted successfully!')
        return redirect('dashboard')
    return render(request, 'scheduler/task_confirm_delete.html', {'task': task})

@login_required
def toggle_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.completed = not task.completed
    task.save()
    return redirect('dashboard')
