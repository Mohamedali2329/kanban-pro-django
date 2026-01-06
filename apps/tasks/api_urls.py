from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .api_views import ColumnViewSet, TaskViewSet, CommentViewSet, LabelViewSet

router = DefaultRouter()
router.register(r'columns', ColumnViewSet, basename='column')
router.register(r'tasks', TaskViewSet, basename='task')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'labels', LabelViewSet, basename='label')

urlpatterns = [
    path('', include(router.urls)),
]
