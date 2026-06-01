"""
Context processors pour le tableau de bord - Pharmacie Pro
"""

from django.utils import timezone
from applications.ventes.models import Vente
from django.db.models import Sum


def statistiques_rapides(request):
    """Injecte des statistiques rapides dans tous les templates."""
    if not request.user.is_authenticated:
        return {}

    today = timezone.now().date()
    ca_today = Vente.objects.filter(
        statut='validee',
        date_vente__date=today
    ).aggregate(total=Sum('montant_total'))['total'] or 0

    return {
        'ca_today_global': ca_today,
    }
