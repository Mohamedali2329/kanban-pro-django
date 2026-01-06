from rest_framework import serializers
from .models import Column, Task, Comment, Label
from apps.accounts.serializers import UserSerializer


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    
    class Meta:
        model = Comment
        fields = ('id', 'content', 'author', 'created_at', 'updated_at')
        read_only_fields = ('id', 'author', 'created_at', 'updated_at')


class LabelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Label
        fields = ('id', 'name', 'color', 'board')
        read_only_fields = ('id',)


class TaskSerializer(serializers.ModelSerializer):
    assignees = UserSerializer(many=True, read_only=True)
    assignee_ids = serializers.PrimaryKeyRelatedField(
        queryset=UserSerializer.Meta.model.objects.all(),
        many=True,
        write_only=True,
        source='assignees',
        required=False
    )
    comments = CommentSerializer(many=True, read_only=True)
    created_by = UserSerializer(read_only=True)
    
    class Meta:
        model = Task
        fields = ('id', 'title', 'description', 'column', 'assignees', 'assignee_ids',
                  'priority', 'position', 'due_date', 'created_by', 'comments',
                  'created_at', 'updated_at')
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')


class ColumnSerializer(serializers.ModelSerializer):
    tasks = TaskSerializer(many=True, read_only=True)
    
    class Meta:
        model = Column
        fields = ('id', 'name', 'board', 'position', 'color', 'tasks', 'created_at')
        read_only_fields = ('id', 'created_at')


class TaskMoveSerializer(serializers.Serializer):
    task_id = serializers.IntegerField()
    column_id = serializers.IntegerField()
    position = serializers.IntegerField(default=0)
