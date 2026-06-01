"""
Modèles des achats/commandes - Pharmacie Pro
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.conf import settings


class CommandeAchat(models.Model):
    """Commandes d'achat auprès des fournisseurs."""

    STATUTS = [
        ('brouillon', 'Brouillon'),
        ('envoyee', 'Envoyée'),
        ('partiellement_recue', 'Partiellement reçue'),
        ('receptionne', 'Réceptionnée'),
        ('annulee', 'Annulée'),
        ('en_litige', 'En litige'),
    ]

    numero = models.CharField(max_length=50, unique=True, verbose_name='Numéro de commande')
    fournisseur = models.ForeignKey(
        'fournisseurs.Fournisseur', on_delete=models.PROTECT,
        related_name='commandes', verbose_name='Fournisseur'
    )
    statut = models.CharField(
        max_length=25, choices=STATUTS,
        default='brouillon', verbose_name='Statut'
    )

    # Dates
    date_commande = models.DateField(default=timezone.now, verbose_name='Date de commande')
    date_livraison_prevue = models.DateField(null=True, blank=True, verbose_name='Date de livraison prévue')
    date_reception = models.DateField(null=True, blank=True, verbose_name='Date de réception')

    # Montants
    montant_ht = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Montant HT')
    montant_tva = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Montant TVA')
    remise_globale = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='Remise globale (%)')
    frais_livraison = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Frais de livraison')
    montant_total = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Montant total (HTG)')
    montant_paye = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Montant payé')

    # Références
    reference_fournisseur = models.CharField(max_length=100, blank=True, verbose_name='Référence fournisseur')
    bon_commande_externe = models.CharField(max_length=100, blank=True, verbose_name='N° BC externe')

    # Personnes
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='commandes_creees', verbose_name='Créé par'
    )
    receptionnee_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='commandes_receptionnees'
    )

    notes = models.TextField(blank=True, verbose_name='Notes')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Commande d'achat"
        verbose_name_plural = "Commandes d'achat"
        ordering = ['-date_commande']
        indexes = [
            models.Index(fields=['numero']),
            models.Index(fields=['statut', 'date_commande']),
            models.Index(fields=['fournisseur', 'statut']),
        ]

    def __str__(self):
        return f"Commande {self.numero} - {self.fournisseur.nom}"

    def save(self, *args, **kwargs):
        if not self.numero:
            self.numero = self._generer_numero()
        super().save(*args, **kwargs)

    def _generer_numero(self):
        prefix = f"CMD-{timezone.now().strftime('%Y%m%d')}-"
        dernier = CommandeAchat.objects.filter(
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
        ht = sum(l.montant_ht for l in self.lignes.all())
        tva = sum(l.montant_tva for l in self.lignes.all())
        self.montant_ht = ht
        self.montant_tva = tva
        sous_total = ht + tva
        if self.remise_globale > 0:
            sous_total *= (1 - self.remise_globale / 100)
        self.montant_total = sous_total + self.frais_livraison
        return self.montant_total


class LigneCommande(models.Model):
    """Lignes d'une commande d'achat."""

    commande = models.ForeignKey(
        CommandeAchat, on_delete=models.CASCADE,
        related_name='lignes', verbose_name='Commande'
    )
    medicament = models.ForeignKey(
        'medicaments.Medicament', on_delete=models.PROTECT,
        related_name='lignes_commande', verbose_name='Médicament'
    )
    quantite_commandee = models.IntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Quantité commandée'
    )
    quantite_recue = models.IntegerField(default=0, verbose_name='Quantité reçue')
    prix_unitaire_ht = models.DecimalField(
        max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Prix unitaire HT'
    )
    taux_tva = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='TVA (%)')
    remise_ligne = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='Remise (%)')
    montant_ht = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    montant_tva = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    montant_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Informations du lot reçu
    numero_lot_recu = models.CharField(max_length=100, blank=True, verbose_name='N° Lot reçu')
    date_expiration_lot = models.DateField(null=True, blank=True, verbose_name="Date d'expiration du lot")
    observations = models.TextField(blank=True, verbose_name='Observations')

    class Meta:
        verbose_name = "Ligne de commande"
        verbose_name_plural = "Lignes de commande"

    def __str__(self):
        return f"{self.medicament.denomination} x{self.quantite_commandee}"

    def calculer_montants(self):
        base = self.prix_unitaire_ht * self.quantite_commandee
        if self.remise_ligne > 0:
            base *= (1 - self.remise_ligne / 100)
        self.montant_ht = base
        self.montant_tva = base * self.taux_tva / 100
        self.montant_total = self.montant_ht + self.montant_tva
        return self.montant_total

    def save(self, *args, **kwargs):
        self.calculer_montants()
        super().save(*args, **kwargs)

    @property
    def quantite_restante(self):
        return self.quantite_commandee - self.quantite_recue

    @property
    def est_completement_recu(self):
        return self.quantite_recue >= self.quantite_commandee
