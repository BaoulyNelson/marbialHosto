"""
Modèles de gestion du stock - Pharmacie Pro
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.conf import settings


class Lot(models.Model):
    """Lots de médicaments avec traçabilité complète."""

    medicament = models.ForeignKey(
        'medicaments.Medicament', on_delete=models.PROTECT,
        related_name='lots', verbose_name='Médicament'
    )
    numero_lot = models.CharField(max_length=100, verbose_name='Numéro de lot')
    date_fabrication = models.DateField(null=True, blank=True, verbose_name='Date de fabrication')
    date_expiration = models.DateField(verbose_name="Date d'expiration")
    quantite_initiale = models.IntegerField(
        validators=[MinValueValidator(0)],
        verbose_name='Quantité initiale'
    )
    quantite_disponible = models.IntegerField(
        validators=[MinValueValidator(0)],
        verbose_name='Quantité disponible'
    )
    prix_achat_unitaire = models.DecimalField(
        max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name="Prix d'achat unitaire"
    )
    emplacement = models.CharField(max_length=100, blank=True, verbose_name='Emplacement')
    fournisseur = models.ForeignKey(
        'fournisseurs.Fournisseur', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='lots_fournis',
        verbose_name='Fournisseur'
    )
    bon_livraison = models.CharField(max_length=100, blank=True, verbose_name='N° Bon de livraison')
    actif = models.BooleanField(default=True, verbose_name='Actif')
    notes = models.TextField(blank=True, verbose_name='Notes')
    date_reception = models.DateField(default=timezone.now, verbose_name='Date de réception')
    date_creation = models.DateTimeField(auto_now_add=True)
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='lots_crees'
    )

    class Meta:
        verbose_name = 'Lot'
        verbose_name_plural = 'Lots'
        ordering = ['date_expiration']
        unique_together = ['medicament', 'numero_lot']
        indexes = [
            models.Index(fields=['medicament', 'actif']),
            models.Index(fields=['date_expiration']),
            models.Index(fields=['numero_lot']),
        ]

    def __str__(self):
        return f"Lot {self.numero_lot} - {self.medicament.denomination} (exp: {self.date_expiration})"

    @property
    def est_expire(self):
        return self.date_expiration < timezone.now().date()

    @property
    def jours_avant_expiration(self):
        delta = self.date_expiration - timezone.now().date()
        return delta.days

    @property
    def statut_expiration(self):
        jours = self.jours_avant_expiration
        if jours < 0:
            return 'expiré'
        elif jours <= 30:
            return 'critique'
        elif jours <= 90:
            return 'attention'
        return 'valide'

    @property
    def valeur_stock(self):
        return self.quantite_disponible * self.prix_achat_unitaire


class MouvementStock(models.Model):
    """Mouvements de stock : entrées, sorties, ajustements."""

    TYPES_MOUVEMENT = [
        ('entree_achat', 'Entrée par achat'),
        ('entree_retour', 'Entrée par retour client'),
        ('entree_ajustement', 'Entrée par ajustement'),
        ('entree_don', 'Entrée par don/donation'),
        ('sortie_vente', 'Sortie par vente'),
        ('sortie_perte', 'Sortie par perte'),
        ('sortie_expiration', 'Sortie par expiration'),
        ('sortie_ajustement', 'Sortie par ajustement'),
        ('sortie_retour_fournisseur', 'Retour fournisseur'),
        ('inventaire', 'Ajustement inventaire'),
    ]

    lot = models.ForeignKey(
        Lot, on_delete=models.PROTECT,
        related_name='mouvements', verbose_name='Lot'
    )
    type_mouvement = models.CharField(
        max_length=30, choices=TYPES_MOUVEMENT,
        verbose_name='Type de mouvement'
    )
    quantite = models.IntegerField(verbose_name='Quantité')
    quantite_avant = models.IntegerField(verbose_name='Quantité avant')
    quantite_apres = models.IntegerField(verbose_name='Quantité après')
    prix_unitaire = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Prix unitaire'
    )
    reference = models.CharField(max_length=100, blank=True, verbose_name='Référence')
    motif = models.TextField(blank=True, verbose_name='Motif')
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='mouvements_stock'
    )
    vente = models.ForeignKey(
        'ventes.Vente', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='mouvements_stock'
    )
    commande = models.ForeignKey(
        'achats.CommandeAchat', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='mouvements_stock'
    )
    date_mouvement = models.DateTimeField(default=timezone.now, verbose_name='Date du mouvement')

    class Meta:
        verbose_name = 'Mouvement de stock'
        verbose_name_plural = 'Mouvements de stock'
        ordering = ['-date_mouvement']
        indexes = [
            models.Index(fields=['lot', 'date_mouvement']),
            models.Index(fields=['type_mouvement', 'date_mouvement']),
        ]

    def __str__(self):
        signe = '+' if 'entree' in self.type_mouvement else '-'
        return f"{self.lot.medicament.denomination} {signe}{self.quantite} ({self.get_type_mouvement_display()})"

    @property
    def est_entree(self):
        return 'entree' in self.type_mouvement

    @property
    def valeur_mouvement(self):
        return abs(self.quantite) * self.prix_unitaire


class AlerteStock(models.Model):
    """Alertes de stock (rupture, expiration, seuil)."""

    TYPES_ALERTE = [
        ('rupture', 'Rupture de stock'),
        ('seuil_bas', 'Stock sous le seuil'),
        ('expiration_proche', 'Expiration proche'),
        ('expire', 'Lot expiré'),
    ]

    NIVEAUX_URGENCE = [
        ('info', 'Information'),
        ('avertissement', 'Avertissement'),
        ('critique', 'Critique'),
    ]

    medicament = models.ForeignKey(
        'medicaments.Medicament', on_delete=models.CASCADE,
        related_name='alertes', verbose_name='Médicament'
    )
    lot = models.ForeignKey(
        Lot, on_delete=models.CASCADE,
        null=True, blank=True,
        related_name='alertes', verbose_name='Lot'
    )
    type_alerte = models.CharField(max_length=20, choices=TYPES_ALERTE, verbose_name="Type d'alerte")
    niveau_urgence = models.CharField(max_length=20, choices=NIVEAUX_URGENCE, default='avertissement')
    message = models.TextField(verbose_name='Message')
    est_lue = models.BooleanField(default=False, verbose_name='Est lue')
    est_resolue = models.BooleanField(default=False, verbose_name='Est résolue')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_lecture = models.DateTimeField(null=True, blank=True)
    lue_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True
    )

    class Meta:
        verbose_name = "Alerte stock"
        verbose_name_plural = "Alertes stock"
        ordering = ['-date_creation']
        indexes = [
            models.Index(fields=['est_resolue', 'date_creation']),
            models.Index(fields=['type_alerte', 'est_resolue']),
        ]

    def __str__(self):
        return f"{self.get_type_alerte_display()} - {self.medicament.denomination}"


class Inventaire(models.Model):
    """Sessions d'inventaire physique."""

    STATUTS = [
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('valide', 'Validé'),
        ('annule', 'Annulé'),
    ]

    reference = models.CharField(max_length=50, unique=True, verbose_name='Référence')
    description = models.TextField(blank=True, verbose_name='Description')
    statut = models.CharField(max_length=20, choices=STATUTS, default='en_cours', verbose_name='Statut')
    date_debut = models.DateTimeField(default=timezone.now, verbose_name='Date de début')
    date_fin = models.DateTimeField(null=True, blank=True, verbose_name='Date de fin')
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='inventaires_responsable'
    )
    notes = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Inventaire'
        verbose_name_plural = 'Inventaires'
        ordering = ['-date_debut']

    def __str__(self):
        return f"Inventaire {self.reference} - {self.get_statut_display()}"

    def generer_reference(self):
        from django.utils import timezone
        return f"INV-{timezone.now().strftime('%Y%m%d-%H%M')}"

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = self.generer_reference()
        super().save(*args, **kwargs)


class LigneInventaire(models.Model):
    """Lignes d'un inventaire avec les comptages."""

    inventaire = models.ForeignKey(
        Inventaire, on_delete=models.CASCADE,
        related_name='lignes', verbose_name='Inventaire'
    )
    lot = models.ForeignKey(
        Lot, on_delete=models.PROTECT,
        related_name='lignes_inventaire', verbose_name='Lot'
    )
    quantite_theorique = models.IntegerField(verbose_name='Quantité théorique')
    quantite_comptee = models.IntegerField(null=True, blank=True, verbose_name='Quantité comptée')
    ecart = models.IntegerField(default=0, verbose_name='Écart')
    ajustement_effectue = models.BooleanField(default=False, verbose_name='Ajustement effectué')
    observations = models.TextField(blank=True, verbose_name='Observations')

    class Meta:
        verbose_name = "Ligne d'inventaire"
        verbose_name_plural = "Lignes d'inventaire"
        unique_together = ['inventaire', 'lot']

    def calculer_ecart(self):
        if self.quantite_comptee is not None:
            self.ecart = self.quantite_comptee - self.quantite_theorique
        return self.ecart

    def save(self, *args, **kwargs):
        self.calculer_ecart()
        super().save(*args, **kwargs)
