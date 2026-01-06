from django.db import models
from django.conf import settings


class Project(models.Model):
    """Project model - contains multiple boards."""
    
    name = models.CharField(max_length=200, verbose_name='Nom')
    description = models.TextField(blank=True, verbose_name='Description')
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_projects',
        verbose_name='Propriétaire'
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='ProjectMember',
        related_name='projects',
        verbose_name='Membres'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Projet'
        verbose_name_plural = 'Projets'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class ProjectMember(models.Model):
    """Through model for project membership with roles."""
    
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Administrateur'
        MEMBER = 'member', 'Membre'
        VIEWER = 'viewer', 'Observateur'
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Membre du projet'
        verbose_name_plural = 'Membres du projet'
        unique_together = ['project', 'user']
    
    def __str__(self):
        return f"{self.user.username} - {self.project.name} ({self.role})"


class Board(models.Model):
    """Kanban board belonging to a project."""
    
    name = models.CharField(max_length=200, verbose_name='Nom')
    description = models.TextField(blank=True, verbose_name='Description')
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='boards',
        verbose_name='Projet'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Tableau'
        verbose_name_plural = 'Tableaux'
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.name} - {self.project.name}"
