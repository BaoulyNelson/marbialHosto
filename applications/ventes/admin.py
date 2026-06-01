"""Administration - Ventes"""
from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum
from .models import Vente, LigneVente, RetourVente


class LigneVenteInline(admin.TabularInline):
    model  = LigneVente
    extra  = 0
    fields = ['medicament', 'lot', 'quantite', 'prix_unitaire_ht',
              'taux_tva', 'remise_ligne', 'montant_total']
    readonly_fields = ['montant_total']
    show_change_link = False


@admin.register(Vente)
class VenteAdmin(admin.ModelAdmin):
    list_display   = ['numero', 'date_vente', 'client_display', 'vendeur',
                      'mode_paiement', 'montant_total', 'statut_badge', 'imprimee']
    list_filter    = ['statut', 'mode_paiement', 'imprimee']
    search_fields  = ['numero', 'client__nom', 'client__prenom', 'client__telephone']
    date_hierarchy = 'date_vente'
    ordering       = ['-date_vente']
    readonly_fields = ['numero', 'date_creation', 'date_modification',
                       'montant_ht', 'montant_tva', 'montant_total',
                       'monnaie_rendue', 'nombre_articles_display']
    inlines        = [LigneVenteInline]
    list_per_page  = 30

    fieldsets = [
        ('Vente', {
            'fields': ('numero', 'statut', 'date_vente', 'client',
                       'vendeur', 'ordonnance', 'session_caisse')
        }),
        ('Montants', {
            'fields': ('montant_ht', 'montant_tva', 'remise_pourcentage',
                       'remise_montant', 'montant_total',
                       'montant_paye', 'monnaie_rendue', 'part_assurance')
        }),
        ('Paiement', {
            'fields': ('mode_paiement', 'imprimee', 'notes', 'motif_annulation')
        }),
        ('Dates', {'fields': ('date_creation', 'date_modification')}),
    ]

    def client_display(self, obj):
        return obj.client.nom_complet if obj.client else format_html(
            '<span style="color:#94a3b8">Comptoir</span>'
        )
    client_display.short_description = 'Client'

    def statut_badge(self, obj):
        colors = {
            'validee': '#22c55e', 'en_cours': '#3b82f6',
            'annulee': '#ef4444', 'remboursee': '#f59e0b'
        }
        return format_html(
            '<span style="background:{};color:white;padding:2px 10px;'
            'border-radius:10px;font-size:11px">{}</span>',
            colors.get(obj.statut, '#94a3b8'),
            obj.get_statut_display()
        )
    statut_badge.short_description = 'Statut'

    def nombre_articles_display(self, obj):
        return obj.nombre_articles
    nombre_articles_display.short_description = 'Nombre d\'articles'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('client', 'vendeur')


@admin.register(LigneVente)
class LigneVenteAdmin(admin.ModelAdmin):
    list_display  = ['vente', 'medicament', 'lot', 'quantite',
                     'prix_unitaire_ht', 'montant_total', 'est_prescrit']
    list_filter   = ['est_prescrit', 'medicament__categorie']
    search_fields = ['vente__numero', 'medicament__denomination']
    readonly_fields = ['montant_ht', 'montant_tva', 'montant_total']

    def has_add_permission(self, request): return False


@admin.register(RetourVente)
class RetourVenteAdmin(admin.ModelAdmin):
    list_display  = ['numero', 'vente', 'motif', 'montant_rembourse',
                     'mode_remboursement', 'stock_reintegre', 'date_retour']
    list_filter   = ['motif', 'stock_reintegre', 'mode_remboursement']
    search_fields = ['numero', 'vente__numero']
    date_hierarchy = 'date_retour'
    readonly_fields = ['numero', 'date_retour']
