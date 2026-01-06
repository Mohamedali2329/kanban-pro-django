#!/usr/bin/env python
"""Script pour initialiser la base de données en mémoire avec des données de démo."""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.projects.models import Project, Board
from apps.tasks.models import Column, Task

User = get_user_model()

def init_demo_data():
    """Crée les données de démonstration."""
    
    # Créer un utilisateur admin
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )
        print('✅ Utilisateur admin créé (login: admin / password: admin123)')
    else:
        admin = User.objects.get(username='admin')
        print('ℹ️ Utilisateur admin existe déjà')

    # Créer un utilisateur de test
    if not User.objects.filter(username='user').exists():
        user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='user123',
            first_name='Test',
            last_name='User'
        )
        print('✅ Utilisateur test créé (login: user / password: user123)')
    else:
        user = User.objects.get(username='user')

    # Créer un projet de démonstration
    if not Project.objects.filter(name='Projet Démo').exists():
        project = Project.objects.create(
            name='Projet Démo',
            description='Un projet de démonstration pour tester le Kanban',
            owner=admin
        )
        project.members.add(admin, user)
        print('✅ Projet Démo créé')

        # Créer un board
        board = Board.objects.create(
            name='Board Principal',
            project=project
        )
        print('✅ Board Principal créé')

        # Créer les colonnes par défaut
        col_todo = Column.objects.create(board=board, name='À faire', position=0, color='#6366f1')
        col_progress = Column.objects.create(board=board, name='En cours', position=1, color='#f59e0b')
        col_done = Column.objects.create(board=board, name='Terminé', position=2, color='#10b981')
        print('✅ Colonnes créées (À faire, En cours, Terminé)')

        # Créer quelques tâches de démo
        Task.objects.create(
            title='Première tâche',
            description='Description de la première tâche',
            column=col_todo,
            assigned_to=admin,
            priority='high',
            position=0
        )
        Task.objects.create(
            title='Deuxième tâche',
            description='Une tâche en cours',
            column=col_progress,
            assigned_to=user,
            priority='medium',
            position=0
        )
        Task.objects.create(
            title='Tâche terminée',
            description='Cette tâche est finie',
            column=col_done,
            assigned_to=admin,
            priority='low',
            position=0
        )
        print('✅ Tâches de démo créées')
    else:
        print('ℹ️ Données de démo existent déjà')

    print('\n🎉 Initialisation terminée!')
    print('📍 Accédez à http://127.0.0.1:8000/')
    print('👤 Admin: admin / admin123')
    print('👤 User: user / user123')

if __name__ == '__main__':
    init_demo_data()
