"""Administration - Fournisseurs"""
from django.contrib import admin
from django.utils.html import format_html
from .models import Fournisseur


@admin.register(Fournisseur)
class FournisseurAdmin(admin.ModelAdmin):
    list_display  = ['code', 'nom', 'type_fournisseur', 'contact_principal',
                     'telephone', 'ville', 'delai_livraison',
                     'note_etoiles', 'nb_commandes', 'actif']
    list_filter   = ['actif', 'type_fournisseur', 'pays']
    search_fields = ['nom', 'code', 'telephone', 'email',
                     'contact_principal', 'numero_nif']
    ordering      = ['nom']
    list_editable = ['actif']
    readonly_fields = ['code', 'date_creation', 'date_modification',
                       'total_commandes', 'montant_achats_display']
    list_per_page  = 25

    fieldsets = [
        ('Identification', {
            'fields': ('code', 'nom', 'type_fournisseur',
                       'numero_registre', 'numero_nif', 'actif')
        }),
        ('Contact', {
            'fields': ('contact_principal', 'telephone', 'telephone_2',
                       'fax', 'email')
        }),
        ('Adresse', {
            'fields': ('adresse', 'ville', 'code_postal', 'pays')
        }),
        ('Conditions commerciales', {
            'fields': ('delai_livraison', 'remise_habituelle',
                       'credit_max', 'solde_actuel',
                       'conditions_paiement', 'mode_paiement')
        }),
        ('Évaluation & historique', {
            'fields': ('note', 'total_commandes', 'montant_achats_display',
                       'notes', 'date_creation', 'date_modification')
        }),
    ]

    def note_etoiles(self, obj):
        etoiles = '★' * obj.note + '☆' * (5 - obj.note)
        return format_html(
            '<span style="color:#f59e0b">{}</span>', etoiles
        )
    note_etoiles.short_description = 'Note'

    def nb_commandes(self, obj):
        return obj.total_commandes
    nb_commandes.short_description = 'Commandes'

    def montant_achats_display(self, obj):
        return f"{obj.montant_total_achats:,.2f} HTG"
    montant_achats_display.short_description = 'Total achats'
