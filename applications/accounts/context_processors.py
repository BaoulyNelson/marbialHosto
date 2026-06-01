# authentification/context_processors.py

def permissions_utilisateur(request):
    """Injecte les permissions de l'utilisateur dans tous les templates."""
    if not request.user.is_authenticated:
        return {'perms_pharmacie': {}}

    permissions = [
        'peut_vendre',
        'peut_gerer_stock',
        'peut_gerer_achats',
        'peut_voir_rapports',
        'peut_gerer_employes',
        'peut_gerer_parametres',
        'peut_gerer_clients',
        'peut_gerer_fournisseurs',
        'peut_voir_caisse',
        'peut_annuler_ventes',
        'peut_appliquer_remises',
    ]

    perms = {perm: request.user.a_permission(perm) for perm in permissions}
    perms['est_admin'] = (
        request.user.is_superuser or
        bool(request.user.role and request.user.role.code == 'administrateur')
    )
    perms['est_pharmacien'] = (
        request.user.is_superuser or
        bool(request.user.role and request.user.role.code in ['administrateur', 'pharmacien'])
    )

    return {'perms_pharmacie': perms}