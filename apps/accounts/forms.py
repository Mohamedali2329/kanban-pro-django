from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from .models import User


class CustomUserCreationForm(forms.ModelForm):
    """Formulaire d'inscription simplifié"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500',
            'placeholder': 'votre@email.com'
        })
    )
    username = forms.CharField(
        min_length=3,
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500',
            'placeholder': "Nom d'utilisateur"
        })
    )
    password = forms.CharField(
        min_length=4,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Mot de passe (4 caractères min)'
        })
    )
    
    class Meta:
        model = User
        fields = ('email', 'username', 'password')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class CustomAuthenticationForm(forms.Form):
    """Formulaire de connexion simplifié - accepte email ou username"""
    login = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': 'Email ou nom d\'utilisateur',
            'autofocus': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent',
            'placeholder': 'Mot de passe'
        })
    )
    
    def clean(self):
        login = self.cleaned_data.get('login')
        password = self.cleaned_data.get('password')
        
        if login and password:
            # Chercher par email ou username
            try:
                if '@' in login:
                    user = User.objects.get(email=login)
                else:
                    user = User.objects.get(username=login)
                
                if user.check_password(password):
                    self.user = user
                else:
                    raise forms.ValidationError('Mot de passe incorrect')
            except User.DoesNotExist:
                raise forms.ValidationError('Compte non trouvé')
        
        return self.cleaned_data
    
    def get_user(self):
        return getattr(self, 'user', None)


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'avatar', 'bio')
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500',
                'rows': 4
            }),
        }
