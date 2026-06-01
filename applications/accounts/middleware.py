"""
Middleware de journalisation - Pharmacie Pro
"""

from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
import logging

logger = logging.getLogger('pharmacie')

URLS_EXCLUES = [
    '/static/',
    '/media/',
    '/favicon.ico',
    '/admin/jsi18n/',
]


class JournalisationActiviteMiddleware(MiddlewareMixin):
    """Middleware pour journaliser les activités importantes."""

    def process_request(self, request):
        """Enregistre certaines requêtes dans le journal."""
        if not request.user.is_authenticated:
            return None

        url = request.path
        # Exclure les fichiers statiques et médias
        for exclusion in URLS_EXCLUES:
            if url.startswith(exclusion):
                return None

        # Journaliser uniquement les actions POST significatives
        if request.method == 'POST' and self._est_action_importante(url):
            logger.info(
                f"[{timezone.now().strftime('%d/%m/%Y %H:%M:%S')}] "
                f"Utilisateur: {request.user.username} | "
                f"URL: {url} | IP: {self._obtenir_ip(request)}"
            )

        return None

    def _est_action_importante(self, url):
        """Détermine si l'URL correspond à une action importante."""
        actions_importantes = [
            '/ventes/',
            '/achats/',
            '/stock/',
            '/caisse/',
            '/employes/',
            '/parametres/',
        ]
        return any(url.startswith(action) for action in actions_importantes)

    def _obtenir_ip(self, request):
        x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded:
            return x_forwarded.split(',')[0]
        return request.META.get('REMOTE_ADDR', '')
