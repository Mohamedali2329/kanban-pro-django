from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q

from .models import Project, Board, ProjectMember
from .forms import ProjectForm, BoardForm, InviteMemberForm
from apps.accounts.models import User


class DashboardView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'projects/dashboard.html'
    context_object_name = 'projects'
    
    def get_queryset(self):
        return Project.objects.filter(
            Q(owner=self.request.user) | Q(members=self.request.user)
        ).distinct()


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_form.html'
    
    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        ProjectMember.objects.create(
            project=self.object,
            user=self.request.user,
            role=ProjectMember.Role.ADMIN
        )
        messages.success(self.request, 'Projet créé avec succès!')
        return response
    
    def get_success_url(self):
        return reverse_lazy('projects:project_detail', kwargs={'pk': self.object.pk})


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = 'projects/project_detail.html'
    context_object_name = 'project'
    
    def get_queryset(self):
        return Project.objects.filter(
            Q(owner=self.request.user) | Q(members=self.request.user)
        ).distinct()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['boards'] = self.object.boards.all()
        context['members'] = ProjectMember.objects.filter(project=self.object)
        context['board_form'] = BoardForm()
        context['invite_form'] = InviteMemberForm()
        return context


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = 'projects/project_form.html'
    
    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)
    
    def get_success_url(self):
        return reverse_lazy('projects:project_detail', kwargs={'pk': self.object.pk})


class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    model = Project
    template_name = 'projects/project_confirm_delete.html'
    success_url = reverse_lazy('projects:dashboard')
    
    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user)


@login_required
def create_board(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    
    if request.method == 'POST':
        form = BoardForm(request.POST)
        if form.is_valid():
            board = form.save(commit=False)
            board.project = project
            board.save()
            
            # Create default columns
            from apps.tasks.models import Column
            default_columns = ['À faire', 'En cours', 'Terminé']
            for i, name in enumerate(default_columns):
                Column.objects.create(board=board, name=name, position=i)
            
            messages.success(request, 'Tableau créé avec succès!')
            return redirect('tasks:board_detail', pk=board.pk)
    
    return redirect('projects:project_detail', pk=project_pk)


@login_required
def invite_member(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, owner=request.user)
    
    if request.method == 'POST':
        form = InviteMemberForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            try:
                user = User.objects.get(email=email)
                if not ProjectMember.objects.filter(project=project, user=user).exists():
                    ProjectMember.objects.create(
                        project=project,
                        user=user,
                        role=ProjectMember.Role.MEMBER
                    )
                    messages.success(request, f'{user.email} a été ajouté au projet!')
                else:
                    messages.warning(request, 'Cet utilisateur est déjà membre du projet.')
            except User.DoesNotExist:
                messages.error(request, 'Aucun utilisateur trouvé avec cet email.')
    
    return redirect('projects:project_detail', pk=project_pk)
