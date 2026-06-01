"""
Modèles de caisse - Pharmacie Pro
"""

from django.db import models
from django.utils import timezone
from django.conf import settings


class SessionCaisse(models.Model):
    """Sessions d'ouverture/fermeture de caisse."""

    STATUTS = [
        ('ouverte', 'Ouverte'),
        ('fermee', 'Fermée'),
        ('suspendue', 'Suspendue'),
    ]

    numero = models.CharField(max_length=50, unique=True, verbose_name='Numéro de session')
    caissier = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='sessions_caisse', verbose_name='Caissier'
    )
    statut = models.CharField(max_length=15, choices=STATUTS, default='ouverte')

    # Fonds de caisse
    fond_ouverture = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name="Fond d'ouverture (HTG)"
    )
    fond_fermeture = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Fond de fermeture (HTG)'
    )
    fond_theorique = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Fond théorique (HTG)'
    )
    ecart = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Écart (HTG)'
    )

    # Totaux de la session
    total_ventes_especes = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_ventes_carte = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_ventes_mobile = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_ventes = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    nombre_transactions = models.IntegerField(default=0)

    date_ouverture = models.DateTimeField(default=timezone.now, verbose_name="Date d'ouverture")
    date_fermeture = models.DateTimeField(null=True, blank=True, verbose_name='Date de fermeture')
    notes_fermeture = models.TextField(blank=True, verbose_name='Notes de fermeture')
    observations = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Session de caisse'
        verbose_name_plural = 'Sessions de caisse'
        ordering = ['-date_ouverture']

    def __str__(self):
        return f"Session {self.numero} - {self.caissier}"

    def save(self, *args, **kwargs):
        if not self.numero:
            self.numero = f"SESS-{timezone.now().strftime('%Y%m%d-%H%M%S')}"
        super().save(*args, **kwargs)

    def calculer_ecart(self):
        self.fond_theorique = self.fond_ouverture + self.total_ventes_especes
        self.ecart = self.fond_fermeture - self.fond_theorique
        return self.ecart


class TransactionCaisse(models.Model):
    """Transactions financières enregistrées en caisse."""

    TYPES_TRANSACTION = [
        ('entree_vente', 'Entrée - Vente'),
        ('entree_avoir', 'Entrée - Avoir'),
        ('sortie_remboursement', 'Sortie - Remboursement'),
        ('entree_fond', 'Entrée de fond'),
        ('sortie_fond', "Sortie de fond"),
        ('ajustement', 'Ajustement de caisse'),
    ]

    session = models.ForeignKey(
        SessionCaisse, on_delete=models.PROTECT,
        related_name='transactions', verbose_name='Session'
    )
    vente = models.ForeignKey(
        'ventes.Vente', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='transactions_caisse'
    )
    type_transaction = models.CharField(max_length=25, choices=TYPES_TRANSACTION)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    mode_paiement = models.CharField(max_length=20, default='especes')
    reference = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    operateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='transactions_caisse'
    )
    date_transaction = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Transaction de caisse'
        verbose_name_plural = 'Transactions de caisse'
        ordering = ['-date_transaction']

    def __str__(self):
        return f"{self.get_type_transaction_display()} - {self.montant} HTG"
