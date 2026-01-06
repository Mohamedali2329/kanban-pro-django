"""Vues API pour les fonctionnalités IA."""
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json

from .services import ai_service
from apps.tasks.models import Task, Column
from apps.projects.models import Project, Board


@login_required
def chat_view(request):
    """Vue pour afficher la page de chat IA."""
    return render(request, 'ai/chat.html')


@login_required
@require_POST
def suggest_priority(request):
    """API pour suggérer une priorité de tâche."""
    try:
        data = json.loads(request.body)
        title = data.get('title', '')
        description = data.get('description', '')
        
        if not title:
            return JsonResponse({'error': 'Le titre est requis'}, status=400)
        
        result = ai_service.suggest_priority(title, description)
        return JsonResponse(result)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def generate_description(request):
    """API pour générer une description de tâche."""
    try:
        data = json.loads(request.body)
        title = data.get('title', '')
        
        if not title:
            return JsonResponse({'error': 'Le titre est requis'}, status=400)
        
        description = ai_service.generate_description(title)
        return JsonResponse({'description': description})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def estimate_time(request):
    """API pour estimer le temps d'une tâche."""
    try:
        data = json.loads(request.body)
        title = data.get('title', '')
        description = data.get('description', '')
        
        if not title:
            return JsonResponse({'error': 'Le titre est requis'}, status=400)
        
        result = ai_service.estimate_time(title, description)
        return JsonResponse(result)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def suggest_subtasks(request):
    """API pour suggérer des sous-tâches."""
    try:
        data = json.loads(request.body)
        title = data.get('title', '')
        description = data.get('description', '')
        
        if not title:
            return JsonResponse({'error': 'Le titre est requis'}, status=400)
        
        subtasks = ai_service.suggest_subtasks(title, description)
        return JsonResponse({'subtasks': subtasks})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def chat(request):
    """API pour le chat avec l'assistant IA."""
    try:
        data = json.loads(request.body)
        message = data.get('message', '')
        project_id = data.get('project_id')
        
        if not message:
            return JsonResponse({'error': 'Le message est requis'}, status=400)
        
        # Récupérer le contexte du projet si disponible
        context = ""
        if project_id:
            try:
                project = Project.objects.get(pk=project_id)
                tasks = Task.objects.filter(column__board__project=project)
                context = f"""
                Projet: {project.name}
                Description: {project.description}
                Nombre de tâches: {tasks.count()}
                Tâches à faire: {tasks.filter(column__name__icontains='faire').count()}
                Tâches en cours: {tasks.filter(column__name__icontains='cours').count()}
                Tâches terminées: {tasks.filter(column__name__icontains='termin').count()}
                """
            except Project.DoesNotExist:
                pass
        
        response = ai_service.chat(message, context)
        return JsonResponse({'response': response})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_GET
def analyze_project(request, project_id):
    """API pour analyser un projet."""
    try:
        project = Project.objects.get(pk=project_id)
        
        # Collecter les données du projet
        boards = Board.objects.filter(project=project)
        tasks = Task.objects.filter(column__board__project=project)
        
        project_data = {
            'name': project.name,
            'description': project.description,
            'total_tasks': tasks.count(),
            'tasks_by_priority': {
                'urgent': tasks.filter(priority='urgent').count(),
                'high': tasks.filter(priority='high').count(),
                'medium': tasks.filter(priority='medium').count(),
                'low': tasks.filter(priority='low').count(),
            },
            'boards': boards.count(),
            'members': project.members.count(),
        }
        
        # Analyser avec l'IA
        analysis = ai_service.analyze_project(project_data)
        analysis['project_data'] = project_data
        
        return JsonResponse(analysis)
    except Project.DoesNotExist:
        return JsonResponse({'error': 'Projet non trouvé'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def auto_complete_task(request, task_id):
    """API pour auto-compléter les détails d'une tâche."""
    try:
        task = Task.objects.get(pk=task_id)
        
        results = {}
        
        # Suggérer une priorité si non définie
        if task.priority == 'medium':
            priority_result = ai_service.suggest_priority(task.title, task.description)
            results['priority'] = priority_result
        
        # Générer une description si vide
        if not task.description:
            description = ai_service.generate_description(task.title)
            results['description'] = description
        
        # Estimer le temps
        time_result = ai_service.estimate_time(task.title, task.description)
        results['time_estimate'] = time_result
        
        # Suggérer des sous-tâches
        subtasks = ai_service.suggest_subtasks(task.title, task.description)
        results['subtasks'] = subtasks
        
        return JsonResponse(results)
    except Task.DoesNotExist:
        return JsonResponse({'error': 'Tâche non trouvée'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
