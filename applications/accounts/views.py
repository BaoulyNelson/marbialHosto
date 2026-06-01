from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ConnexionForm, InscriptionForm, ProfilForm
from .models import CustomUser
from django.db import models
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.db.models import Q

from .models import CustomUser, Role, JournalActivite
from .forms import FormulaireChangementMotDePasse, FormulaireRole
from .decorateurs import permission_requise, admin_requis


def connexion_view(request):
    if request.user.is_authenticated:
        return redirect("hospital:dashboard")
    if request.method == "POST":
        form = ConnexionForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(
                request, f"Bienvenue, {user.get_full_name() or user.username} !"
            )
            return redirect(request.GET.get("next", "hospital:dashboard"))
        else:
            messages.error(request, "Identifiants incorrects. Veuillez réessayer.")
    else:
        form = ConnexionForm(request)
    return render(request, "accounts/connexion.html", {"form": form})


def deconnexion_view(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté avec succès.")
    return redirect("hospital:accueil")


def inscription_view(request):
    """
    Inscription publique — uniquement pour les visiteurs non connectés.
    Les admins utilisent accounts:creer_utilisateur à la place.
    """
    if request.user.is_authenticated:
        return redirect("hospital:dashboard")
    if request.method == "POST":
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request, f"Compte créé avec succès ! Bienvenue, {user.first_name} !"
            )
            return redirect("hospital:dashboard")
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = InscriptionForm()
    return render(request, "accounts/inscription.html", {"form": form})


@login_required
def creer_utilisateur_view(request):
    """
    Création d'un utilisateur par un admin connecté.
    Le nouvel utilisateur N'est PAS connecté automatiquement.
    """
    if not (request.user.is_admin_role or request.user.is_superuser):
        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect("hospital:dashboard")

    if request.method == "POST":
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()  # sauvegarde sans login
            messages.success(
                request,
                f"Utilisateur « {user.get_full_name() or user.username} » "
                f"créé avec le rôle « {user.get_role_display()} ».",
            )
            return redirect("accounts:liste_utilisateurs")
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = InscriptionForm()

    return render(request, "accounts/creer_utilisateur.html", {"form": form})


@login_required
def liste_utilisateurs_view(request):
    """Liste de tous les utilisateurs — admin seulement."""
    if not (request.user.is_admin_role or request.user.is_superuser):
        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect("hospital:dashboard")

    q = request.GET.get("q", "")
    users = CustomUser.objects.order_by("-date_joined")
    if q:
        from django.db.models import Q

        users = users.filter(
            Q(username__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
        )
    role = request.GET.get("role", "")
    if role:
        users = users.filter(role=role)

    return render(
        request,
        "accounts/liste_utilisateurs.html",
        {
            "users": users,
            "q": q,
            "role_filtre": role,
            "roles": CustomUser.ROLE_CHOICES,
        },
    )


@login_required
def toggle_actif_view(request, pk):
    """Active / désactive un utilisateur — admin seulement."""
    if not (request.user.is_admin_role or request.user.is_superuser):
        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect("hospital:dashboard")
    if request.method == "POST":
        user = get_object_or_404(CustomUser, pk=pk)
        if user == request.user:
            messages.warning(
                request, "Vous ne pouvez pas désactiver votre propre compte."
            )
        else:
            user.is_active = not user.is_active
            user.save()
            etat = "activé" if user.is_active else "désactivé"
            messages.success(
                request, f"Compte de {user.get_full_name() or user.username} {etat}."
            )
    return redirect("accounts:liste_utilisateurs")


@login_required
def profil_view(request):
    if request.method == "POST":
        form = ProfilForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès !")
            return redirect("accounts:profil")
        else:
            messages.error(request, "Veuillez corriger les erreurs.")
    else:
        form = ProfilForm(instance=request.user)
    return render(request, "accounts/profil.html", {"form": form})


@login_required
def changer_mot_de_passe(request):
    """Changer le mot de passe."""
    if request.method == "POST":
        formulaire = FormulaireChangementMotDePasse(request.user, request.POST)
        if formulaire.is_valid():
            formulaire.save()
            messages.success(
                request, "Mot de passe modifié avec succès. Reconnectez-vous."
            )
            return redirect("accounts:connexion")
    else:
        formulaire = FormulaireChangementMotDePasse(request.user)

    return render(
        request,
        "authentification/changer_mot_de_passe.html",
        {"formulaire": formulaire},
    )


@login_required
@admin_requis
def liste_roles(request):
    """Liste des rôles."""
    roles = Role.objects.annotate(
        nb_utilisateurs=models.Count("utilisateurs")
    ).order_by("nom")
    return render(request, "authentification/roles.html", {"roles": roles})


@login_required
@admin_requis
def creer_role(request):
    """Créer un rôle."""
    if request.method == "POST":
        formulaire = FormulaireRole(request.POST)
        if formulaire.is_valid():
            role = formulaire.save()
            messages.success(request, f'Rôle "{role.nom}" créé.')
            return redirect("authentification:liste_roles")
    else:
        formulaire = FormulaireRole()
    return render(
        request,
        "authentification/formulaire_role.html",
        {"formulaire": formulaire, "titre": "Créer un rôle"},
    )


@login_required
@admin_requis
def modifier_role(request, pk):
    """Modifier un rôle."""
    role = _obtenir_objet_ou_404(Role, pk=pk)
    if request.method == "POST":
        formulaire = FormulaireRole(request.POST, instance=role)
        if formulaire.is_valid():
            formulaire.save()
            messages.success(request, f'Rôle "{role.nom}" modifié.')
            return redirect("authentification:liste_roles")
    else:
        formulaire = FormulaireRole(instance=role)
    return render(
        request,
        "authentification/formulaire_role.html",
        {"formulaire": formulaire, "titre": "Modifier le rôle", "role": role},
    )


@login_required
@admin_requis
def journal_activites(request):
    """Journal des activités système."""
    activites = JournalActivite.objects.select_related("utilisateur").order_by(
        "-date_heure"
    )

    type_filtre = request.GET.get("type", "")
    user_filtre = request.GET.get("utilisateur", "")
    date_debut = request.GET.get("date_debut", "")
    date_fin = request.GET.get("date_fin", "")

    if type_filtre:
        activites = activites.filter(type_action=type_filtre)
    if user_filtre:
        activites = activites.filter(utilisateur__id=user_filtre)
    if date_debut:
        activites = activites.filter(date_heure__date__gte=date_debut)
    if date_fin:
        activites = activites.filter(date_heure__date__lte=date_fin)

    paginator = Paginator(activites, 50)
    page = paginator.get_page(request.GET.get("page"))

    utilisateurs = CustomUser.objects.filter(is_active=True)

    return render(
        request,
        "authentification/journal.html",
        {
            "activites": page,
            "utilisateurs": utilisateurs,
            "type_filtre": type_filtre,
            "types_action": JournalActivite.TYPES_ACTION,
        },
    )


# Pages d'erreur
def erreur_400(request, exception=None):
    return render(request, "erreurs/400.html", status=400)


def erreur_403(request, exception=None):
    return render(request, "erreurs/403.html", status=403)


def erreur_404(request, exception=None):
    return render(request, "erreurs/404.html", status=404)


def erreur_500(request):
    return render(request, "erreurs/500.html", status=500)


# Fonctions utilitaires internes
def _obtenir_ip(request):
    x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded:
        return x_forwarded.split(",")[0]
    return request.META.get("REMOTE_ADDR")


def _obtenir_objet_ou_404(model, **kwargs):
    from django.shortcuts import get_object_or_404

    return get_object_or_404(model, **kwargs)


# Import nécessaire pour l'annotation
from django.db import models as django_models
