from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import CustomUser


class ConnexionForm(AuthenticationForm):
    """Formulaire de connexion stylisé."""
    username = forms.CharField(
        label='Nom d\'utilisateur',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Votre nom d\'utilisateur',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': '••••••••',
        })
    )


class InscriptionForm(UserCreationForm):
    """Formulaire d'inscription avec rôle."""
    first_name = forms.CharField(
        label='Prénom',
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre prénom'})
    )
    last_name = forms.CharField(
        label='Nom',
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Votre nom'})
    )
    email = forms.EmailField(
        label='Adresse e-mail',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'exemple@email.com'})
    )
    telephone = forms.CharField(
        label='Téléphone',
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+509 XXXX XXXX'})
    )
    role = forms.ChoiceField(
        label='Je suis',
        choices=[
            ('patient',   'Patient'),
            ('medecin',   'Médecin'),
            ('personnel', 'Personnel soignant'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'telephone', 'role', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Choisissez un nom d\'utilisateur'})
        self.fields['username'].label = 'Nom d\'utilisateur'
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': '••••••••'})
        self.fields['password1'].label = 'Mot de passe'
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': '••••••••'})
        self.fields['password2'].label = 'Confirmer le mot de passe'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.telephone = self.cleaned_data.get('telephone', '')
        user.role = self.cleaned_data.get('role', 'patient')
        if commit:
            user.save()
        return user


class ProfilForm(forms.ModelForm):
    """Formulaire de mise à jour du profil utilisateur."""
    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'telephone', 'avatar')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-control'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control'}),
            'telephone':  forms.TextInput(attrs={'class': 'form-control'}),
            'avatar':     forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'first_name': 'Prénom',
            'last_name':  'Nom',
            'email':      'Adresse e-mail',
            'telephone':  'Téléphone',
            'avatar':     'Photo de profil',
        }
