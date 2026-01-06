from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('boards/<int:pk>/', views.BoardDetailView.as_view(), name='board_detail'),
    path('boards/<int:board_pk>/columns/create/', views.create_column, name='create_column'),
    path('columns/<int:pk>/delete/', views.delete_column, name='delete_column'),
    path('columns/<int:column_pk>/tasks/create/', views.create_task, name='create_task'),
    path('tasks/<int:pk>/', views.task_detail, name='task_detail'),
    path('tasks/<int:pk>/update/', views.update_task, name='update_task'),
    path('tasks/<int:pk>/delete/', views.delete_task, name='delete_task'),
    path('tasks/<int:task_pk>/comments/', views.add_comment, name='add_comment'),
    path('tasks/move/', views.move_task, name='move_task'),
]
