"""URLs pour l'application IA."""
from django.urls import path
from . import views

app_name = 'ai'

urlpatterns = [
    # Page de chat IA
    path('', views.chat_view, name='chat'),
    
    # Suggestion de priorité
    path('suggest-priority/', views.suggest_priority, name='suggest_priority'),
    
    # Génération de description
    path('generate-description/', views.generate_description, name='generate_description'),
    
    # Estimation du temps
    path('estimate-time/', views.estimate_time, name='estimate_time'),
    
    # Suggestion de sous-tâches
    path('suggest-subtasks/', views.suggest_subtasks, name='suggest_subtasks'),
    
    # Chat avec l'assistant IA
    path('chat/', views.chat, name='chat_api'),
    
    # Analyse de projet
    path('analyze-project/<int:project_id>/', views.analyze_project, name='analyze_project'),
    
    # Auto-complétion de tâche
    path('auto-complete-task/<int:task_id>/', views.auto_complete_task, name='auto_complete_task'),
]
