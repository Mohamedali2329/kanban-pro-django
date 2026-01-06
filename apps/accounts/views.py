from django.shortcuts import redirect, render
from django.contrib.auth import login, logout
from django.contrib.auth.views import LogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, UpdateView, View
from django.urls import reverse_lazy
from django.contrib import messages

from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserProfileForm
from .models import User


class RegisterView(CreateView):
    model = User
    form_class = CustomUserCreationForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('projects:dashboard')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, 'Bienvenue ! Votre compte a été créé.')
        return response
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('projects:dashboard')
        return super().dispatch(request, *args, **kwargs)


class CustomLoginView(View):
    """Vue de connexion simplifiée"""
    template_name = 'accounts/login.html'
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('projects:dashboard')
        form = CustomAuthenticationForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        form = CustomAuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user:
                login(request, user)
                messages.success(request, f'Bonjour {user.username} !')
                next_url = request.GET.get('next', 'projects:dashboard')
                return redirect(next_url)
        return render(request, self.template_name, {'form': form})


class CustomLogoutView(View):
    """Déconnexion simple"""
    def get(self, request):
        logout(request)
        messages.info(request, 'Déconnecté avec succès.')
        return redirect('accounts:login')
    
    def post(self, request):
        return self.get(request)


class ProfileView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = 'accounts/profile.html'
    success_url = reverse_lazy('accounts:profile')
    
    def get_object(self):
        return self.request.user
    
    def form_valid(self, form):
        messages.success(self.request, 'Profil mis à jour!')
        return super().form_valid(form)
