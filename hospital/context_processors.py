# hospital/context_processors.py
from .models import RendezVous
from django.utils import timezone

def notifications(request):
    if not request.user.is_authenticated:
        return {}

    rdv_urgents = RendezVous.objects.filter(
        statut='en_attente',
        urgence__in=['urgent', 'urgence', 'reanimation'],
        date_heure__date=timezone.now().date(),
    ).select_related('patient__utilisateur')

    notifications = [
        {
            'titre': f"RDV {rdv.get_urgence_display()} — {rdv.patient}",
            'message': rdv.motif,
            'date': rdv.date_creation,
            'lu': False,
        }
        for rdv in rdv_urgents
    ]

    return {
        'notifications': notifications,
        'notif_count': len(notifications),
    }