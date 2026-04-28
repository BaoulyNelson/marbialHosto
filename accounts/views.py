from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ConnexionForm, InscriptionForm, ProfilForm
from .models import CustomUser


def connexion_view(request):
    if request.user.is_authenticated:
        return redirect('hospital:dashboard')
    if request.method == 'POST':
        form = ConnexionForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenue, {user.get_full_name() or user.username} !')
            return redirect(request.GET.get('next', 'hospital:dashboard'))
        else:
            messages.error(request, 'Identifiants incorrects. Veuillez réessayer.')
    else:
        form = ConnexionForm(request)
    return render(request, 'accounts/connexion.html', {'form': form})


def deconnexion_view(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté avec succès.')
    return redirect('accounts:connexion')


def inscription_view(request):
    """
    Inscription publique — uniquement pour les visiteurs non connectés.
    Les admins utilisent accounts:creer_utilisateur à la place.
    """
    if request.user.is_authenticated:
        return redirect('hospital:dashboard')
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Compte créé avec succès ! Bienvenue, {user.first_name} !')
            return redirect('hospital:dashboard')
        else:
            messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
    else:
        form = InscriptionForm()
    return render(request, 'accounts/inscription.html', {'form': form})


@login_required
def creer_utilisateur_view(request):
    """
    Création d'un utilisateur par un admin connecté.
    Le nouvel utilisateur N'est PAS connecté automatiquement.
    """
    if not (request.user.is_admin_role or request.user.is_superuser):
        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect('hospital:dashboard')

    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()          # sauvegarde sans login
            messages.success(
                request,
                f'Utilisateur « {user.get_full_name() or user.username} » '
                f'créé avec le rôle « {user.get_role_display()} ».'
            )
            return redirect('accounts:liste_utilisateurs')
        else:
            messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
    else:
        form = InscriptionForm()

    return render(request, 'accounts/creer_utilisateur.html', {'form': form})


@login_required
def liste_utilisateurs_view(request):
    """Liste de tous les utilisateurs — admin seulement."""
    if not (request.user.is_admin_role or request.user.is_superuser):
        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect('hospital:dashboard')

    q     = request.GET.get('q', '')
    users = CustomUser.objects.order_by('-date_joined')
    if q:
        from django.db.models import Q
        users = users.filter(
            Q(username__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(email__icontains=q)
        )
    role = request.GET.get('role', '')
    if role:
        users = users.filter(role=role)

    return render(request, 'accounts/liste_utilisateurs.html', {
        'users': users,
        'q': q,
        'role_filtre': role,
        'roles': CustomUser.ROLE_CHOICES,
    })


@login_required
def toggle_actif_view(request, pk):
    """Active / désactive un utilisateur — admin seulement."""
    if not (request.user.is_admin_role or request.user.is_superuser):
        messages.error(request, "Accès réservé aux administrateurs.")
        return redirect('hospital:dashboard')
    if request.method == 'POST':
        user = get_object_or_404(CustomUser, pk=pk)
        if user == request.user:
            messages.warning(request, "Vous ne pouvez pas désactiver votre propre compte.")
        else:
            user.is_active = not user.is_active
            user.save()
            etat = "activé" if user.is_active else "désactivé"
            messages.success(request, f'Compte de {user.get_full_name() or user.username} {etat}.')
    return redirect('accounts:liste_utilisateurs')


@login_required
def profil_view(request):
    if request.method == 'POST':
        form = ProfilForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour avec succès !')
            return redirect('accounts:profil')
        else:
            messages.error(request, 'Veuillez corriger les erreurs.')
    else:
        form = ProfilForm(instance=request.user)
    return render(request, 'accounts/profil.html', {'form': form})
