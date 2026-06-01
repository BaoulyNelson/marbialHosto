"""
Modèles des fournisseurs - Pharmacie Pro
"""

from django.db import models
from django.core.validators import MinValueValidator


class Fournisseur(models.Model):
    """Fournisseurs de médicaments et produits pharmaceutiques."""

    TYPES_FOURNISSEUR = [
        ('grossiste', 'Grossiste pharmaceutique'),
        ('fabricant', 'Fabricant'),
        ('distributeur', 'Distributeur'),
        ('importateur', 'Importateur'),
        ('autre', 'Autre'),
    ]

    code = models.CharField(max_length=20, unique=True, verbose_name='Code fournisseur')
    nom = models.CharField(max_length=200, verbose_name='Nom/Raison sociale')
    type_fournisseur = models.CharField(
        max_length=20, choices=TYPES_FOURNISSEUR,
        default='grossiste', verbose_name='Type'
    )

    # Contact principal
    contact_principal = models.CharField(max_length=100, blank=True, verbose_name='Contact principal')
    email = models.EmailField(blank=True, verbose_name='Email')
    telephone = models.CharField(max_length=20, blank=True, verbose_name='Téléphone')
    telephone_2 = models.CharField(max_length=20, blank=True, verbose_name='Téléphone 2')
    fax = models.CharField(max_length=20, blank=True, verbose_name='Fax')

    # Adresse
    adresse = models.TextField(blank=True, verbose_name='Adresse')
    ville = models.CharField(max_length=100, blank=True, verbose_name='Ville')
    pays = models.CharField(max_length=100, default='Haïti', verbose_name='Pays')
    code_postal = models.CharField(max_length=20, blank=True, verbose_name='Code postal')

    # Informations commerciales
    numero_registre = models.CharField(max_length=50, blank=True, verbose_name='N° Registre commercial')
    numero_nif = models.CharField(max_length=30, blank=True, verbose_name='NIF')
    delai_livraison = models.IntegerField(
        default=7, validators=[MinValueValidator(0)],
        verbose_name='Délai de livraison (jours)'
    )
    remise_habituelle = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        verbose_name='Remise habituelle (%)'
    )
    credit_max = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Crédit maximum (HTG)'
    )
    solde_actuel = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        verbose_name='Solde actuel (HTG)'
    )

    # Conditions de paiement
    conditions_paiement = models.CharField(max_length=200, blank=True, verbose_name='Conditions de paiement')
    mode_paiement = models.CharField(max_length=100, blank=True, verbose_name='Mode de paiement préféré')

    # Évaluation
    note = models.IntegerField(default=3, verbose_name='Note (1-5)')
    actif = models.BooleanField(default=True, verbose_name='Actif')
    notes = models.TextField(blank=True, verbose_name='Notes')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Fournisseur'
        verbose_name_plural = 'Fournisseurs'
        ordering = ['nom']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['actif', 'nom']),
        ]

    def __str__(self):
        return f"{self.nom} ({self.code})"

    def save(self, *args, **kwargs):
        if not self.code:
            dernier = Fournisseur.objects.filter(
                code__startswith='FOUR'
            ).order_by('-code').first()
            if dernier:
                try:
                    num = int(dernier.code[4:]) + 1
                except (ValueError, IndexError):
                    num = 1
            else:
                num = 1
            self.code = f'FOUR{num:04d}'
        super().save(*args, **kwargs)

    @property
    def total_commandes(self):
        return self.commandes.count()

    @property
    def montant_total_achats(self):
        from django.db.models import Sum
        total = self.commandes.filter(
            statut='receptionne'
        ).aggregate(total=Sum('montant_total'))['total']
        return total or 0
