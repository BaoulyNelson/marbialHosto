"""Administration - Stock"""
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import Lot, MouvementStock, AlerteStock, Inventaire, LigneInventaire


@admin.register(Lot)
class LotAdmin(admin.ModelAdmin):
    list_display  = ['numero_lot', 'medicament', 'quantite_disponible',
                     'date_expiration', 'statut_exp_display', 'fournisseur',
                     'prix_achat_unitaire', 'actif']
    list_filter   = ['actif', 'fournisseur', 'medicament__categorie']
    search_fields = ['numero_lot', 'medicament__denomination', 'medicament__code']
    date_hierarchy = 'date_reception'
    ordering      = ['date_expiration']
    readonly_fields = ['date_creation', 'valeur_stock_display']
    list_per_page  = 30

    fieldsets = [
        ('Médicament & lot', {
            'fields': ('medicament', 'numero_lot', 'date_fabrication',
                       'date_expiration', 'emplacement')
        }),
        ('Quantités', {
            'fields': ('quantite_initiale', 'quantite_disponible', 'valeur_stock_display')
        }),
        ('Achat', {
            'fields': ('prix_achat_unitaire', 'fournisseur',
                       'bon_livraison', 'date_reception')
        }),
        ('Statut', {'fields': ('actif', 'notes', 'date_creation')}),
    ]

    def statut_exp_display(self, obj):
        jours = obj.jours_avant_expiration
        if obj.est_expire:
            return format_html('<span style="color:#ef4444;font-weight:700">Expiré</span>')
        elif jours <= 30:
            return format_html('<span style="color:#ef4444">⚠ {}j</span>', jours)
        elif jours <= 90:
            return format_html('<span style="color:#f59e0b">{}j</span>', jours)
        return format_html('<span style="color:#22c55e">{}j</span>', jours)
    statut_exp_display.short_description = 'Expiration'

    def valeur_stock_display(self, obj):
        return f"{obj.valeur_stock:,.2f} HTG"
    valeur_stock_display.short_description = 'Valeur stock'


class LigneMouvementInline(admin.TabularInline):
    model  = MouvementStock
    extra  = 0
    fields = ['type_mouvement', 'quantite', 'quantite_avant',
              'quantite_apres', 'date_mouvement', 'utilisateur']
    readonly_fields = fields
    can_delete = False
    show_change_link = True
    max_num = 10


@admin.register(MouvementStock)
class MouvementStockAdmin(admin.ModelAdmin):
    list_display  = ['date_mouvement', 'medicament_display', 'lot',
                     'type_display', 'quantite_display',
                     'quantite_avant', 'quantite_apres', 'utilisateur']
    list_filter   = ['type_mouvement', 'lot__medicament__categorie']
    search_fields = ['lot__numero_lot', 'lot__medicament__denomination',
                     'reference', 'motif']
    date_hierarchy = 'date_mouvement'
    ordering      = ['-date_mouvement']
    readonly_fields = [f.name for f in MouvementStock._meta.fields]

    def medicament_display(self, obj):
        return obj.lot.medicament.denomination
    medicament_display.short_description = 'Médicament'

    def type_display(self, obj):
        est_entree = 'entree' in obj.type_mouvement
        color = '#22c55e' if est_entree else '#ef4444'
        return format_html(
            '<span style="color:{}">{}</span>',
            color, obj.get_type_mouvement_display()
        )
    type_display.short_description = 'Type'

    def quantite_display(self, obj):
        est_entree = 'entree' in obj.type_mouvement
        signe = '+' if est_entree else '-'
        color = '#22c55e' if est_entree else '#ef4444'
        return format_html(
            '<b style="color:{}">{}{}</b>', color, signe, abs(obj.quantite)
        )
    quantite_display.short_description = 'Quantité'

    def has_add_permission(self, request):          return False
    def has_change_permission(self, request, obj=None): return False


@admin.register(AlerteStock)
class AlerteStockAdmin(admin.ModelAdmin):
    list_display  = ['medicament', 'type_alerte', 'niveau_urgence',
                     'message_court', 'est_lue', 'est_resolue', 'date_creation']
    list_filter   = ['type_alerte', 'niveau_urgence', 'est_resolue', 'est_lue']
    search_fields = ['medicament__denomination', 'message']
    date_hierarchy = 'date_creation'
    ordering      = ['-date_creation']
    list_editable  = ['est_resolue', 'est_lue']
    readonly_fields = ['date_creation', 'date_lecture']
    actions        = ['marquer_resolues']

    def message_court(self, obj):
        return obj.message[:60] + '…' if len(obj.message) > 60 else obj.message
    message_court.short_description = 'Message'

    def marquer_resolues(self, request, queryset):
        queryset.update(est_resolue=True, est_lue=True, lue_par=request.user,
                        date_lecture=timezone.now())
        self.message_user(request, f"{queryset.count()} alerte(s) marquée(s) résolue(s).")
    marquer_resolues.short_description = 'Marquer comme résolues'


class LigneInventaireInline(admin.TabularInline):
    model  = LigneInventaire
    extra  = 0
    fields = ['lot', 'quantite_theorique', 'quantite_comptee', 'ecart', 'observations']
    readonly_fields = ['ecart']


@admin.register(Inventaire)
class InventaireAdmin(admin.ModelAdmin):
    list_display  = ['reference', 'statut', 'date_debut', 'date_fin',
                     'responsable', 'nb_lignes']
    list_filter   = ['statut']
    search_fields = ['reference', 'description']
    date_hierarchy = 'date_debut'
    readonly_fields = ['reference', 'date_creation']
    inlines        = [LigneInventaireInline]

    def nb_lignes(self, obj):
        return obj.lignes.count()
    nb_lignes.short_description = 'Lignes'
