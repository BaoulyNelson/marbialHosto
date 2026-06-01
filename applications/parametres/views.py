"""Vues des parametres - Pharmacie Pro"""

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ConfigurationPharmacie
from applications.accounts.decorateurs import admin_requis


@login_required
@admin_requis
def configuration(request):
    config = ConfigurationPharmacie.obtenir_configuration()
    return render(request, "parametres/configuration.html", {"config": config})


@login_required
@admin_requis
def sauvegarder_configuration(request):
    if request.method == "POST":
        config = ConfigurationPharmacie.obtenir_configuration()
        config.nom = request.POST.get("nom", config.nom)
        config.slogan = request.POST.get("slogan", "")
        config.adresse = request.POST.get("adresse", "")
        config.ville = request.POST.get("ville", "")
        config.telephone = request.POST.get("telephone", "")
        config.telephone_2 = request.POST.get("telephone_2", "")
        config.email = request.POST.get("email", "")
        config.site_web = request.POST.get("site_web", "")
        config.numero_licence = request.POST.get("numero_licence", "")
        config.numero_nif = request.POST.get("numero_nif", "")
        config.devise = request.POST.get("devise", "HTG")
        config.symbole_devise = request.POST.get("symbole_devise", "G")

        config.seuil_alerte_stock = int(request.POST.get("seuil_alerte_stock") or 10)
        config.jours_alerte_expiration = int(
            request.POST.get("jours_alerte_expiration") or 90
        )
        config.remise_max_vendeur = request.POST.get("remise_max_vendeur") or 5
        config.pied_recu = request.POST.get("pied_recu", "")
        config.mention_legale = request.POST.get("mention_legale", "")
        config.permettre_vente_dette = "permettre_vente_dette" in request.POST
        config.impression_automatique = "impression_automatique" in request.POST
        if "logo" in request.FILES:
            config.logo = request.FILES["logo"]
        config.save()
        messages.success(request, "Configuration sauvegardee avec succes.")
    return redirect("parametres:configuration")
