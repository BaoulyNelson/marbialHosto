from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_requis(*roles):
    """Décorateur : restreint l'accès à certains rôles."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('accounts:connexion')
            if request.user.role not in roles and not request.user.is_superuser:
                messages.error(request, "Accès refusé : vous n'avez pas les droits nécessaires.")
                return redirect('hospital:dashboard')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def admin_requis(view_func):
    return role_requis('admin')(view_func)


def medecin_ou_admin(view_func):
    return role_requis('admin', 'medecin')(view_func)


def personnel_ou_plus(view_func):
    return role_requis('admin', 'medecin', 'personnel')(view_func)
