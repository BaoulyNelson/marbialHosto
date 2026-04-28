from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Utilisateur personnalisé avec système de rôles.
    Rôles disponibles : admin, medecin, personnel, patient
    """
    ROLE_CHOICES = [
        ('admin',      'Administrateur'),
        ('medecin',    'Médecin'),
        ('personnel',  'Personnel soignant'),
        ('patient',    'Patient'),
    ]

    role      = models.CharField(max_length=20, choices=ROLE_CHOICES, default='patient', verbose_name='Rôle')
    telephone = models.CharField(max_length=20, blank=True, verbose_name='Téléphone')
    avatar    = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='Photo de profil')

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    # ── Propriétés pratiques ──────────────────────────────────
    @property
    def is_admin_role(self):
        return self.role == 'admin'

    @property
    def is_medecin_role(self):
        return self.role == 'medecin'

    @property
    def is_personnel_role(self):
        return self.role == 'personnel'

    @property
    def is_patient_role(self):
        return self.role == 'patient'

    @property
    def initiales(self):
        if self.first_name and self.last_name:
            return f"{self.first_name[0]}{self.last_name[0]}".upper()
        return self.username[:2].upper()
