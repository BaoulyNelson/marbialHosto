from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class Role(models.Model):
    ROLES_SYSTEME = [
        ('administrateur', 'Administrateur'),
        ('pharmacien', 'Pharmacien'),
        ('caissier', 'Caissier'),
        ('gestionnaire_stock', 'Gestionnaire de stock'),
        ('responsable_achat', 'Responsable des achats'),
    ]
    nom = models.CharField(max_length=100, unique=True, verbose_name='Nom du rôle')
    code = models.CharField(max_length=50, unique=True, verbose_name='Code')
    description = models.TextField(blank=True, verbose_name='Description')
    peut_vendre = models.BooleanField(default=False)
    peut_gerer_stock = models.BooleanField(default=False)
    peut_gerer_achats = models.BooleanField(default=False)
    peut_voir_rapports = models.BooleanField(default=False)
    peut_gerer_employes = models.BooleanField(default=False)
    peut_gerer_parametres = models.BooleanField(default=False)
    peut_gerer_clients = models.BooleanField(default=False)
    peut_gerer_fournisseurs = models.BooleanField(default=False)
    peut_voir_caisse = models.BooleanField(default=False)
    peut_annuler_ventes = models.BooleanField(default=False)
    peut_appliquer_remises = models.BooleanField(default=False)
    actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Rôle'
        verbose_name_plural = 'Rôles'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Administrateur'),
        ('medecin', 'Médecin'),
        ('personnel', 'Personnel soignant'),
        ('patient', 'Patient'),
    ]

    email = models.EmailField(unique=True, verbose_name='Adresse email')
    role_simple = models.CharField(
        max_length=20, choices=ROLE_CHOICES,
        default='patient', verbose_name='Rôle hôpital'
    )
    role = models.ForeignKey(
        Role, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='utilisateurs',
        verbose_name='Rôle pharmacie'
    )
    telephone = models.CharField(max_length=20, blank=True)
    adresse = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    date_naissance = models.DateField(null=True, blank=True)
    numero_employe = models.CharField(max_length=20, unique=True, blank=True)
    poste = models.CharField(max_length=100, blank=True)
    date_embauche = models.DateField(null=True, blank=True)
    salaire = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    langue = models.CharField(max_length=10, default='fr')
    theme = models.CharField(max_length=20, default='clair')
    notifications_email = models.BooleanField(default=True)
    derniere_connexion_ip = models.GenericIPAddressField(null=True, blank=True)
    tentatives_connexion = models.IntegerField(default=0)
    compte_bloque = models.BooleanField(default=False)
    token_reinitialisation = models.CharField(max_length=100, blank=True)
    token_expiration = models.DateTimeField(null=True, blank=True)
    date_modification = models.DateTimeField(auto_now=True)

    REQUIRED_FIELDS = ['email', 'first_name', 'last_name']

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def is_admin_role(self):
        return self.role_simple == 'admin' or self.is_superuser

    @property
    def is_medecin_role(self):
        return self.role_simple == 'medecin'

    @property
    def is_personnel_role(self):
        return self.role_simple == 'personnel'

    @property
    def is_patient_role(self):
        return self.role_simple == 'patient'

    @property
    def initiales(self):
        if self.first_name and self.last_name:
            return f"{self.first_name[0]}{self.last_name[0]}".upper()
        return self.username[:2].upper()

    @property
    def nom_complet(self):
        return self.get_full_name() or self.username

    def a_permission(self, permission):
        if self.is_superuser:
            return True
        if self.role:
            return getattr(self.role, permission, False)
        return False

    def save(self, *args, **kwargs):
        if not self.numero_employe:
            dernier = CustomUser.objects.filter(
                numero_employe__startswith='EMP'
            ).order_by('-numero_employe').first()
            num = 1
            if dernier and dernier.numero_employe:
                try:
                    num = int(dernier.numero_employe[3:]) + 1
                except (ValueError, IndexError):
                    pass
            self.numero_employe = f'EMP{num:04d}'
        super().save(*args, **kwargs)


class JournalActivite(models.Model):
    TYPES_ACTION = [
        ('connexion', 'Connexion'),
        ('deconnexion', 'Déconnexion'),
        ('creation', 'Création'),
        ('modification', 'Modification'),
        ('suppression', 'Suppression'),
        ('vente', 'Vente'),
        ('achat', 'Achat'),
        ('stock', 'Mouvement de stock'),
        ('rapport', 'Consultation rapport'),
        ('export', 'Exportation'),
        ('impression', 'Impression'),
        ('parametres', 'Modification paramètres'),
        ('erreur', 'Erreur'),
    ]
    utilisateur = models.ForeignKey(
        CustomUser, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='activites'
    )
    type_action = models.CharField(max_length=30, choices=TYPES_ACTION)
    module = models.CharField(max_length=100)
    description = models.TextField()
    objet_type = models.CharField(max_length=100, blank=True)
    objet_id = models.PositiveIntegerField(null=True, blank=True)
    adresse_ip = models.GenericIPAddressField(null=True, blank=True)
    donnees_avant = models.JSONField(null=True, blank=True)
    donnees_apres = models.JSONField(null=True, blank=True)
    date_heure = models.DateTimeField(default=timezone.now)
    statut = models.CharField(max_length=20, default='succes')

    class Meta:
        verbose_name = "Journal d'activité"
        verbose_name_plural = "Journal des activités"
        ordering = ['-date_heure']

    def __str__(self):
        return f"[{self.date_heure.strftime('%d/%m/%Y %H:%M')}] {self.utilisateur} - {self.description[:50]}"