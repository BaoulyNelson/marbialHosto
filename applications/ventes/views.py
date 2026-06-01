"""
Vues des ventes - Pharmacie Pro
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.utils import timezone
from django.views.decorators.http import require_POST
import json

from .models import Vente, LigneVente, RetourVente
from applications.medicaments.models import Medicament
from applications.stock.models import Lot, MouvementStock
from applications.clients.models import Client
from applications.caisse.models import SessionCaisse, TransactionCaisse
from applications.accounts.models import JournalActivite
from applications.accounts.decorateurs import permission_requise


@login_required
@permission_requise("peut_vendre")
def point_de_vente(request):
    """Point de vente (caisse)."""
    # Vérifier si une session de caisse est ouverte
    session = SessionCaisse.objects.filter(
        caissier=request.user, statut="ouverte"
    ).first()

    clients = Client.objects.filter(actif=True).order_by("nom", "prenom")
    categories = None

    from applications.medicaments.models import CategoriesMedicament

    categories = CategoriesMedicament.objects.filter(actif=True)

    return render(
        request,
        "ventes/point_de_vente.html",
        {
            "session_caisse": session,
            "clients": clients,
            "categories": categories,
        },
    )


# ─── Remplace UNIQUEMENT la fonction rechercher_medicament dans ventes/views.py ───


def rechercher_medicament(request):
    """Pas de @login_required : on gère manuellement pour retourner du JSON."""
    if not request.user.is_authenticated:
        return JsonResponse({"erreur": "Non authentifié", "resultats": []}, status=401)
    """API de recherche de médicaments pour le POS.
    Accepte :
      - ?q=texte          → recherche textuelle (min 2 caractères)
      - ?categorie_id=3   → tous les médicaments d'une catégorie (q peut être vide)
    Les deux peuvent être combinés.
    """
    q = request.GET.get("q", "").strip()
    categorie_id = request.GET.get("categorie_id", "").strip()

    # Il faut au moins un critère non vide
    if not q and not categorie_id:
        return JsonResponse({"resultats": []})
    # Texte trop court ET pas de catégorie → rien
    if q and len(q) < 2 and not categorie_id:
        return JsonResponse({"resultats": []})

    medicaments = Medicament.objects.filter(actif=True).select_related("forme")

    # Filtre textuel (optionnel si catégorie fournie)
    if q:
        medicaments = medicaments.filter(
            Q(denomination__icontains=q)
            | Q(dci__icontains=q)
            | Q(code__icontains=q)
            | Q(code_barre__icontains=q)
        )

    # Filtre par catégorie (optionnel)
    if categorie_id:
        medicaments = medicaments.filter(categorie__id=categorie_id)

    medicaments = medicaments.prefetch_related("lots")[:30]

    resultats = []
    for med in medicaments:
        stock = med.stock_actuel
        lot_principal = med.get_lots_disponibles().first()
        resultats.append(
            {
                "id": med.pk,
                "code": med.code,
                "denomination": med.denomination,
                "dosage": med.dosage,
                "forme": med.forme.nom if med.forme else "",
                "prix_vente": float(med.prix_vente),
                "stock": stock,
                "lot_id": lot_principal.pk if lot_principal else None,
                "lot_numero": lot_principal.numero_lot if lot_principal else "",
                "date_expiration": (
                    lot_principal.date_expiration.strftime("%d/%m/%Y")
                    if lot_principal
                    else ""
                ),
                "statut_stock": (
                    "rupture"
                    if stock == 0
                    else ("faible" if stock <= med.seuil_alerte else "ok")
                ),
            }
        )

    return JsonResponse({"resultats": resultats})


@login_required
@permission_requise("peut_vendre")
def creer_vente(request):
    """Créer et enregistrer une vente."""
    if request.method != "POST":
        return JsonResponse({"erreur": "Méthode non autorisée"}, status=405)

    try:
        donnees = json.loads(request.body)
        lignes = donnees.get("lignes", [])

        if not lignes:
            return JsonResponse({"erreur": "Aucun article dans la vente"}, status=400)

        # Créer la vente
        client_id = donnees.get("client_id")
        client = Client.objects.get(pk=client_id) if client_id else None
        session = SessionCaisse.objects.filter(
            caissier=request.user, statut="ouverte"
        ).first()

        vente = Vente.objects.create(
            client=client,
            vendeur=request.user,
            session_caisse=session,
            mode_paiement=donnees.get("mode_paiement", "especes"),
            remise_pourcentage=donnees.get("remise", 0),
            montant_paye=donnees.get("montant_paye", 0),
            notes=donnees.get("notes", ""),
        )

        # Créer les lignes
        for ligne_data in lignes:
            medicament = Medicament.objects.get(pk=ligne_data["medicament_id"])
            lot = (
                Lot.objects.get(pk=ligne_data["lot_id"])
                if ligne_data.get("lot_id")
                else None
            )
            quantite = int(ligne_data["quantite"])

            # Vérifier la disponibilité
            if lot and lot.quantite_disponible < quantite:
                vente.delete()
                return JsonResponse(
                    {
                        "erreur": f"Stock insuffisant pour {medicament.denomination}. Disponible: {lot.quantite_disponible}"
                    },
                    status=400,
                )

            ligne = LigneVente.objects.create(
                vente=vente,
                medicament=medicament,
                lot=lot,
                quantite=quantite,
                prix_unitaire_ht=medicament.prix_vente,
                taux_tva=medicament.taux_tva,
            )

            # Décrémenter le stock
            if lot:
                qte_avant = lot.quantite_disponible
                lot.quantite_disponible -= quantite
                lot.save()

                MouvementStock.objects.create(
                    lot=lot,
                    type_mouvement="sortie_vente",
                    quantite=quantite,
                    quantite_avant=qte_avant,
                    quantite_apres=lot.quantite_disponible,
                    prix_unitaire=medicament.prix_vente,
                    reference=vente.numero,
                    utilisateur=request.user,
                    vente=vente,
                )

        # Calculer les totaux
        vente.calculer_totaux()
        vente.monnaie_rendue = max(
            0, float(vente.montant_paye) - float(vente.montant_total)
        )
        vente.statut = "validee"
        vente.save()

        # Mettre à jour la session caisse
        if session:
            session.total_ventes += vente.montant_total
            session.nombre_transactions += 1
            if vente.mode_paiement == "especes":
                session.total_ventes_especes += vente.montant_total
            elif vente.mode_paiement == "carte":
                session.total_ventes_carte += vente.montant_total
            elif vente.mode_paiement == "mobile_money":
                session.total_ventes_mobile += vente.montant_total
            session.save()

            # Transaction caisse
            TransactionCaisse.objects.create(
                session=session,
                vente=vente,
                type_transaction="entree_vente",
                montant=vente.montant_total,
                mode_paiement=vente.mode_paiement,
                reference=vente.numero,
                operateur=request.user,
            )

        # Journal
        JournalActivite.objects.create(
            utilisateur=request.user,
            type_action="vente",
            module="Ventes",
            description=f"Vente {vente.numero} - {vente.montant_total} HTG",
            objet_type="Vente",
            objet_id=vente.pk,
        )

        return JsonResponse(
            {
                "succes": True,
                "vente_id": vente.pk,
                "numero": vente.numero,
                "montant_total": float(vente.montant_total),
                "monnaie_rendue": float(vente.monnaie_rendue),
            }
        )

    except Exception as e:
        return JsonResponse({"erreur": str(e)}, status=500)


@login_required
def liste_ventes(request):
    """Liste des ventes."""
    ventes = Vente.objects.select_related("client", "vendeur").order_by("-date_vente")

    q = request.GET.get("q", "")
    statut = request.GET.get("statut", "")
    date_debut = request.GET.get("date_debut", "")
    date_fin = request.GET.get("date_fin", "")
    mode_paiement = request.GET.get("mode_paiement", "")

    if q:
        ventes = ventes.filter(
            Q(numero__icontains=q)
            | Q(client__nom__icontains=q)
            | Q(client__prenom__icontains=q)
        )
    if statut:
        ventes = ventes.filter(statut=statut)
    if date_debut:
        ventes = ventes.filter(date_vente__date__gte=date_debut)
    if date_fin:
        ventes = ventes.filter(date_vente__date__lte=date_fin)
    if mode_paiement:
        ventes = ventes.filter(mode_paiement=mode_paiement)

    # Totaux
    totaux = ventes.filter(statut="validee").aggregate(
        total_ca=Sum("montant_total"), nb_ventes=Count("id")
    )

    paginator = Paginator(ventes, 25)
    page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "ventes/liste.html",
        {
            "ventes": page,
            "totaux": totaux,
            "q": q,
            "statut": statut,
            "statuts": Vente.STATUTS,
            "modes_paiement": Vente.MODES_PAIEMENT,
            "date_debut": date_debut,
            "date_fin": date_fin,
        },
    )


@login_required
def detail_vente(request, pk):
    """Détail d'une vente."""
    vente = get_object_or_404(
        Vente.objects.select_related("client", "vendeur", "session_caisse"), pk=pk
    )
    lignes = vente.lignes.select_related("medicament", "lot")
    return render(request, "ventes/detail.html", {"vente": vente, "lignes": lignes})


@login_required
def recu_vente(request, pk):
    """Impression du reçu d'une vente."""
    vente = get_object_or_404(Vente, pk=pk)
    lignes = vente.lignes.select_related("medicament")
    vente.imprimee = True
    vente.save(update_fields=["imprimee"])
    from applications.parametres.models import ConfigurationPharmacie

    config = ConfigurationPharmacie.obtenir_configuration()
    return render(
        request,
        "ventes/recu.html",
        {
            "vente": vente,
            "lignes": lignes,
            "config": config,
            "imprimer": True,
        },
    )


@login_required
@permission_requise("peut_annuler_ventes")
def annuler_vente(request, pk):
    """Annuler une vente."""
    vente = get_object_or_404(Vente, pk=pk)

    if request.method == "POST":
        motif = request.POST.get("motif", "")
        if vente.statut not in ["validee"]:
            messages.error(request, "Cette vente ne peut pas être annulée.")
            return redirect("ventes:detail", pk=pk)

        # Réintégrer le stock
        for ligne in vente.lignes.filter(lot__isnull=False):
            lot = ligne.lot
            qte_avant = lot.quantite_disponible
            lot.quantite_disponible += ligne.quantite
            lot.save()

            MouvementStock.objects.create(
                lot=lot,
                type_mouvement="entree_retour",
                quantite=ligne.quantite,
                quantite_avant=qte_avant,
                quantite_apres=lot.quantite_disponible,
                prix_unitaire=ligne.prix_unitaire_ht,
                reference=f"ANNULATION {vente.numero}",
                motif=motif,
                utilisateur=request.user,
                vente=vente,
            )

        vente.statut = "annulee"
        vente.motif_annulation = motif
        vente.save()

        JournalActivite.objects.create(
            utilisateur=request.user,
            type_action="modification",
            module="Ventes",
            description=f"Annulation vente {vente.numero}. Motif: {motif}",
            objet_type="Vente",
            objet_id=vente.pk,
        )

        messages.success(request, f"Vente {vente.numero} annulée avec succès.")
        return redirect("ventes:liste")

    return render(request, "ventes/annulation.html", {"vente": vente})


from django.db.models import Count
