"""Administration - Caisse"""
from django.contrib import admin
from django.utils.html import format_html
from .models import SessionCaisse, TransactionCaisse


class TransactionInline(admin.TabularInline):
    model  = TransactionCaisse
    extra  = 0
    fields = ['type_transaction', 'montant', 'mode_paiement',
              'reference', 'operateur', 'date_transaction']
    readonly_fields = fields
    can_delete = False
    show_change_link = True
    max_num = 20


@admin.register(SessionCaisse)
class SessionCaisseAdmin(admin.ModelAdmin):
    list_display  = ['numero', 'caissier', 'statut_badge', 'date_ouverture',
                     'date_fermeture', 'fond_ouverture', 'total_ventes',
                     'nombre_transactions', 'ecart_display']
    list_filter   = ['statut', 'caissier']
    search_fields = ['numero', 'caissier__username', 'caissier__first_name']
    date_hierarchy = 'date_ouverture'
    ordering      = ['-date_ouverture']
    readonly_fields = ['numero', 'fond_theorique', 'ecart', 'total_ventes',
                       'total_ventes_especes', 'total_ventes_carte',
                       'total_ventes_mobile', 'nombre_transactions']
    inlines       = [TransactionInline]

    fieldsets = [
        ('Session', {
            'fields': ('numero', 'caissier', 'statut',
                       'date_ouverture', 'date_fermeture')
        }),
        ('Fonds', {
            'fields': ('fond_ouverture', 'fond_fermeture',
                       'fond_theorique', 'ecart')
        }),
        ('Totaux', {
            'fields': ('total_ventes', 'total_ventes_especes',
                       'total_ventes_carte', 'total_ventes_mobile',
                       'nombre_transactions')
        }),
        ('Notes', {'fields': ('notes_fermeture', 'observations')}),
    ]

    def statut_badge(self, obj):
        colors = {
            'ouverte': '#22c55e', 'fermee': '#64748b', 'suspendue': '#f59e0b'
        }
        return format_html(
            '<span style="background:{};color:white;padding:2px 10px;'
            'border-radius:10px;font-size:11px">{}</span>',
            colors.get(obj.statut, '#94a3b8'),
            obj.get_statut_display()
        )
    statut_badge.short_description = 'Statut'

    def ecart_display(self, obj):
        if obj.statut != 'fermee':
            return format_html('<span style="color:#94a3b8">-</span>')
        color = '#22c55e' if obj.ecart == 0 else '#ef4444' if obj.ecart < 0 else '#f59e0b'
        signe = '+' if obj.ecart > 0 else ''
        return format_html(
            '<b style="color:{}">{}{:,.2f} G</b>', color, signe, obj.ecart
        )
    ecart_display.short_description = 'Écart'


@admin.register(TransactionCaisse)
class TransactionCaisseAdmin(admin.ModelAdmin):
    list_display  = ['date_transaction', 'session', 'type_transaction',
                     'montant_display', 'mode_paiement', 'reference', 'operateur']
    list_filter   = ['type_transaction', 'mode_paiement']
    search_fields = ['reference', 'session__numero',
                     'operateur__username', 'description']
    date_hierarchy = 'date_transaction'
    ordering      = ['-date_transaction']
    readonly_fields = [f.name for f in TransactionCaisse._meta.fields]

    def montant_display(self, obj):
        est_entree = 'entree' in obj.type_transaction
        color = '#22c55e' if est_entree else '#ef4444'
        signe = '+' if est_entree else '-'
        return format_html(
            '<b style="color:{}">{}{:,.2f} G</b>', color, signe, abs(obj.montant)
        )
    montant_display.short_description = 'Montant'

    def has_add_permission(self, request):          return False
    def has_change_permission(self, request, obj=None): return False
