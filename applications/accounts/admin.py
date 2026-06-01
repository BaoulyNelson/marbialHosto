"""Administration - Authentification"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import CustomUser, Role, JournalActivite


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ["nom", "code", "badge_permissions", "nb_utilisateurs", "actif"]
    list_filter = ["actif"]
    search_fields = ["nom", "code"]
    list_editable = ["actif"]
    fieldsets = [
        ("Informations", {"fields": ("nom", "code", "description", "actif")}),
        (
            "Permissions ventes",
            {
                "fields": (
                    "peut_vendre",
                    "peut_annuler_ventes",
                    "peut_appliquer_remises",
                )
            },
        ),
        (
            "Permissions stock & achats",
            {
                "fields": (
                    "peut_gerer_stock",
                    "peut_gerer_achats",
                )
            },
        ),
        (
            "Permissions relations",
            {
                "fields": (
                    "peut_gerer_clients",
                    "peut_gerer_fournisseurs",
                )
            },
        ),
        (
            "Permissions administration",
            {
                "fields": (
                    "peut_voir_rapports",
                    "peut_gerer_employes",
                    "peut_gerer_parametres",
                    "peut_voir_caisse",
                )
            },
        ),
    ]

    def nb_utilisateurs(self, obj):
        return obj.utilisateurs.count()

    nb_utilisateurs.short_description = "Utilisateurs"

    def badge_permissions(self, obj):
        perms = []
        if obj.peut_vendre:
            perms.append("Ventes")
        if obj.peut_gerer_stock:
            perms.append("Stock")
        if obj.peut_gerer_achats:
            perms.append("Achats")
        if obj.peut_voir_rapports:
            perms.append("Rapports")
        badges = " ".join(
            f'<span style="background:#0f7a5a;color:white;padding:2px 7px;border-radius:10px;font-size:11px">{p}</span>'
            for p in perms
        )
        return format_html(badges or '<span style="color:#999">Aucune</span>')

    badge_permissions.short_description = "Permissions principales"


@admin.register(CustomUser)
class UtilisateurAdmin(UserAdmin):
    list_display = [
        "username",
        "nom_complet_display",
        "email",
        "role",
        "numero_employe",
        "is_active",
        "compte_bloque",
        "date_joined",
    ]
    list_filter = ["role", "is_active", "compte_bloque", "is_staff"]
    search_fields = ["username", "first_name", "last_name", "email", "numero_employe"]
    list_editable = ["is_active"]
    ordering = ["last_name", "first_name"]
    readonly_fields = [
        "numero_employe",
        "date_joined",
        "last_login",
        "derniere_connexion_ip",
        "tentatives_connexion",
    ]

    fieldsets = UserAdmin.fieldsets + (
        (
            "Informations pharmacie",
            {
                "fields": (
                    "role",
                    "numero_employe",
                    "telephone",
                    "poste",
                    "date_embauche",
                    "salaire",
                    "photo",
                    "adresse",
                    "date_naissance",
                )
            },
        ),
        (
            "Sécurité & session",
            {
                "fields": (
                    "compte_bloque",
                    "tentatives_connexion",
                    "derniere_connexion_ip",
                    "notifications_email",
                    "theme",
                )
            },
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Informations pharmacie",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "role",
                    "telephone",
                    "poste",
                )
            },
        ),
    )

    def nom_complet_display(self, obj):
        return obj.get_full_name() or "-"

    nom_complet_display.short_description = "Nom complet"


@admin.register(JournalActivite)
class JournalActiviteAdmin(admin.ModelAdmin):
    list_display = [
        "date_heure",
        "utilisateur",
        "type_action",
        "module",
        "description_courte",
        "adresse_ip",
        "statut",
    ]
    list_filter = ["type_action", "module", "statut"]
    search_fields = ["utilisateur__username", "description", "module"]
    date_hierarchy = "date_heure"
    ordering = ["-date_heure"]
    readonly_fields = [
        "utilisateur",
        "type_action",
        "module",
        "description",
        "objet_type",
        "objet_id",
        "adresse_ip",
        "donnees_avant",
        "donnees_apres",
        "date_heure",
        "statut",
    ]

    def description_courte(self, obj):
        return (
            obj.description[:60] + "…" if len(obj.description) > 60 else obj.description
        )

    description_courte.short_description = "Description"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser