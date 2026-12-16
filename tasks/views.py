from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import TaskForm
from .models import Task


def home(request):
    tasks = Task.objects.all()
    context = {
        'total_tasks': tasks.count(),
        'completed_tasks': tasks.filter(completed=True).count(),
        'pending_tasks': tasks.filter(completed=False).count(),
        'recent_tasks': tasks[:3],
    }
    return render(request, 'tasks/home.html', context)


def task_list(request):
    tasks = Task.objects.all()
    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', 'all')
    priority = request.GET.get('priority', 'all')

    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if status == 'pending':
        tasks = tasks.filter(completed=False)
    elif status == 'completed':
        tasks = tasks.filter(completed=True)
    if priority in Task.Priority.values:
        tasks = tasks.filter(priority=priority)

    context = {
        'tasks': tasks,
        'query': query,
        'selected_status': status,
        'selected_priority': priority,
        'today': timezone.localdate(),
        'total_tasks': Task.objects.count(),
        'completed_tasks': Task.objects.filter(completed=True).count(),
        'pending_tasks': Task.objects.filter(completed=False).count(),
    }
    return render(request, 'tasks/task_list.html', context)


def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your task was added.')
            return redirect('tasks:task_list')
    else:
        form = TaskForm()
    return render(request, 'tasks/task_form.html', {'form': form, 'page_title': 'Add a task'})


def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your task was updated.')
            return redirect('tasks:task_list')
    else:
        form = TaskForm(instance=task)
    return render(
        request,
        'tasks/task_form.html',
        {'form': form, 'task': task, 'page_title': 'Edit task'},
    )


def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Your task was deleted.')
        return redirect('tasks:task_list')
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


@require_POST
def task_toggle(request, pk):
    task = get_object_or_404(Task, pk=pk)
    task.completed = not task.completed
    task.save(update_fields=['completed'])
    message = 'Task marked as complete.' if task.completed else 'Task moved back to your list.'
    messages.success(request, message)
    return redirect('tasks:task_list')
