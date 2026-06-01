from django.contrib import admin
# Administration de l'application achats
"""Administration - Achats"""
from django.contrib import admin
from django.utils.html import format_html
from .models import CommandeAchat, LigneCommande


class LigneCommandeInline(admin.TabularInline):
    model  = LigneCommande
    extra  = 1
    fields = ['medicament', 'quantite_commandee', 'quantite_recue',
              'prix_unitaire_ht', 'taux_tva', 'remise_ligne',
              'montant_total', 'numero_lot_recu', 'date_expiration_lot']
    readonly_fields = ['montant_total', 'quantite_recue']


@admin.register(CommandeAchat)
class CommandeAchatAdmin(admin.ModelAdmin):
    list_display   = ['numero', 'fournisseur', 'statut_badge', 'date_commande',
                      'date_livraison_prevue', 'montant_total', 'nb_lignes', 'cree_par']
    list_filter    = ['statut', 'fournisseur']
    search_fields  = ['numero', 'fournisseur__nom', 'reference_fournisseur']
    date_hierarchy = 'date_commande'
    ordering       = ['-date_commande']
    readonly_fields = ['numero', 'date_creation', 'date_modification',
                       'montant_ht', 'montant_tva', 'montant_total']
    inlines        = [LigneCommandeInline]

    fieldsets = [
        ('Commande', {
            'fields': ('numero', 'fournisseur', 'statut',
                       'date_commande', 'date_livraison_prevue',
                       'date_reception', 'reference_fournisseur')
        }),
        ('Montants', {
            'fields': ('montant_ht', 'montant_tva', 'remise_globale',
                       'frais_livraison', 'montant_total', 'montant_paye')
        }),
        ('Responsables', {
            'fields': ('cree_par', 'receptionnee_par', 'notes')
        }),
        ('Dates système', {
            'fields': ('date_creation', 'date_modification'),
            'classes': ['collapse']
        }),
    ]

    def statut_badge(self, obj):
        colors = {
            'brouillon': '#94a3b8', 'envoyee': '#3b82f6',
            'partiellement_recue': '#f59e0b',
            'receptionne': '#22c55e', 'annulee': '#ef4444',
        }
        return format_html(
            '<span style="background:{};color:white;padding:2px 10px;'
            'border-radius:10px;font-size:11px">{}</span>',
            colors.get(obj.statut, '#94a3b8'),
            obj.get_statut_display()
        )
    statut_badge.short_description = 'Statut'

    def nb_lignes(self, obj):
        return obj.lignes.count()
    nb_lignes.short_description = 'Lignes'

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.cree_par = request.user
        super().save_model(request, obj, form, change)


@admin.register(LigneCommande)
class LigneCommandeAdmin(admin.ModelAdmin):
    list_display  = ['commande', 'medicament', 'quantite_commandee',
                     'quantite_recue', 'prix_unitaire_ht', 'montant_total',
                     'est_completement_recu']
    list_filter   = ['medicament__categorie']
    search_fields = ['commande__numero', 'medicament__denomination']
    readonly_fields = ['montant_ht', 'montant_tva', 'montant_total',
                       'quantite_restante', 'est_completement_recu']

    def est_completement_recu(self, obj):
        ok = obj.est_completement_recu
        return format_html(
            '<span style="color:{}">{}</span>',
            '#22c55e' if ok else '#ef4444',
            '✓ Oui' if ok else '✗ Non'
        )
    est_completement_recu.short_description = 'Complet'
