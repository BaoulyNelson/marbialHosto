# medicaments/admin.py

from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum
from .models import CategoriesMedicament, FormePharmaceutique, Medicament
from django.db import models  # pour models.Q dans le filtre

@admin.register(CategoriesMedicament)
class CategoriesMedicamentAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code', 'afficher_couleur', 'nombre_medicaments', 'actif']
    list_filter = ['actif']
    search_fields = ['nom', 'code']
    list_editable = ['actif']
    ordering = ['nom']

    def afficher_couleur(self, obj):
        return format_html(
            '<span style="display:inline-block;width:16px;height:16px;'
            'border-radius:4px;background:{};vertical-align:middle;margin-right:6px"></span>{}',
            obj.couleur, obj.couleur
        )
    afficher_couleur.short_description = 'Couleur'


@admin.register(FormePharmaceutique)
class FormePharmaceutiqueAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code', 'unite_mesure']
    search_fields = ['nom', 'code']
    ordering = ['nom']


class StockFilter(admin.SimpleListFilter):
    title = 'État du stock'
    parameter_name = 'etat_stock'

    def lookups(self, request, model_admin):
        return [
            ('rupture',    'En rupture'),
            ('sous_seuil', 'Sous seuil'),
            ('ok',         'Stock normal'),
        ]

    def queryset(self, request, queryset):
        # On annote pour éviter N+1
        qs = queryset.annotate(
            stock_total=Sum('lots__quantite_disponible',
                            filter=models.Q(lots__actif=True, lots__quantite_disponible__gt=0))
        )
        if self.value() == 'rupture':
            return qs.filter(stock_total__isnull=True) | qs.filter(stock_total=0)
        if self.value() == 'sous_seuil':
            from django.db.models import F
            return qs.filter(stock_total__gt=0, stock_total__lte=F('seuil_alerte'))
        if self.value() == 'ok':
            from django.db.models import F
            return qs.filter(stock_total__gt=F('seuil_alerte'))
        return queryset


@admin.register(Medicament)
class MedicamentAdmin(admin.ModelAdmin):
    # ── Liste ──────────────────────────────────────────────────────────────
    list_display = [
        'code', 'denomination', 'dosage', 'categorie', 'forme',
        'type_prescription', 'prix_vente_htg', 'afficher_stock',
        'est_generique', 'actif',
    ]
    list_filter = [
        'actif', 'est_generique', 'type_prescription',
        'categorie', 'forme', StockFilter,
    ]
    search_fields = ['code', 'code_barre', 'denomination', 'dci']
    list_editable = ['actif']
    list_per_page = 30
    ordering = ['denomination']
    list_select_related = ['categorie', 'forme']

    # ── Détail ─────────────────────────────────────────────────────────────
    readonly_fields = [
        'date_creation', 'date_modification', 'cree_par',
        'afficher_stock', 'marge_beneficiaire_display',
    ]
    save_on_top = True

    fieldsets = [
        ('🔖 Identification', {
            'fields': (
                ('code', 'code_barre'),
                'denomination', 'dci', 'numero_amm',
            )
        }),
        ('🗂️ Classification', {
            'fields': (
                ('categorie', 'forme'),
                ('type_prescription', 'est_generique'),
                'medicament_original',
            )
        }),
        ('💊 Description', {
            'fields': (
                ('dosage', 'conditionnement', 'unite_stock'),
                'composition', 'indication', 'contre_indication',
                'effets_secondaires', 'posologie', 'conservation',
            ),
            'classes': ['collapse'],
        }),
        ('💰 Prix', {
            'fields': (
                ('prix_achat', 'prix_vente', 'taux_tva'),
                'marge_beneficiaire_display',
            )
        }),
        ('📦 Stock', {
            'fields': (
                ('seuil_alerte', 'stock_minimum'),
                'afficher_stock',
            )
        }),
        ('🖼️ Média', {
            'fields': ('image',),
            'classes': ['collapse'],
        }),
        ('📝 Notes & Métadonnées', {
            'fields': (
                'notes',
                ('date_creation', 'date_modification', 'cree_par'),
            ),
            'classes': ['collapse'],
        }),
    ]

    # ── Colonnes personnalisées ────────────────────────────────────────────
    def prix_vente_htg(self, obj):
        return format_html('<strong>{} G</strong>', f"{obj.prix_vente:,.0f}")
    prix_vente_htg.short_description = 'Prix vente'
    prix_vente_htg.admin_order_field = 'prix_vente'
    def afficher_stock(self, obj):
        stock = obj.stock_actuel
        if stock == 0:
            couleur, label = '#ef4444', f'Rupture'
        elif stock <= obj.seuil_alerte:
            couleur, label = '#f59e0b', f'{stock} ⚠️'
        else:
            couleur, label = '#22c55e', str(stock)
        return format_html(
            '<span style="color:{};font-weight:600">{}</span>', couleur, label
        )
    afficher_stock.short_description = 'Stock'

    def marge_beneficiaire_display(self, obj):
        marge = obj.marge_beneficiaire
        couleur = '#22c55e' if marge >= 20 else '#f59e0b' if marge >= 10 else '#ef4444'
        return format_html(
            '<strong style="color:{}">{} %</strong>', couleur, f"{marge:.1f}"
        )
    marge_beneficiaire_display.short_description = 'Marge bénéficiaire'

    # ── Sauvegarde ────────────────────────────────────────────────────────
    def save_model(self, request, obj, form, change):
        if not obj.cree_par:
            obj.cree_par = request.user.get_full_name() or request.user.username
        super().save_model(request, obj, form, change)

    # ── Optimisation queryset ─────────────────────────────────────────────
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'categorie', 'forme', 'medicament_original'
        )