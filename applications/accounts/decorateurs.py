"""
Décorateurs d'authentification et de permissions - Pharmacie Pro
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def permission_requise(permission):
    """Décorateur vérifiant une permission spécifique du rôle."""
    def decorateur(vue_func):
        @wraps(vue_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('authentification:connexion')
            if not request.user.a_permission(permission):
                messages.error(
                    request,
                    'Vous n\'avez pas la permission d\'effectuer cette action.'
                )
                return redirect('tableau_bord:accueil')
            return vue_func(request, *args, **kwargs)
        return wrapper
    return decorateur


def admin_requis(vue_func):
    """Décorateur réservant l'accès aux administrateurs."""
    @wraps(vue_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('authentification:connexion')
        if not (request.user.is_superuser or
                (request.user.role and request.user.role.code == 'administrateur')):
            messages.error(request, 'Accès réservé aux administrateurs.')
            return redirect('tableau_bord:accueil')
        return vue_func(request, *args, **kwargs)
    return wrapper


def pharmacien_requis(vue_func):
    """Décorateur pour les actions réservées aux pharmaciens."""
    @wraps(vue_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('authentification:connexion')
        if not request.user.is_superuser:
            if not request.user.role or request.user.role.code not in ['administrateur', 'pharmacien']:
                messages.error(request, 'Accès réservé aux pharmaciens.')
                return redirect('tableau_bord:accueil')
        return vue_func(request, *args, **kwargs)
    return wrapper
