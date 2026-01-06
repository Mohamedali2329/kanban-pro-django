from django.contrib import admin
from .models import Column, Task, Comment, Label


class TaskInline(admin.TabularInline):
    model = Task
    extra = 0


@admin.register(Column)
class ColumnAdmin(admin.ModelAdmin):
    list_display = ('name', 'board', 'position')
    list_filter = ('board',)
    inlines = [TaskInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'column', 'priority', 'due_date', 'created_by')
    list_filter = ('priority', 'column__board', 'due_date')
    search_fields = ('title', 'description')
    filter_horizontal = ('assignees',)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('task', 'author', 'created_at')
    list_filter = ('created_at',)


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = ('name', 'color', 'board')
    list_filter = ('board',)
