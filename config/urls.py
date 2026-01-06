"""URL configuration for Kanban project."""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.projects.urls')),
    path('accounts/', include('apps.accounts.urls')),
    path('tasks/', include('apps.tasks.urls')),
    path('ai/', include(('apps.ai.urls', 'ai_pages'), namespace='ai')),  # Page IA
    
    # API
    path('api/', include('apps.accounts.api_urls')),
    path('api/', include('apps.projects.api_urls')),
    path('api/', include('apps.tasks.api_urls')),
    path('api/ai/', include(('apps.ai.urls', 'ai_api'), namespace='ai_api')),  # API IA
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
