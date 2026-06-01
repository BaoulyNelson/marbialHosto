"""Administration - Paramètres"""
from django.contrib import admin
from django.utils.html import format_html
from .models import ConfigurationPharmacie, Parametre


@admin.register(ConfigurationPharmacie)
class ConfigurationPharmacieAdmin(admin.ModelAdmin):
    list_display  = ['nom', 'telephone', 'email', 'devise',
                     'seuil_alerte_stock', 'date_modification']
    readonly_fields = ['date_modification']
    fieldsets = [
        ('Identité', {
            'fields': ('nom', 'slogan', 'logo', 'numero_licence', 'numero_nif')
        }),
        ('Coordonnées', {
            'fields': ('adresse', 'ville', 'telephone', 'telephone_2',
                       'email', 'site_web')
        }),
        ('Paramètres métier', {
            'fields': ('devise', 'symbole_devise', 'taux_tva_defaut',
                       'seuil_alerte_stock', 'jours_alerte_expiration',
                       'remise_max_vendeur', 'permettre_vente_dette',
                       'impression_automatique', 'afficher_prix_ttc')
        }),
        ('Documents', {
            'fields': ('pied_recu', 'mention_legale')
        }),
        ('Système', {'fields': ('date_modification',)}),
    ]

    def has_add_permission(self, request):
        # Un seul enregistrement autorisé (singleton)
        return not ConfigurationPharmacie.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Parametre)
class ParametreAdmin(admin.ModelAdmin):
    list_display  = ['cle', 'valeur_courte', 'type_valeur',
                     'modifiable', 'date_modification']
    list_filter   = ['type_valeur', 'modifiable']
    search_fields = ['cle', 'description']
    list_editable = ['modifiable']
    ordering      = ['cle']
    readonly_fields = ['date_modification']

    def valeur_courte(self, obj):
        v = str(obj.valeur)
        return v[:50] + '…' if len(v) > 50 else v
    valeur_courte.short_description = 'Valeur'

    def get_readonly_fields(self, request, obj=None):
        if obj and not obj.modifiable:
            return [f.name for f in self.model._meta.fields]
        return self.readonly_fields
