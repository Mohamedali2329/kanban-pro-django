from django.db import models
from django.conf import settings
from apps.projects.models import Board


class Column(models.Model):
    """Kanban column in a board."""
    
    name = models.CharField(max_length=100, verbose_name='Nom')
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name='columns',
        verbose_name='Tableau'
    )
    position = models.PositiveIntegerField(default=0, verbose_name='Position')
    color = models.CharField(max_length=7, default='#6B7280', verbose_name='Couleur')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Colonne'
        verbose_name_plural = 'Colonnes'
        ordering = ['position']
    
    def __str__(self):
        return f"{self.name} - {self.board.name}"


class Task(models.Model):
    """Task card in a kanban column."""
    
    class Priority(models.TextChoices):
        LOW = 'low', 'Basse'
        MEDIUM = 'medium', 'Moyenne'
        HIGH = 'high', 'Haute'
        URGENT = 'urgent', 'Urgente'
    
    title = models.CharField(max_length=200, verbose_name='Titre')
    description = models.TextField(blank=True, verbose_name='Description')
    column = models.ForeignKey(
        Column,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name='Colonne'
    )
    assignees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='assigned_tasks',
        blank=True,
        verbose_name='Assignés'
    )
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM,
        verbose_name='Priorité'
    )
    position = models.PositiveIntegerField(default=0, verbose_name='Position')
    due_date = models.DateField(null=True, blank=True, verbose_name='Date limite')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_tasks',
        verbose_name='Créé par'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Tâche'
        verbose_name_plural = 'Tâches'
        ordering = ['position']
    
    def __str__(self):
        return self.title


class Comment(models.Model):
    """Comment on a task."""
    
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Tâche'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Auteur'
    )
    content = models.TextField(verbose_name='Contenu')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Commentaire'
        verbose_name_plural = 'Commentaires'
        ordering = ['created_at']
    
    def __str__(self):
        return f"Commentaire de {self.author.username} sur {self.task.title}"


class Label(models.Model):
    """Label/Tag for tasks."""
    
    name = models.CharField(max_length=50, verbose_name='Nom')
    color = models.CharField(max_length=7, default='#3B82F6', verbose_name='Couleur')
    board = models.ForeignKey(
        Board,
        on_delete=models.CASCADE,
        related_name='labels',
        verbose_name='Tableau'
    )
    
    class Meta:
        verbose_name = 'Étiquette'
        verbose_name_plural = 'Étiquettes'
        unique_together = ['name', 'board']
    
    def __str__(self):
        return self.name


class TaskLabel(models.Model):
    """Through model for task labels."""
    
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='task_labels')
    label = models.ForeignKey(Label, on_delete=models.CASCADE, related_name='task_labels')
    
    class Meta:
        unique_together = ['task', 'label']
