"""
Modèles clients/patients - Pharmacie Pro
"""

from django.db import models
from django.utils import timezone


class Client(models.Model):
    """Clients et patients de la pharmacie."""

    TYPES_CLIENT = [
        ('particulier', 'Particulier'),
        ('assurance', 'Assuré'),
        ('institution', 'Institution'),
        ('professionnel_sante', 'Professionnel de santé'),
    ]

    SEXE_CHOIX = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
        ('A', 'Autre'),
    ]

    code = models.CharField(max_length=20, unique=True, verbose_name='Code client')
    prenom = models.CharField(max_length=100, verbose_name='Prénom')
    nom = models.CharField(max_length=100, verbose_name='Nom')
    type_client = models.CharField(
        max_length=20, choices=TYPES_CLIENT,
        default='particulier', verbose_name='Type'
    )
    sexe = models.CharField(max_length=1, choices=SEXE_CHOIX, blank=True, verbose_name='Sexe')
    date_naissance = models.DateField(null=True, blank=True, verbose_name='Date de naissance')

    # Contact
    telephone = models.CharField(max_length=20, blank=True, verbose_name='Téléphone')
    telephone_2 = models.CharField(max_length=20, blank=True, verbose_name='Téléphone 2')
    email = models.EmailField(blank=True, verbose_name='Email')
    adresse = models.TextField(blank=True, verbose_name='Adresse')
    ville = models.CharField(max_length=100, blank=True, verbose_name='Ville')

    # Informations médicales
    groupe_sanguin = models.CharField(max_length=10, blank=True, verbose_name='Groupe sanguin')
    allergies = models.TextField(blank=True, verbose_name='Allergies connues')
    antecedents = models.TextField(blank=True, verbose_name='Antécédents médicaux')
    medecin_traitant = models.CharField(max_length=100, blank=True, verbose_name='Médecin traitant')

    # Assurance
    numero_assurance = models.CharField(max_length=50, blank=True, verbose_name="N° d'assurance")
    compagnie_assurance = models.CharField(max_length=100, blank=True, verbose_name="Compagnie d'assurance")
    taux_couverture = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        verbose_name='Taux de couverture (%)'
    )

    # Fidélité
    points_fidelite = models.IntegerField(default=0, verbose_name='Points de fidélité')
    remise_client = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        verbose_name='Remise habituelle (%)'
    )
    credit_disponible = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Crédit disponible (HTG)'
    )

    actif = models.BooleanField(default=True, verbose_name='Actif')
    notes = models.TextField(blank=True, verbose_name='Notes')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Client'
        verbose_name_plural = 'Clients'
        ordering = ['nom', 'prenom']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['nom', 'prenom']),
            models.Index(fields=['telephone']),
        ]

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    @property
    def age(self):
        if self.date_naissance:
            today = timezone.now().date()
            age = today.year - self.date_naissance.year
            if today < self.date_naissance.replace(year=today.year):
                age -= 1
            return age
        return None

    def save(self, *args, **kwargs):
        if not self.code:
            dernier = Client.objects.filter(
                code__startswith='CLI'
            ).order_by('-code').first()
            if dernier and dernier.code:
                try:
                    num = int(dernier.code[3:]) + 1
                except (ValueError, IndexError):
                    num = 1
            else:
                num = 1
            self.code = f'CLI{num:05d}'
        super().save(*args, **kwargs)

    @property
    def total_achats(self):
        from django.db.models import Sum
        total = self.ventes.filter(statut='validee').aggregate(
            total=Sum('montant_total')
        )['total']
        return total or 0

    @property
    def nombre_ventes(self):
        return self.ventes.filter(statut='validee').count()


class Ordonnance(models.Model):
    """Ordonnances médicales des patients."""

    STATUTS = [
        ('en_cours', 'En cours de traitement'),
        ('traitee', 'Traitée'),
        ('partielle', 'Partiellement traitée'),
        ('expiree', 'Expirée'),
        ('annulee', 'Annulée'),
    ]

    client = models.ForeignKey(
        Client, on_delete=models.CASCADE,
        related_name='ordonnances', verbose_name='Patient'
    )
    numero = models.CharField(max_length=50, unique=True, verbose_name='Numéro')
    medecin = models.CharField(max_length=100, verbose_name='Médecin prescripteur')
    specialite_medecin = models.CharField(max_length=100, blank=True, verbose_name='Spécialité')
    date_prescription = models.DateField(verbose_name='Date de prescription')
    date_expiration = models.DateField(null=True, blank=True, verbose_name="Date d'expiration")
    diagnostic = models.TextField(blank=True, verbose_name='Diagnostic')
    statut = models.CharField(max_length=20, choices=STATUTS, default='en_cours', verbose_name='Statut')
    image = models.ImageField(upload_to='ordonnances/', blank=True, null=True, verbose_name='Image')
    notes = models.TextField(blank=True, verbose_name='Notes')
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Ordonnance'
        verbose_name_plural = 'Ordonnances'
        ordering = ['-date_prescription']

    def __str__(self):
        return f"Ordonnance {self.numero} - {self.client.nom_complet}"

    def save(self, *args, **kwargs):
        if not self.numero:
            self.numero = f"ORD-{timezone.now().strftime('%Y%m%d-%H%M%S')}"
        super().save(*args, **kwargs)

    @property
    def est_expiree(self):
        if self.date_expiration:
            return self.date_expiration < timezone.now().date()
        return False


class LigneOrdonnance(models.Model):
    """Médicaments prescrits dans une ordonnance."""

    ordonnance = models.ForeignKey(
        Ordonnance, on_delete=models.CASCADE,
        related_name='lignes', verbose_name='Ordonnance'
    )
    medicament = models.ForeignKey(
        'medicaments.Medicament', on_delete=models.PROTECT,
        related_name='prescriptions', verbose_name='Médicament'
    )
    posologie = models.CharField(max_length=200, verbose_name='Posologie')
    duree_traitement = models.CharField(max_length=100, blank=True, verbose_name='Durée du traitement')
    quantite_prescrite = models.IntegerField(default=1, verbose_name='Quantité prescrite')
    quantite_delivree = models.IntegerField(default=0, verbose_name='Quantité délivrée')
    renouvellement = models.BooleanField(default=False, verbose_name='Renouvellement autorisé')
    instructions = models.TextField(blank=True, verbose_name='Instructions spéciales')

    class Meta:
        verbose_name = "Ligne d'ordonnance"
        verbose_name_plural = "Lignes d'ordonnance"

    def __str__(self):
        return f"{self.medicament.denomination} - {self.posologie}"
