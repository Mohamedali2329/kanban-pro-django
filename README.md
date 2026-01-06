# Kanban Task Manager

Application de gestion de tâches collaborative de type Kanban, construite avec Django.

## 🚀 Fonctionnalités

- ✅ Authentification (inscription, connexion, profil)
- ✅ Gestion de projets
- ✅ Tableaux Kanban avec colonnes personnalisables
- ✅ Tâches avec priorités, dates limites et assignations
- ✅ Drag & Drop pour déplacer les tâches
- ✅ Commentaires sur les tâches
- ✅ Invitations de membres
- ✅ API REST complète
- ✅ WebSocket pour les mises à jour en temps réel

## 📋 Prérequis

- Python 3.10+
- pip

## 🛠️ Installation

### 1. Créer un environnement virtuel

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Configurer l'environnement

```bash
copy .env.example .env
```

### 4. Appliquer les migrations

```bash
python manage.py migrate
```

### 5. Créer un superutilisateur

```bash
python manage.py createsuperuser
```

### 6. Lancer le serveur

```bash
python manage.py runserver
```

Accédez à http://localhost:8000

## 🐳 Docker (optionnel)

```bash
docker-compose up --build
```

## 📁 Structure du Projet

```
projet django/
├── config/              # Configuration Django
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   ├── accounts/        # Authentification
│   │   ├── models.py    # User personnalisé
│   │   ├── views.py     # Login, Register, Profile
│   │   ├── api_views.py # API REST
│   │   └── ...
│   ├── projects/        # Projets et Tableaux
│   │   ├── models.py    # Project, Board, ProjectMember
│   │   ├── views.py     # Dashboard, CRUD Projets
│   │   └── ...
│   └── tasks/           # Tâches et Colonnes
│       ├── models.py    # Column, Task, Comment, Label
│       ├── views.py     # Kanban Board, CRUD Tâches
│       ├── consumers.py # WebSocket
│       └── ...
├── templates/           # Templates HTML
├── static/              # Fichiers statiques
├── requirements.txt
└── manage.py
```

## 👥 Répartition des Tâches (3 développeurs)

### Développeur 1 - Backend
- Modèles de données
- API REST (ViewSets, Serializers)
- Authentification JWT
- Permissions

### Développeur 2 - Frontend
- Templates HTML
- Interface Kanban (drag & drop)
- Formulaires
- Design responsive (Tailwind CSS)

### Développeur 3 - Intégration
- WebSockets (temps réel)
- Notifications
- Tests
- Déploiement

## 🔗 API Endpoints

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/token/` | Obtenir JWT token |
| POST | `/api/token/refresh/` | Rafraîchir token |
| GET | `/api/users/me/` | Profil utilisateur |
| GET/POST | `/api/projects/` | Liste/Créer projets |
| GET/POST | `/api/boards/` | Liste/Créer tableaux |
| GET/POST | `/api/columns/` | Liste/Créer colonnes |
| GET/POST | `/api/tasks/` | Liste/Créer tâches |
| POST | `/api/tasks/move/` | Déplacer tâche |
| GET/POST | `/api/comments/` | Commentaires |

## 📝 License

MIT
