"""
Modèles des médicaments - Pharmacie Pro
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class CategoriesMedicament(models.Model):
    """Catégories des médicaments."""

    nom = models.CharField(max_length=100, unique=True, verbose_name='Nom')
    code = models.CharField(max_length=20, unique=True, verbose_name='Code')
    description = models.TextField(blank=True, verbose_name='Description')
    couleur = models.CharField(max_length=7, default='#007bff', verbose_name='Couleur')
    icone = models.CharField(max_length=50, default='bi-capsule', verbose_name='Icône')
    actif = models.BooleanField(default=True, verbose_name='Actif')
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Catégorie de médicament'
        verbose_name_plural = 'Catégories de médicaments'
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def nombre_medicaments(self):
        return self.medicaments.filter(actif=True).count()


class FormePharmaceutique(models.Model):
    """Formes pharmaceutiques des médicaments."""

    nom = models.CharField(max_length=100, unique=True, verbose_name='Nom')
    code = models.CharField(max_length=20, unique=True, verbose_name='Code')
    description = models.TextField(blank=True, verbose_name='Description')
    unite_mesure = models.CharField(max_length=20, default='unité', verbose_name='Unité de mesure')

    class Meta:
        verbose_name = 'Forme pharmaceutique'
        verbose_name_plural = 'Formes pharmaceutiques'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Medicament(models.Model):
    """Modèle principal des médicaments."""

    TYPES_PRESCRIPTION = [
        ('libre', 'Vente libre'),
        ('ordonnance', 'Sur ordonnance'),
        ('liste1', 'Liste I (ordonnance obligatoire)'),
        ('liste2', 'Liste II'),
        ('stupefiant', 'Stupéfiant'),
    ]

    # Identification
    code = models.CharField(max_length=50, unique=True, verbose_name='Code interne')
    code_barre = models.CharField(max_length=50, unique=True, blank=True, null=True, verbose_name='Code-barres')
    denomination = models.CharField(max_length=200, verbose_name='Dénomination commerciale')
    dci = models.CharField(max_length=200, blank=True, verbose_name='DCI (Dénomination Commune Internationale)')
    numero_amm = models.CharField(max_length=50, blank=True, verbose_name="Numéro AMM")

    # Classification
    categorie = models.ForeignKey(
        CategoriesMedicament, on_delete=models.PROTECT,
        related_name='medicaments',
        verbose_name='Catégorie'
    )
    forme = models.ForeignKey(
        FormePharmaceutique, on_delete=models.PROTECT,
        related_name='medicaments',
        verbose_name='Forme pharmaceutique'
    )
    type_prescription = models.CharField(
        max_length=20, choices=TYPES_PRESCRIPTION,
        default='libre', verbose_name='Type de prescription'
    )

    # Description
    dosage = models.CharField(max_length=100, blank=True, verbose_name='Dosage')
    conditionnement = models.CharField(max_length=100, blank=True, verbose_name='Conditionnement')
    composition = models.TextField(blank=True, verbose_name='Composition')
    indication = models.TextField(blank=True, verbose_name='Indications')
    contre_indication = models.TextField(blank=True, verbose_name='Contre-indications')
    effets_secondaires = models.TextField(blank=True, verbose_name='Effets secondaires')
    posologie = models.TextField(blank=True, verbose_name='Posologie')
    conservation = models.CharField(max_length=200, blank=True, verbose_name='Conservation')

    # Prix
    prix_achat = models.DecimalField(
        max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)],
        default=0, verbose_name="Prix d'achat (HTG)"
    )
    prix_vente = models.DecimalField(
        max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)],
        default=0, verbose_name='Prix de vente (HTG)'
    )
    taux_tva = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=0, verbose_name='Taux TVA (%)'
    )

    # Stock
    seuil_alerte = models.IntegerField(
        default=10, validators=[MinValueValidator(0)],
        verbose_name="Seuil d'alerte stock"
    )
    stock_minimum = models.IntegerField(
        default=5, validators=[MinValueValidator(0)],
        verbose_name='Stock minimum'
    )
    unite_stock = models.CharField(max_length=20, default='boîte', verbose_name='Unité de stock')

    # Image et documents
    image = models.ImageField(upload_to='medicaments/', blank=True, null=True, verbose_name='Image')

    # Statut
    actif = models.BooleanField(default=True, verbose_name='Actif')
    est_generique = models.BooleanField(default=False, verbose_name='Est générique')
    medicament_original = models.ForeignKey(
        'self', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='generiques',
        verbose_name='Médicament original'
    )

    # Métadonnées
    notes = models.TextField(blank=True, verbose_name='Notes internes')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    cree_par = models.CharField(max_length=100, blank=True)

    class Meta:
        verbose_name = 'Médicament'
        verbose_name_plural = 'Médicaments'
        ordering = ['denomination']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['code_barre']),
            models.Index(fields=['denomination']),
            models.Index(fields=['categorie', 'actif']),
        ]

    def __str__(self):
        return f"{self.denomination} - {self.dosage}"

    @property
    def stock_actuel(self):
        """Retourne la quantité totale en stock."""
        from applications.stock.models import Lot
        total = Lot.objects.filter(
            medicament=self,
            actif=True,
            quantite_disponible__gt=0
        ).aggregate(
            total=models.Sum('quantite_disponible')
        )['total']
        return total or 0

    @property
    def est_en_rupture(self):
        return self.stock_actuel == 0

    @property
    def est_sous_seuil(self):
        return self.stock_actuel <= self.seuil_alerte and self.stock_actuel > 0

    @property
    def marge_beneficiaire(self):
        if self.prix_achat > 0:
            return ((self.prix_vente - self.prix_achat) / self.prix_achat) * 100
        return 0

    def get_lots_disponibles(self):
        """Retourne les lots disponibles triés par date d'expiration."""
        from applications.stock.models import Lot
        return Lot.objects.filter(
            medicament=self,
            actif=True,
            quantite_disponible__gt=0
        ).order_by('date_expiration')

    def get_lots_expires_bientot(self, jours=90):
        """Retourne les lots expirant dans les prochains jours."""
        from applications.stock.models import Lot
        date_limite = timezone.now().date() + timezone.timedelta(days=jours)
        return Lot.objects.filter(
            medicament=self,
            actif=True,
            quantite_disponible__gt=0,
            date_expiration__lte=date_limite
        )
