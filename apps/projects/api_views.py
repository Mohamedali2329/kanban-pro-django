from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q

from .models import Project, Board, ProjectMember
from .serializers import ProjectSerializer, ProjectCreateSerializer, BoardSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Project.objects.filter(
            Q(owner=self.request.user) | Q(members=self.request.user)
        ).distinct()
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ProjectCreateSerializer
        return ProjectSerializer
    
    def perform_create(self, serializer):
        project = serializer.save(owner=self.request.user)
        ProjectMember.objects.create(
            project=project,
            user=self.request.user,
            role=ProjectMember.Role.ADMIN
        )
    
    @action(detail=True, methods=['post'])
    def invite(self, request, pk=None):
        project = self.get_object()
        email = request.data.get('email')
        role = request.data.get('role', ProjectMember.Role.MEMBER)
        
        from apps.accounts.models import User
        try:
            user = User.objects.get(email=email)
            member, created = ProjectMember.objects.get_or_create(
                project=project,
                user=user,
                defaults={'role': role}
            )
            if created:
                return Response({'message': 'User invited successfully'})
            return Response({'message': 'User is already a member'}, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


class BoardViewSet(viewsets.ModelViewSet):
    serializer_class = BoardSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Board.objects.filter(
            Q(project__owner=self.request.user) | Q(project__members=self.request.user)
        ).distinct()
    
    def perform_create(self, serializer):
        board = serializer.save()
        from apps.tasks.models import Column
        default_columns = ['À faire', 'En cours', 'Terminé']
        for i, name in enumerate(default_columns):
            Column.objects.create(board=board, name=name, position=i)
