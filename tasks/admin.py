from django.contrib import admin
from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'priority', 'due_date', 'completed', 'created_at')
    list_filter = ('completed', 'priority', 'due_date')
    search_fields = ('title', 'description')
    list_editable = ('completed',)
    date_hierarchy = 'created_at'
