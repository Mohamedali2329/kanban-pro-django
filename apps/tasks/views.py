from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q
import json

from .models import Column, Task, Comment, Label
from .forms import TaskForm, ColumnForm, CommentForm
from apps.projects.models import Board


class BoardDetailView(LoginRequiredMixin, DetailView):
    model = Board
    template_name = 'tasks/board_detail.html'
    context_object_name = 'board'
    
    def get_queryset(self):
        return Board.objects.filter(
            Q(project__owner=self.request.user) | Q(project__members=self.request.user)
        ).distinct()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['columns'] = self.object.columns.prefetch_related('tasks__assignees').all()
        context['task_form'] = TaskForm()
        context['column_form'] = ColumnForm()
        return context


@login_required
def create_task(request, column_pk):
    column = get_object_or_404(Column, pk=column_pk)
    
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.column = column
            task.created_by = request.user
            task.position = column.tasks.count()
            task.save()
            form.save_m2m()
            messages.success(request, 'Tâche créée!')
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'task_id': task.id})
    
    return redirect('tasks:board_detail', pk=column.board.pk)


@login_required
def update_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tâche mise à jour!')
    
    return redirect('tasks:board_detail', pk=task.column.board.pk)


@login_required
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk)
    board_pk = task.column.board.pk
    task.delete()
    messages.success(request, 'Tâche supprimée!')
    return redirect('tasks:board_detail', pk=board_pk)


@login_required
@require_POST
def move_task(request):
    """AJAX endpoint for drag and drop task movement."""
    data = json.loads(request.body)
    task_id = data.get('task_id')
    column_id = data.get('column_id')
    position = data.get('position', 0)
    
    try:
        task = Task.objects.get(pk=task_id)
        new_column = Column.objects.get(pk=column_id)
        
        # Update task position in old column
        old_tasks = Task.objects.filter(column=task.column, position__gt=task.position)
        old_tasks.update(position=models.F('position') - 1)
        
        # Update positions in new column
        new_tasks = Task.objects.filter(column=new_column, position__gte=position)
        new_tasks.update(position=models.F('position') + 1)
        
        # Move task
        task.column = new_column
        task.position = position
        task.save()
        
        return JsonResponse({'success': True})
    except (Task.DoesNotExist, Column.DoesNotExist):
        return JsonResponse({'success': False, 'error': 'Not found'}, status=404)


@login_required
def create_column(request, board_pk):
    board = get_object_or_404(Board, pk=board_pk)
    
    if request.method == 'POST':
        form = ColumnForm(request.POST)
        if form.is_valid():
            column = form.save(commit=False)
            column.board = board
            column.position = board.columns.count()
            column.save()
            messages.success(request, 'Colonne créée!')
    
    return redirect('tasks:board_detail', pk=board_pk)


@login_required
def delete_column(request, pk):
    column = get_object_or_404(Column, pk=pk)
    board_pk = column.board.pk
    column.delete()
    messages.success(request, 'Colonne supprimée!')
    return redirect('tasks:board_detail', pk=board_pk)


@login_required
def add_comment(request, task_pk):
    task = get_object_or_404(Task, pk=task_pk)
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
            messages.success(request, 'Commentaire ajouté!')
    
    return redirect('tasks:board_detail', pk=task.column.board.pk)


@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    comments = task.comments.select_related('author').all()
    comment_form = CommentForm()
    
    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'comments': comments,
        'comment_form': comment_form,
    })
