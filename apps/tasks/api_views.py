from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, F

from .models import Column, Task, Comment, Label
from .serializers import ColumnSerializer, TaskSerializer, CommentSerializer, LabelSerializer, TaskMoveSerializer


class ColumnViewSet(viewsets.ModelViewSet):
    serializer_class = ColumnSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Column.objects.filter(
            Q(board__project__owner=self.request.user) | 
            Q(board__project__members=self.request.user)
        ).distinct()


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Task.objects.filter(
            Q(column__board__project__owner=self.request.user) | 
            Q(column__board__project__members=self.request.user)
        ).distinct()
    
    def perform_create(self, serializer):
        column = serializer.validated_data['column']
        position = column.tasks.count()
        serializer.save(created_by=self.request.user, position=position)
    
    @action(detail=False, methods=['post'])
    def move(self, request):
        serializer = TaskMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            task = Task.objects.get(pk=serializer.validated_data['task_id'])
            new_column = Column.objects.get(pk=serializer.validated_data['column_id'])
            position = serializer.validated_data['position']
            
            # Update positions
            Task.objects.filter(column=task.column, position__gt=task.position).update(
                position=F('position') - 1
            )
            Task.objects.filter(column=new_column, position__gte=position).update(
                position=F('position') + 1
            )
            
            task.column = new_column
            task.position = position
            task.save()
            
            return Response({'success': True})
        except (Task.DoesNotExist, Column.DoesNotExist):
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Comment.objects.filter(
            Q(task__column__board__project__owner=self.request.user) | 
            Q(task__column__board__project__members=self.request.user)
        ).distinct()
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class LabelViewSet(viewsets.ModelViewSet):
    serializer_class = LabelSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Label.objects.filter(
            Q(board__project__owner=self.request.user) | 
            Q(board__project__members=self.request.user)
        ).distinct()
