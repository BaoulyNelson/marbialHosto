from django.db import models, transaction
from django.conf import settings
from datetime import date


# ═══════════════════════════════════════════════════════════════
#  UTILITAIRE : générateur de matricule séquentiel atomique
# ═══════════════════════════════════════════════════════════════
class CompteurInterne(models.Model):
    """
    Table interne de compteurs atomiques.
    Une ligne par préfixe (ex. "MED", "PER", "PAT-20250601").
    Jamais instanciée directement — utilisez next_sequence().
    """
    cle     = models.CharField(max_length=20, unique=True)
    valeur  = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = 'hospital'   # ← ajustez selon votre app
        verbose_name = 'Compteur interne'

    @classmethod
    def next_sequence(cls, cle: str) -> int:
        """
        Retourne le prochain entier pour `cle`, de façon atomique
        (SELECT … FOR UPDATE — pas de doublon même sous charge).
        """
        with transaction.atomic():
            obj, _ = cls.objects.select_for_update().get_or_create(
                cle=cle, defaults={'valeur': 0}
            )
            obj.valeur += 1
            obj.save(update_fields=['valeur'])
            return obj.valeur


def _gen_matricule_medecin() -> str:
    """MED-000001, MED-000002 …"""
    n = CompteurInterne.next_sequence('MED')
    return f"MED-{n:06d}"


def _gen_matricule_personnel() -> str:
    """PER-000001, PER-000002 …"""
    n = CompteurInterne.next_sequence('PER')
    return f"PER-{n:06d}"


def _gen_numero_dossier() -> str:
    """PAT-20250601-0001 — séquence repart à 1 chaque jour."""
    cle = f"PAT-{date.today().strftime('%Y%m%d')}"
    n = CompteurInterne.next_sequence(cle)
    return f"{cle}-{n:04d}"


# ═══════════════════════════════════════════════════════════════
#  CLINIQUE
# ═══════════════════════════════════════════════════════════════
class Clinique(models.Model):
    nom           = models.CharField(max_length=150, verbose_name='Nom de la clinique')
    adresse       = models.TextField(verbose_name='Adresse')
    telephone     = models.CharField(max_length=20, blank=True)
    email         = models.EmailField(blank=True)
    description   = models.TextField(blank=True, verbose_name='Description')
    actif         = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Clinique'
        ordering = ['nom']

    def __str__(self):
        return self.nom


# ═══════════════════════════════════════════════════════════════
#  SPÉCIALITÉ
# ═══════════════════════════════════════════════════════════════
class Specialite(models.Model):
    nom         = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Spécialité'
        ordering = ['nom']

    def __str__(self):
        return self.nom


# ═══════════════════════════════════════════════════════════════
#  MÉDECIN
# ═══════════════════════════════════════════════════════════════
class Medecin(models.Model):
    utilisateur   = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='medecin', null=True, blank=True
    )
    # blank=True pour que les formulaires n'exigent pas de saisie
    matricule     = models.CharField(
        max_length=20, unique=True, blank=True,
        verbose_name='Matricule'
    )
    specialite    = models.ForeignKey(
        Specialite, on_delete=models.SET_NULL, null=True,
        verbose_name='Spécialité'
    )
    clinique      = models.ForeignKey(
        Clinique, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name='Clinique'
    )
    telephone     = models.CharField(max_length=20, blank=True)
    disponible    = models.BooleanField(default=True, verbose_name='Disponible')
    date_embauche = models.DateField(null=True, blank=True, verbose_name="Date d'embauche")
    biographie    = models.TextField(blank=True, verbose_name='Biographie')
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Médecin'
        ordering = ['matricule']

    def save(self, *args, **kwargs):
        if not self.matricule:               # génération au premier enregistrement
            self.matricule = _gen_matricule_medecin()
        super().save(*args, **kwargs)

    def __str__(self):
        if self.utilisateur:
            return f"Dr. {self.utilisateur.get_full_name()} — {self.specialite}"
        return f"Médecin {self.matricule}"

    @property
    def nom_complet(self):
        if self.utilisateur:
            return f"Dr. {self.utilisateur.get_full_name()}"
        return f"Médecin {self.matricule}"


# ═══════════════════════════════════════════════════════════════
#  PATIENT
# ═══════════════════════════════════════════════════════════════
class Patient(models.Model):
    SEXE_CHOICES = [('M', 'Masculin'), ('F', 'Féminin'), ('A', 'Autre')]
    GROUPE_SANGUIN = [
        ('A+','A+'),('A-','A-'),('B+','B+'),('B-','B-'),
        ('AB+','AB+'),('AB-','AB-'),('O+','O+'),('O-','O-'),
    ]

    utilisateur    = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='patient', null=True, blank=True
    )
    numero_dossier = models.CharField(
        max_length=25, unique=True, blank=True,
        verbose_name='N° Dossier'
    )
    date_naissance = models.DateField(verbose_name='Date de naissance')
    sexe           = models.CharField(max_length=1, choices=SEXE_CHOICES, verbose_name='Sexe')
    groupe_sanguin = models.CharField(max_length=3, choices=GROUPE_SANGUIN, blank=True)
    adresse        = models.TextField(blank=True)
    telephone      = models.CharField(max_length=20, blank=True)
    contact_urgence_nom = models.CharField(max_length=100, blank=True, verbose_name='Contact urgence (nom)')
    contact_urgence_tel = models.CharField(max_length=20, blank=True, verbose_name='Contact urgence (tél)')
    allergies      = models.TextField(blank=True)
    antecedents    = models.TextField(blank=True, verbose_name='Antécédents médicaux')
    actif          = models.BooleanField(default=True)
    date_creation  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Patient'
        ordering = ['numero_dossier']

    def save(self, *args, **kwargs):
        if not self.numero_dossier:
            self.numero_dossier = _gen_numero_dossier()
        super().save(*args, **kwargs)

    def __str__(self):
        if self.utilisateur:
            return f"{self.utilisateur.get_full_name()} ({self.numero_dossier})"
        return self.numero_dossier

    @property
    def age(self):
        today = date.today()
        return today.year - self.date_naissance.year - (
            (today.month, today.day) < (self.date_naissance.month, self.date_naissance.day)
        )


# ═══════════════════════════════════════════════════════════════
#  PERSONNEL SOIGNANT
# ═══════════════════════════════════════════════════════════════
class Personnel(models.Model):
    POSTE_CHOICES = [
        ('infirmier',     'Infirmier(ère)'),
        ('aide_soignant', 'Aide-soignant(e)'),
        ('secretaire',    'Secrétaire médical(e)'),
        ('laborantin',    'Laborantin(e)'),
        ('radiologue',    'Radiologue'),
        ('autre',         'Autre'),
    ]

    utilisateur   = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='personnel', null=True, blank=True
    )
    matricule     = models.CharField(
        max_length=20, unique=True, blank=True,
        verbose_name='Matricule'
    )
    poste         = models.CharField(max_length=30, choices=POSTE_CHOICES, verbose_name='Poste')
    clinique      = models.ForeignKey(
        Clinique, on_delete=models.SET_NULL, null=True, blank=True
    )
    telephone     = models.CharField(max_length=20, blank=True)
    date_embauche = models.DateField(null=True, blank=True, verbose_name="Date d'embauche")
    actif         = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Personnel'
        verbose_name_plural = 'Personnel soignant'
        ordering = ['matricule']

    def save(self, *args, **kwargs):
        if not self.matricule:
            self.matricule = _gen_matricule_personnel()
        super().save(*args, **kwargs)

    def __str__(self):
        if self.utilisateur:
            return f"{self.utilisateur.get_full_name()} — {self.get_poste_display()}"
        return f"Personnel {self.matricule}"


# ═══════════════════════════════════════════════════════════════
#  RENDEZ-VOUS
# ═══════════════════════════════════════════════════════════════
class RendezVous(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirme',   'Confirmé'),
        ('annule',     'Annulé'),
        ('termine',    'Terminé'),
    ]
    URGENCE_CHOICES = [
        ('normal',      'Normal'),
        ('urgent',      'Urgent'),
        ('urgence',     'Urgence'),
        ('reanimation', 'Réanimation'),
    ]

    patient       = models.ForeignKey(Patient,  on_delete=models.CASCADE, related_name='rendez_vous')
    medecin       = models.ForeignKey(Medecin,  on_delete=models.CASCADE, related_name='rendez_vous')
    clinique      = models.ForeignKey(Clinique, on_delete=models.SET_NULL, null=True, blank=True)
    date_heure    = models.DateTimeField(verbose_name='Date et heure')
    motif         = models.TextField(verbose_name='Motif de consultation')
    statut        = models.CharField(max_length=15, choices=STATUT_CHOICES, default='en_attente')
    urgence       = models.CharField(max_length=15, choices=URGENCE_CHOICES, default='normal')
    notes         = models.TextField(blank=True, verbose_name='Notes médicales')
    date_creation = models.DateTimeField(auto_now_add=True)
    cree_par      = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='rdv_crees'
    )

    class Meta:
        verbose_name = 'Rendez-vous'
        verbose_name_plural = 'Rendez-vous'
        ordering = ['-date_heure']

    def __str__(self):
        return (
            f"RDV {self.patient} — Dr.{self.medecin} "
            f"le {self.date_heure.strftime('%d/%m/%Y %H:%M')}"
        )


# ═══════════════════════════════════════════════════════════════
#  CONSULTATION / DOSSIER MÉDICAL
# ═══════════════════════════════════════════════════════════════
class Consultation(models.Model):
    rendez_vous   = models.OneToOneField(RendezVous, on_delete=models.CASCADE, related_name='consultation')
    diagnostic    = models.TextField(verbose_name='Diagnostic')
    traitement    = models.TextField(verbose_name='Traitement prescrit')
    ordonnance    = models.TextField(blank=True, verbose_name='Ordonnance')
    tension       = models.CharField(max_length=20, blank=True, verbose_name='Tension artérielle')
    temperature   = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True, verbose_name='Température (°C)')
    poids         = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='Poids (kg)')
    taille        = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name='Taille (cm)')
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Consultation'
        ordering = ['-date_creation']

    def __str__(self):
        return f"Consultation — {self.rendez_vous.patient} le {self.date_creation.strftime('%d/%m/%Y')}"