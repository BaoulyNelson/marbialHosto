from django import forms
from .models import CustomUser

from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    UserCreationForm,
)
from django.contrib.auth.password_validation import validate_password

from .models import CustomUser, Role


class ConnexionForm(AuthenticationForm):
    """Formulaire de connexion stylisé."""

    username = forms.CharField(
        label="Identifiant ou email",  # ← modifié
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "nom_utilisateur ou email@...",  # ← modifié
                "autofocus": True,
            }
        ),
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "••••••••",
            }
        ),
    )


class InscriptionForm(UserCreationForm):
    """Formulaire d'inscription avec rôle."""

    first_name = forms.CharField(
        label="Prénom",
        max_length=100,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Votre prénom"}
        ),
    )
    last_name = forms.CharField(
        label="Nom",
        max_length=100,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Votre nom"}
        ),
    )
    email = forms.EmailField(
        label="Adresse e-mail",
        widget=forms.EmailInput(
            attrs={"class": "form-control", "placeholder": "exemple@email.com"}
        ),
    )
    telephone = forms.CharField(
        label="Téléphone",
        max_length=20,
        required=False,
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "+509 XXXX XXXX"}
        ),
    )
    role = forms.ChoiceField(
        label="Je suis",
        choices=[
            ("patient", "Patient"),
            ("medecin", "Médecin"),
            ("personnel", "Personnel soignant"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = CustomUser
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "telephone",
            "role",
            "password1",
            "password2",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Choisissez un nom d'utilisateur"}
        )
        self.fields["username"].label = "Nom d'utilisateur"
        self.fields["password1"].widget.attrs.update(
            {"class": "form-control", "placeholder": "••••••••"}
        )
        self.fields["password1"].label = "Mot de passe"
        self.fields["password2"].widget.attrs.update(
            {"class": "form-control", "placeholder": "••••••••"}
        )
        self.fields["password2"].label = "Confirmer le mot de passe"

    def save(self, commit=True):
        user = super().save(commit=False)
        user.telephone = self.cleaned_data.get("telephone", "")
        user.role = self.cleaned_data.get("role", "patient")
        if commit:
            user.save()
        return user


class ProfilForm(forms.ModelForm):
    """Formulaire de mise à jour du profil utilisateur."""

    class Meta:
        model = CustomUser
        fields = ("first_name", "last_name", "email", "telephone", "avatar")
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telephone": forms.TextInput(attrs={"class": "form-control"}),
            "avatar": forms.FileInput(attrs={"class": "form-control"}),
        }
        labels = {
            "first_name": "Prénom",
            "last_name": "Nom",
            "email": "Adresse e-mail",
            "telephone": "Téléphone",
            "avatar": "Photo de profil",
        }


class FormulaireCreationUtilisateur(forms.ModelForm):
    """Formulaire de création d'utilisateur."""

    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )
    password2 = forms.CharField(
        label="Confirmer le mot de passe",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = CustomUser
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "telephone",
            "role",
            "poste",
            "date_embauche",
            "is_active",
            "avatar",
        ]
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telephone": forms.TextInput(attrs={"class": "form-control"}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "poste": forms.TextInput(attrs={"class": "form-control"}),
            "date_embauche": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {
            "username": "Identifiant",
            "first_name": "Prénom",
            "last_name": "Nom",
            "email": "Email",
            "is_active": "Compte actif",
        }

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        if p1:
            validate_password(p1)
        return cleaned_data

    def save(self, commit=True):
        utilisateur = super().save(commit=False)
        utilisateur.set_password(self.cleaned_data["password1"])
        if commit:
            utilisateur.save()
        return utilisateur


class FormulaireModificationUtilisateur(forms.ModelForm):
    """Formulaire de modification d'utilisateur."""

    class Meta:
        model = CustomUser
        fields = [
            "first_name",
            "last_name",
            "email",
            "telephone",
            "adresse",
            "role",
            "poste",
            "date_embauche",
            "date_naissance",
            "is_active",
            "avatar",
            "notifications_email",
            "theme",
        ]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telephone": forms.TextInput(attrs={"class": "form-control"}),
            "adresse": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "role": forms.Select(attrs={"class": "form-select"}),
            "poste": forms.TextInput(attrs={"class": "form-control"}),
            "date_embauche": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
            "date_naissance": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
            "theme": forms.Select(
                attrs={"class": "form-select"},
                choices=[("clair", "Clair"), ("sombre", "Sombre")],
            ),
        }


class FormulaireChangementMotDePasse(PasswordChangeForm):
    """Formulaire de changement de mot de passe."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    old_password = forms.CharField(
        label="Mot de passe actuel",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )
    new_password1 = forms.CharField(
        label="Nouveau mot de passe",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )
    new_password2 = forms.CharField(
        label="Confirmer le nouveau mot de passe",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )


class FormulaireRole(forms.ModelForm):
    """Formulaire de gestion des rôles."""

    class Meta:
        model = Role
        fields = [
            "nom",
            "code",
            "description",
            "peut_vendre",
            "peut_gerer_stock",
            "peut_gerer_achats",
            "peut_voir_rapports",
            "peut_gerer_employes",
            "peut_gerer_parametres",
            "peut_gerer_clients",
            "peut_gerer_fournisseurs",
            "peut_voir_caisse",
            "peut_annuler_ventes",
            "peut_appliquer_remises",
            "actif",
        ]
        widgets = {
            "nom": forms.TextInput(attrs={"class": "form-control"}),
            "code": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
