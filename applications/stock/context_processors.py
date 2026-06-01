"""Context processors du stock - Pharmacie Pro"""
from django.utils import timezone
from datetime import timedelta

def alertes_stock(request):
    """Injecte le nombre d'alertes stock dans tous les templates."""
    if not request.user.is_authenticated:
        return {}
    try:
        from .models import AlerteStock
        nb_alertes = AlerteStock.objects.filter(est_resolue=False).count()
        return {'nb_alertes_stock': nb_alertes}
    except Exception:
        return {'nb_alertes_stock': 0}
