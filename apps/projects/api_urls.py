from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .api_views import ProjectViewSet, BoardViewSet

router = DefaultRouter()
router.register(r'projects', ProjectViewSet, basename='project')
router.register(r'boards', BoardViewSet, basename='board')

urlpatterns = [
    path('', include(router.urls)),
]
