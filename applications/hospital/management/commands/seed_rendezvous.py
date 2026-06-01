# hospital/management/commands/seed_rendezvous.py

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from applications.hospital.models import RendezVous, Patient, Medecin, Clinique
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Crée des rendez-vous de démonstration pour marbialHosto'

    def handle(self, *args, **kwargs):
        patients  = list(Patient.objects.all()[:3])
        medecins  = list(Medecin.objects.all()[:3])
        cliniques = list(Clinique.objects.filter(actif=True)[:3])
        admin     = User.objects.filter(is_superuser=True).first()

        if not all([patients, medecins, cliniques]):
            self.stdout.write(self.style.ERROR(
                'Il faut au moins 1 patient, 1 médecin et 1 clinique en base.'
            ))
            return

        maintenant = timezone.now()

        rdvs = [
            # ── Passés ────────────────────────────────────────────────
            {
                'patient':    patients[0],
                'medecin':    medecins[0],
                'clinique':   cliniques[0],
                'date_heure': maintenant - timedelta(days=10, hours=2),
                'motif':      'Douleurs abdominales persistantes depuis 3 jours',
                'statut':     'termine',
                'urgence':    'normal',
                "notes": "Patient examiné. Prescription d'antispasmodiques. Contrôle dans 2 semaines.",
            },
            {
                'patient':    patients[1],
                'medecin':    medecins[1],
                'clinique':   cliniques[1],
                'date_heure': maintenant - timedelta(days=7, hours=4),
                'motif':      'Fièvre élevée et maux de tête intenses',
                'statut':     'termine',
                'urgence':    'urgent',
                "notes": "Suspicion de paludisme. Bilan sanguin demandé. Traitement préventif initié.",
            },
            {
                'patient':    patients[2],
                'medecin':    medecins[2],
                'clinique':   cliniques[2],
                'date_heure': maintenant - timedelta(days=5),
                'motif':      'Suivi post-opératoire',
                'statut':     'termine',
                'urgence':    'normal',
                "notes": "Cicatrisation satisfaisante. Pas de complication observée.",
            },
            {
                'patient':    patients[0],
                'medecin':    medecins[2],
                'clinique':   cliniques[0],
                'date_heure': maintenant - timedelta(days=3, hours=1),
                'motif':      'Perte de connaissance brève au domicile',
                'statut':     'termine',
                'urgence':    'urgence',
                "notes": "ECG normal. Tension artérielle stabilisée. Observation 24h recommandée.",
            },
            {
                'patient':    patients[1],
                'medecin':    medecins[0],
                'clinique':   cliniques[1],
                'date_heure': maintenant - timedelta(days=1, hours=3),
                'motif':      'Contrôle tension artérielle',
                'statut':     'annule',
                'urgence':    'normal',
                "notes": "Patient absent au rendez-vous.",
            },

            # ── Aujourd'hui ───────────────────────────────────────────
            {
                'patient':    patients[2],
                'medecin':    medecins[0],
                'clinique':   cliniques[2],
                'date_heure': maintenant + timedelta(hours=1),
                'motif':      'Consultation générale — bilan annuel',
                'statut':     'confirme',
                'urgence':    'normal',
                "notes":      '',
            },
            {
                'patient':    patients[0],
                'medecin':    medecins[1],
                'clinique':   cliniques[0],
                'date_heure': maintenant + timedelta(hours=3),
                'motif':      'Traumatisme crânien léger suite à une chute',
                'statut':     'en_attente',
                'urgence':    'urgent',
                "notes":      '',
            },

            # ── Futurs ────────────────────────────────────────────────
            {
                'patient':    patients[1],
                'medecin':    medecins[2],
                'clinique':   cliniques[1],
                'date_heure': maintenant + timedelta(days=2, hours=2),
                'motif':      'Douleurs thoraciques récurrentes',
                'statut':     'confirme',
                'urgence':    'urgent',
                "notes":      '',
            },
            {
                'patient':    patients[2],
                'medecin':    medecins[1],
                'clinique':   cliniques[2],
                'date_heure': maintenant + timedelta(days=4),
                'motif':      'Consultation pédiatrique — enfant de 6 ans',
                'statut':     'en_attente',
                'urgence':    'normal',
                "notes":      '',
            },
            {
                'patient':    patients[0],
                'medecin':    medecins[0],
                'clinique':   cliniques[0],
                'date_heure': maintenant + timedelta(days=6, hours=5),
                'motif':      'État critique — insuffisance respiratoire aiguë',
                'statut':     'confirme',
                'urgence':    'reanimation',
                "notes":      'Transfert en unité de soins intensifs prévu.',
            },
        ]

        created = 0
        for data in rdvs:
            rdv, is_new = RendezVous.objects.get_or_create(
                patient=data['patient'],
                medecin=data['medecin'],
                date_heure=data['date_heure'],
                defaults={**data, 'cree_par': admin}
            )
            if is_new:
                created += 1

        self.stdout.write(self.style.SUCCESS(
            f'✅ {created} rendez-vous créés ({len(rdvs) - created} déjà existants).'
        ))