"""
URL configuration for marbialHosto project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect, render

# Admin branding
admin.site.site_header = "Administration Pharmacie Pro"
admin.site.site_title = "Pharmacie Pro"
admin.site.index_title = "Tableau de bord administrateur"


# Page d'accueil
def accueil(request):
    if request.user.is_authenticated:
        return redirect("hospital:dashboard")
    return render(request, "public/accueil.html")


urlpatterns = [
    # Accueil
    path("", accueil, name="accueil"),
    # Admin
    path("admin/", admin.site.urls),
    # comptes
    path("comptes/", include("applications.accounts.urls")),
    # Modules métier
    # config/urls.py — ajoute cette ligne dans urlpatterns
    path("hospital/", include("applications.hospital.urls")),
    path("tableau-de-bord/", include("applications.tableau_bord.urls")),
    path("medicaments/", include("applications.medicaments.urls")),
    path("stock/", include("applications.stock.urls")),
    path("ventes/", include("applications.ventes.urls")),
    path("achats/", include("applications.achats.urls")),
    path("clients/", include("applications.clients.urls")),
    path("fournisseurs/", include("applications.fournisseurs.urls")),
    path("employes/", include("applications.employes.urls")),
    path("caisse/", include("applications.caisse.urls")),
    path("rapports/", include("applications.rapports.urls")),
    path("parametres/", include("applications.parametres.urls")),
]

# Static / media
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)


# Error handlers
handler400 = "applications.accounts.views.erreur_400"
handler403 = "applications.accounts.views.erreur_403"
handler404 = "applications.accounts.views.erreur_404"
handler500 = "applications.accounts.views.erreur_500"
