"""
Modèles des ventes - Pharmacie Pro
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.conf import settings


class Vente(models.Model):
    """Transactions de vente."""

    STATUTS = [
        ('en_cours', 'En cours'),
        ('validee', 'Validée'),
        ('annulee', 'Annulée'),
        ('remboursee', 'Remboursée'),
    ]

    MODES_PAIEMENT = [
        ('especes', 'Espèces'),
        ('carte', 'Carte bancaire'),
        ('virement', 'Virement'),
        ('mobile_money', 'Mobile Money'),
        ('cheque', 'Chèque'),
        ('assurance', 'Assurance'),
        ('credit', 'Crédit'),
        ('mixte', 'Paiement mixte'),
    ]

    numero = models.CharField(max_length=50, unique=True, verbose_name='Numéro de vente')
    client = models.ForeignKey(
        'clients.Client', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='ventes', verbose_name='Client'
    )
    ordonnance = models.ForeignKey(
        'clients.Ordonnance', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='ventes', verbose_name='Ordonnance'
    )
    vendeur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='ventes_effectuees', verbose_name='Vendeur'
    )
    caissier = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='ventes_encaissees'
    )
    session_caisse = models.ForeignKey(
        'caisse.SessionCaisse', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='ventes'
    )

    # Montants
    montant_ht = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Montant HT'
    )
    montant_tva = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Montant TVA'
    )
    remise_montant = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Remise (HTG)'
    )
    remise_pourcentage = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        verbose_name='Remise (%)'
    )
    montant_total = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Montant total (HTG)'
    )
    montant_paye = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Montant payé'
    )
    monnaie_rendue = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Monnaie rendue'
    )
    part_assurance = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Part assurance'
    )

    mode_paiement = models.CharField(
        max_length=20, choices=MODES_PAIEMENT,
        default='especes', verbose_name='Mode de paiement'
    )
    statut = models.CharField(
        max_length=20, choices=STATUTS,
        default='en_cours', verbose_name='Statut'
    )

    notes = models.TextField(blank=True, verbose_name='Notes')
    motif_annulation = models.TextField(blank=True, verbose_name="Motif d'annulation")
    date_vente = models.DateTimeField(default=timezone.now, verbose_name='Date de vente')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    imprimee = models.BooleanField(default=False, verbose_name='Reçu imprimé')

    class Meta:
        verbose_name = 'Vente'
        verbose_name_plural = 'Ventes'
        ordering = ['-date_vente']
        indexes = [
            models.Index(fields=['numero']),
            models.Index(fields=['statut', 'date_vente']),
            models.Index(fields=['client', 'date_vente']),
            models.Index(fields=['vendeur', 'date_vente']),
        ]

    def __str__(self):
        return f"Vente {self.numero} - {self.montant_total} HTG"

    def save(self, *args, **kwargs):
        if not self.numero:
            self.numero = self._generer_numero()
        super().save(*args, **kwargs)

    def _generer_numero(self):
        prefix = f"VNT-{timezone.now().strftime('%Y%m%d')}-"
        dernier = Vente.objects.filter(
            numero__startswith=prefix
        ).order_by('-numero').first()
        if dernier:
            try:
                num = int(dernier.numero.split('-')[-1]) + 1
            except (ValueError, IndexError):
                num = 1
        else:
            num = 1
        return f"{prefix}{num:04d}"

    def calculer_totaux(self):
        """Recalcule les totaux à partir des lignes."""
        ht = sum(l.montant_ht for l in self.lignes.all())
        tva = sum(l.montant_tva for l in self.lignes.all())
        self.montant_ht = ht
        self.montant_tva = tva
        sous_total = ht + tva
        if self.remise_pourcentage > 0:
            self.remise_montant = sous_total * self.remise_pourcentage / 100
        self.montant_total = sous_total - self.remise_montant
        return self.montant_total

    @property
    def nombre_articles(self):
        return self.lignes.aggregate(
            total=models.Sum('quantite')
        )['total'] or 0

    @property
    def est_payee(self):
        return self.montant_paye >= self.montant_total


class LigneVente(models.Model):
    """Lignes d'une vente."""

    vente = models.ForeignKey(
        Vente, on_delete=models.CASCADE,
        related_name='lignes', verbose_name='Vente'
    )
    medicament = models.ForeignKey(
        'medicaments.Medicament', on_delete=models.PROTECT,
        related_name='lignes_vente', verbose_name='Médicament'
    )
    lot = models.ForeignKey(
        'stock.Lot', on_delete=models.PROTECT,
        related_name='lignes_vente', null=True, blank=True,
        verbose_name='Lot'
    )
    quantite = models.IntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Quantité'
    )
    prix_unitaire_ht = models.DecimalField(
        max_digits=12, decimal_places=2,
        verbose_name='Prix unitaire HT'
    )
    taux_tva = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        verbose_name='Taux TVA (%)'
    )
    remise_ligne = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        verbose_name='Remise ligne (%)'
    )
    montant_ht = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Montant HT'
    )
    montant_tva = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Montant TVA'
    )
    montant_total = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Montant total'
    )
    est_prescrit = models.BooleanField(default=False, verbose_name='Sur ordonnance')

    class Meta:
        verbose_name = 'Ligne de vente'
        verbose_name_plural = 'Lignes de vente'

    def __str__(self):
        return f"{self.medicament.denomination} x{self.quantite}"

    def calculer_montants(self):
        """Calcule les montants de la ligne."""
        base = self.prix_unitaire_ht * self.quantite
        if self.remise_ligne > 0:
            base = base * (1 - self.remise_ligne / 100)
        self.montant_ht = base
        self.montant_tva = base * self.taux_tva / 100
        self.montant_total = self.montant_ht + self.montant_tva
        return self.montant_total

    def save(self, *args, **kwargs):
        self.calculer_montants()
        super().save(*args, **kwargs)


class RetourVente(models.Model):
    """Retours de ventes."""

    MOTIFS = [
        ('erreur_produit', 'Erreur de produit'),
        ('produit_defectueux', 'Produit défectueux'),
        ('produit_expire', 'Produit expiré'),
        ('erreur_dosage', 'Erreur de dosage'),
        ('effet_indesirable', 'Effet indésirable'),
        ('autre', 'Autre motif'),
    ]

    vente = models.ForeignKey(
        Vente, on_delete=models.PROTECT,
        related_name='retours', verbose_name='Vente originale'
    )
    numero = models.CharField(max_length=50, unique=True, verbose_name='Numéro de retour')
    motif = models.CharField(max_length=30, choices=MOTIFS, verbose_name='Motif')
    description = models.TextField(verbose_name='Description')
    montant_rembourse = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Montant remboursé'
    )
    mode_remboursement = models.CharField(max_length=20, default='especes', verbose_name='Mode de remboursement')
    traite_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='retours_traites'
    )
    date_retour = models.DateTimeField(default=timezone.now)
    stock_reintegre = models.BooleanField(default=False, verbose_name='Stock réintégré')

    class Meta:
        verbose_name = 'Retour de vente'
        verbose_name_plural = 'Retours de ventes'
        ordering = ['-date_retour']

    def __str__(self):
        return f"Retour {self.numero} - Vente {self.vente.numero}"

    def save(self, *args, **kwargs):
        if not self.numero:
            self.numero = f"RET-{timezone.now().strftime('%Y%m%d-%H%M%S')}"
        super().save(*args, **kwargs)
