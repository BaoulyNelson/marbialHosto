"""Vues des rapports - Pharmacie Pro"""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
from applications.accounts.decorateurs import permission_requise


@login_required
@permission_requise("peut_voir_rapports")
def tableau_rapports(request):
    return render(request, "rapports/tableau.html")


@login_required
@permission_requise("peut_voir_rapports")
def rapport_ventes(request):
    from applications.ventes.models import Vente, LigneVente

    today = timezone.now().date()
    debut = request.GET.get("date_debut", str(today.replace(day=1)))
    fin = request.GET.get("date_fin", str(today))
    ventes = Vente.objects.filter(
        statut="validee", date_vente__date__gte=debut, date_vente__date__lte=fin
    )
    totaux = ventes.aggregate(
        ca_total=Sum("montant_total"),
        nb_ventes=Count("id"),
        remises=Sum("remise_montant"),
    )
    par_mode = (
        ventes.values("mode_paiement")
        .annotate(total=Sum("montant_total"), nb=Count("id"))
        .order_by("-total")
    )
    top_produits = (
        LigneVente.objects.filter(
            vente__statut="validee",
            vente__date_vente__date__gte=debut,
            vente__date_vente__date__lte=fin,
        )
        .values("medicament__denomination")
        .annotate(qte=Sum("quantite"), ca=Sum("montant_total"))
        .order_by("-ca")[:10]
    )
    return render(
        request,
        "rapports/ventes.html",
        {
            "ventes": ventes[:50],
            "totaux": totaux,
            "par_mode": par_mode,
            "top_produits": top_produits,
            "date_debut": debut,
            "date_fin": fin,
        },
    )


@login_required
@permission_requise("peut_voir_rapports")
def rapport_stock(request):
    from applications.stock.models import Lot
    from applications.medicaments.models import Medicament

    today = timezone.now().date()
    medicaments = Medicament.objects.filter(actif=True).select_related("categorie")
    donnees = []
    for med in medicaments:
        stock = med.stock_actuel
        donnees.append(
            {
                "medicament": med,
                "stock": stock,
                "statut": (
                    "rupture"
                    if stock == 0
                    else ("faible" if stock <= med.seuil_alerte else "ok")
                ),
                "valeur": stock * med.prix_vente,
            }
        )
    lots_expiration = (
        Lot.objects.filter(
            actif=True,
            quantite_disponible__gt=0,
            date_expiration__lt=today + timedelta(days=90),
        )
        .select_related("medicament")
        .order_by("date_expiration")
    )
    return render(
        request,
        "rapports/stock.html",
        {
            "donnees": donnees,
            "lots_expiration": lots_expiration,
            "total_refs": len(donnees),
            "total_ruptures": sum(1 for d in donnees if d["statut"] == "rupture"),
        },
    )


@login_required
@permission_requise("peut_voir_rapports")
def rapport_achats(request):
    from applications.achats.models import CommandeAchat

    today = timezone.now().date()
    debut = request.GET.get("date_debut", str(today.replace(day=1)))
    fin = request.GET.get("date_fin", str(today))
    commandes = CommandeAchat.objects.filter(
        date_commande__gte=debut, date_commande__lte=fin
    ).select_related("fournisseur")
    totaux = commandes.aggregate(total=Sum("montant_total"), nb=Count("id"))
    return render(
        request,
        "rapports/achats.html",
        {
            "commandes": commandes,
            "totaux": totaux,
            "date_debut": debut,
            "date_fin": fin,
        },
    )


@login_required
@permission_requise("peut_voir_rapports")
def export_ventes_excel(request):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from applications.ventes.models import Vente

    today = timezone.now().date()
    debut = request.GET.get("date_debut", str(today.replace(day=1)))
    fin = request.GET.get("date_fin", str(today))
    ventes = Vente.objects.filter(
        statut="validee", date_vente__date__gte=debut, date_vente__date__lte=fin
    ).select_related("client", "vendeur")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Ventes"

    en_tetes = [
        "N° Vente",
        "Date",
        "Client",
        "Vendeur",
        "Mode Paiement",
        "Montant HT",
        "TVA",
        "Remise",
        "Total HTG",
    ]
    for col, en_tete in enumerate(en_tetes, 1):
        cell = ws.cell(row=1, column=col, value=en_tete)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="1a7f64", end_color="1a7f64", fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center")

    for row, vente in enumerate(ventes, 2):
        ws.cell(row=row, column=1, value=vente.numero)
        ws.cell(row=row, column=2, value=vente.date_vente.strftime("%d/%m/%Y %H:%M"))
        ws.cell(
            row=row,
            column=3,
            value=vente.client.nom_complet if vente.client else "Client comptoir",
        )
        ws.cell(
            row=row, column=4, value=vente.vendeur.nom_complet if vente.vendeur else ""
        )
        ws.cell(row=row, column=5, value=vente.get_mode_paiement_display())
        ws.cell(row=row, column=6, value=float(vente.montant_ht))
        ws.cell(row=row, column=7, value=float(vente.montant_tva))
        ws.cell(row=row, column=8, value=float(vente.remise_montant))
        ws.cell(row=row, column=9, value=float(vente.montant_total))

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = (
        f'attachment; filename="ventes_{debut}_{fin}.xlsx"'
    )
    wb.save(response)
    return response


@login_required
@permission_requise("peut_voir_rapports")
def export_stock_excel(request):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from applications.medicaments.models import Medicament

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Stock"
    en_tetes = [
        "Code",
        "Denomination",
        "Categorie",
        "Forme",
        "Stock",
        "Prix Achat",
        "Prix Vente",
        "Valeur Stock",
        "Statut",
    ]
    for col, en_tete in enumerate(en_tetes, 1):
        cell = ws.cell(row=1, column=col, value=en_tete)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="1a7f64", end_color="1a7f64", fill_type="solid"
        )

    for row, med in enumerate(
        Medicament.objects.filter(actif=True).select_related("categorie", "forme"), 2
    ):
        stock = med.stock_actuel
        statut = (
            "Rupture"
            if stock == 0
            else ("Faible" if stock <= med.seuil_alerte else "OK")
        )
        ws.cell(row=row, column=1, value=med.code)
        ws.cell(row=row, column=2, value=med.denomination)
        ws.cell(row=row, column=3, value=med.categorie.nom if med.categorie else "")
        ws.cell(row=row, column=4, value=med.forme.nom if med.forme else "")
        ws.cell(row=row, column=5, value=stock)
        ws.cell(row=row, column=6, value=float(med.prix_achat))
        ws.cell(row=row, column=7, value=float(med.prix_vente))
        ws.cell(row=row, column=8, value=float(stock * med.prix_vente))
        ws.cell(row=row, column=9, value=statut)

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="stock.xlsx"'
    wb.save(response)
    return response
