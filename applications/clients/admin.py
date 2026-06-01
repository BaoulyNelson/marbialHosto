"""Administration - Clients"""
from django.contrib import admin
from django.utils.html import format_html
from .models import Client, Ordonnance, LigneOrdonnance


class OrdonnanceInline(admin.TabularInline):
    model  = Ordonnance
    extra  = 0
    fields = ['numero', 'medecin', 'date_prescription', 'statut']
    readonly_fields = ['numero']
    show_change_link = True
    max_num = 5


class LigneOrdonnanceInline(admin.TabularInline):
    model  = LigneOrdonnance
    extra  = 1
    fields = ['medicament', 'posologie', 'duree_traitement',
              'quantite_prescrite', 'quantite_delivree', 'renouvellement']


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display   = ['code', 'nom_complet_display', 'telephone', 'type_client',
                      'ville', 'assurance_badge', 'nombre_achats', 'actif']
    list_filter    = ['actif', 'type_client', 'sexe']
    search_fields  = ['nom', 'prenom', 'telephone', 'email', 'code',
                      'numero_assurance']
    ordering       = ['nom', 'prenom']
    list_editable  = ['actif']
    readonly_fields = ['code', 'date_creation', 'date_modification',
                       'nombre_achats', 'total_achats_display', 'age']
    inlines        = [OrdonnanceInline]
    list_per_page  = 30

    fieldsets = [
        ('Identité', {
            'fields': ('code', 'prenom', 'nom', 'type_client',
                       'sexe', 'date_naissance', 'age')
        }),
        ('Contact', {
            'fields': ('telephone', 'telephone_2', 'email', 'adresse', 'ville')
        }),
        ('Informations médicales', {
            'fields': ('groupe_sanguin', 'allergies',
                       'antecedents', 'medecin_traitant'),
            'classes': ['collapse']
        }),
        ('Assurance', {
            'fields': ('numero_assurance', 'compagnie_assurance', 'taux_couverture'),
            'classes': ['collapse']
        }),
        ('Fidélité & crédit', {
            'fields': ('points_fidelite', 'remise_client',
                       'credit_disponible', 'nombre_achats', 'total_achats_display')
        }),
        ('Statut', {
            'fields': ('actif', 'notes', 'date_creation', 'date_modification')
        }),
    ]

    def nom_complet_display(self, obj):
        return obj.nom_complet
    nom_complet_display.short_description = 'Nom complet'

    def assurance_badge(self, obj):
        if obj.numero_assurance:
            return format_html(
                '<span style="background:#dcfce7;color:#166534;padding:2px 8px;'
                'border-radius:10px;font-size:11px">✓ {}%</span>',
                obj.taux_couverture
            )
        return format_html('<span style="color:#94a3b8">-</span>')
    assurance_badge.short_description = 'Assurance'

    def nombre_achats(self, obj):
        return obj.nombre_ventes
    nombre_achats.short_description = 'Achats'

    def total_achats_display(self, obj):
        return f"{obj.total_achats:,.2f} HTG"
    total_achats_display.short_description = 'Total achats'


@admin.register(Ordonnance)
class OrdonnanceAdmin(admin.ModelAdmin):
    list_display   = ['numero', 'client', 'medecin', 'date_prescription',
                      'date_expiration', 'statut_badge', 'expiree_display']
    list_filter    = ['statut']
    search_fields  = ['numero', 'client__nom', 'client__prenom', 'medecin']
    date_hierarchy = 'date_prescription'
    readonly_fields = ['numero', 'date_creation', 'est_expiree']
    inlines        = [LigneOrdonnanceInline]

    def statut_badge(self, obj):
        colors = {
            'en_cours': '#3b82f6', 'traitee': '#22c55e',
            'partielle': '#f59e0b', 'expiree': '#ef4444', 'annulee': '#94a3b8'
        }
        return format_html(
            '<span style="background:{};color:white;padding:2px 8px;'
            'border-radius:10px;font-size:11px">{}</span>',
            colors.get(obj.statut, '#94a3b8'), obj.get_statut_display()
        )
    statut_badge.short_description = 'Statut'

    def expiree_display(self, obj):
        if obj.est_expiree:
            return format_html('<span style="color:#ef4444;font-weight:700">⚠ Expirée</span>')
        return format_html('<span style="color:#22c55e">✓ Valide</span>')
    expiree_display.short_description = 'Validité'
