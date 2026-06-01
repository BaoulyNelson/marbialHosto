"""
Modèles de paramètres - Pharmacie Pro
"""

from django.db import models


class ConfigurationPharmacie(models.Model):
    """Configuration générale de la pharmacie (singleton)."""

    nom = models.CharField(max_length=200, default='Pharmacie Pro', verbose_name='Nom')
    slogan = models.CharField(max_length=300, blank=True, verbose_name='Slogan')
    adresse = models.TextField(blank=True, verbose_name='Adresse')
    ville = models.CharField(max_length=100, blank=True, verbose_name='Ville')
    telephone = models.CharField(max_length=20, blank=True, verbose_name='Téléphone')
    telephone_2 = models.CharField(max_length=20, blank=True, verbose_name='Téléphone 2')
    email = models.EmailField(blank=True, verbose_name='Email')
    site_web = models.URLField(blank=True, verbose_name='Site web')
    numero_licence = models.CharField(max_length=50, blank=True, verbose_name='Numéro de licence')
    numero_nif = models.CharField(max_length=30, blank=True, verbose_name='NIF')
    logo = models.ImageField(upload_to='config/', blank=True, null=True, verbose_name='Logo')

    # Paramètres métier
    devise = models.CharField(max_length=10, default='HTG', verbose_name='Devise')
    symbole_devise = models.CharField(max_length=5, default='G', verbose_name='Symbole devise')
    taux_tva_defaut = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name='TVA par défaut (%)')
    seuil_alerte_stock = models.IntegerField(default=10, verbose_name="Seuil d'alerte stock")
    jours_alerte_expiration = models.IntegerField(default=90, verbose_name="Jours alerte expiration")

    # Paramètres de vente
    permettre_vente_dette = models.BooleanField(default=False, verbose_name='Permettre vente à crédit')
    remise_max_vendeur = models.DecimalField(max_digits=5, decimal_places=2, default=5, verbose_name='Remise max vendeur (%)')
    impression_automatique = models.BooleanField(default=False, verbose_name='Impression automatique')
    afficher_prix_ttc = models.BooleanField(default=True, verbose_name='Afficher prix TTC')

    # Informations légales
    pied_recu = models.TextField(blank=True, default='Merci de votre visite. Bonne santé !', verbose_name='Pied de page reçu')
    mention_legale = models.TextField(blank=True, verbose_name='Mention légale')

    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configuration pharmacie'
        verbose_name_plural = 'Configuration pharmacie'

    def __str__(self):
        return f"Configuration - {self.nom}"

    @classmethod
    def obtenir_configuration(cls):
        """Retourne la configuration (crée une par défaut si inexistante)."""
        config, _ = cls.objects.get_or_create(pk=1)
        return config


class Parametre(models.Model):
    """Paramètres système généraux (clé-valeur)."""

    TYPES_VALEUR = [
        ('texte', 'Texte'),
        ('nombre', 'Nombre'),
        ('booleen', 'Booléen'),
        ('json', 'JSON'),
    ]

    cle = models.CharField(max_length=100, unique=True, verbose_name='Clé')
    valeur = models.TextField(verbose_name='Valeur')
    type_valeur = models.CharField(max_length=10, choices=TYPES_VALEUR, default='texte')
    description = models.TextField(blank=True, verbose_name='Description')
    modifiable = models.BooleanField(default=True, verbose_name='Modifiable')
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Paramètre'
        verbose_name_plural = 'Paramètres'
        ordering = ['cle']

    def __str__(self):
        return f"{self.cle} = {self.valeur}"
