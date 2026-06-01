"""Vues des achats - Pharmacie Pro"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.utils import timezone

from .models import CommandeAchat, LigneCommande
from applications.fournisseurs.models import Fournisseur
from applications.medicaments.models import Medicament
from applications.stock.models import Lot, MouvementStock
from applications.accounts.decorateurs import permission_requise
from applications.accounts.models import JournalActivite


@login_required
@permission_requise("peut_gerer_achats")
def liste_commandes(request):
    commandes = CommandeAchat.objects.select_related(
        "fournisseur", "cree_par"
    ).order_by("-date_commande")
    q = request.GET.get("q", "")
    statut = request.GET.get("statut", "")
    if q:
        commandes = commandes.filter(
            Q(numero__icontains=q) | Q(fournisseur__nom__icontains=q)
        )
    if statut:
        commandes = commandes.filter(statut=statut)
    paginator = Paginator(commandes, 20)
    page = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "achats/liste.html",
        {"commandes": page, "statuts": CommandeAchat.STATUTS, "q": q, "statut": statut},
    )


@login_required
@permission_requise("peut_gerer_achats")
def creer_commande(request):
    fournisseurs = Fournisseur.objects.filter(actif=True)
    medicaments = Medicament.objects.filter(actif=True).select_related("forme")
    if request.method == "POST":
        fournisseur_id = request.POST.get("fournisseur")
        fournisseur = get_object_or_404(Fournisseur, pk=fournisseur_id)
        commande = CommandeAchat.objects.create(
            fournisseur=fournisseur,
            date_livraison_prevue=request.POST.get("date_livraison_prevue") or None,
            notes=request.POST.get("notes", ""),
            cree_par=request.user,
        )
        # Lignes
        med_ids = request.POST.getlist("medicament_id")
        quantites = request.POST.getlist("quantite")
        prix = request.POST.getlist("prix_unitaire")
        for i, mid in enumerate(med_ids):
            if mid and quantites[i]:
                med = get_object_or_404(Medicament, pk=mid)
                LigneCommande.objects.create(
                    commande=commande,
                    medicament=med,
                    quantite_commandee=int(quantites[i]),
                    prix_unitaire_ht=(
                        float(prix[i]) if i < len(prix) and prix[i] else med.prix_achat
                    ),
                )
        commande.calculer_totaux()
        commande.save()
        messages.success(request, f"Commande {commande.numero} créée.")
        return redirect("achats:detail", pk=commande.pk)
    return render(
        request,
        "achats/formulaire.html",
        {"fournisseurs": fournisseurs, "medicaments": medicaments},
    )


@login_required
@permission_requise("peut_gerer_achats")
def detail_commande(request, pk):
    commande = get_object_or_404(
        CommandeAchat.objects.select_related("fournisseur", "cree_par"), pk=pk
    )
    lignes = commande.lignes.select_related("medicament")
    return render(
        request, "achats/detail.html", {"commande": commande, "lignes": lignes}
    )


@login_required
@permission_requise("peut_gerer_achats")
def receptionner_commande(request, pk):
    commande = get_object_or_404(CommandeAchat, pk=pk)
    if commande.statut not in ["envoyee", "partiellement_recue"]:
        messages.error(request, "Cette commande ne peut pas être réceptionnée.")
        return redirect("achats:detail", pk=pk)
    lignes = commande.lignes.select_related("medicament")

    if request.method == "POST":
        for ligne in lignes:
            qte_recue = int(request.POST.get(f"qte_{ligne.pk}", 0))
            num_lot = request.POST.get(f"lot_{ligne.pk}", "")
            date_exp = request.POST.get(f"exp_{ligne.pk}", "")

            if qte_recue > 0:
                ligne.quantite_recue = qte_recue
                ligne.numero_lot_recu = num_lot
                if date_exp:
                    from datetime import datetime

                    ligne.date_expiration_lot = datetime.strptime(
                        date_exp, "%Y-%m-%d"
                    ).date()
                ligne.save()

                # Créer un lot en stock
                lot = Lot.objects.create(
                    medicament=ligne.medicament,
                    numero_lot=num_lot or f"LOT-{commande.numero}-{ligne.pk}",
                    date_expiration=ligne.date_expiration_lot
                    or timezone.now().date().replace(year=timezone.now().year + 2),
                    quantite_initiale=qte_recue,
                    quantite_disponible=qte_recue,
                    prix_achat_unitaire=ligne.prix_unitaire_ht,
                    fournisseur=commande.fournisseur,
                    bon_livraison=commande.numero,
                    cree_par=request.user,
                )
                MouvementStock.objects.create(
                    lot=lot,
                    type_mouvement="entree_achat",
                    quantite=qte_recue,
                    quantite_avant=0,
                    quantite_apres=qte_recue,
                    prix_unitaire=ligne.prix_unitaire_ht,
                    reference=commande.numero,
                    utilisateur=request.user,
                    commande=commande,
                )

        # Statut commande
        toutes_recues = all(l.est_completement_recu for l in commande.lignes.all())
        commande.statut = "receptionne" if toutes_recues else "partiellement_recue"
        commande.date_reception = timezone.now().date()
        commande.receptionnee_par = request.user
        commande.save()

        JournalActivite.objects.create(
            utilisateur=request.user,
            type_action="achat",
            module="Achats",
            description=f"Réception commande {commande.numero}",
            objet_type="CommandeAchat",
            objet_id=commande.pk,
        )
        messages.success(
            request, f"Commande {commande.numero} réceptionnée avec succès."
        )
        return redirect("achats:detail", pk=pk)

    return render(
        request, "achats/reception.html", {"commande": commande, "lignes": lignes}
    )
