"""Vues des clients - Pharmacie Pro"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from .models import Client, Ordonnance, LigneOrdonnance
from applications.accounts.decorateurs import permission_requise


@login_required
def liste_clients(request):
    clients = Client.objects.filter(actif=True)
    q = request.GET.get("q", "")
    if q:
        clients = clients.filter(
            Q(nom__icontains=q)
            | Q(prenom__icontains=q)
            | Q(telephone__icontains=q)
            | Q(code__icontains=q)
        )
    paginator = Paginator(clients.order_by("nom", "prenom"), 25)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "clients/liste.html", {"clients": page, "q": q})


@login_required
def detail_client(request, pk):
    client = get_object_or_404(Client, pk=pk)
    from applications.ventes.models import Vente

    ventes = Vente.objects.filter(client=client, statut="validee").order_by(
        "-date_vente"
    )[:10]
    ordonnances = client.ordonnances.order_by("-date_prescription")[:5]
    return render(
        request,
        "clients/detail.html",
        {"client": client, "ventes": ventes, "ordonnances": ordonnances},
    )


@login_required
@permission_requise("peut_gerer_clients")
def creer_client(request):
    from .formulaires import FormulaireClient

    if request.method == "POST":
        f = FormulaireClient(request.POST)
        if f.is_valid():
            client = f.save()
            messages.success(request, f"Client {client.nom_complet} créé.")
            return redirect("clients:detail", pk=client.pk)
    else:
        f = FormulaireClient()
    return render(
        request,
        "clients/formulaire.html",
        {"formulaire": f, "titre": "Nouveau client", "bouton": "Enregistrer"},
    )


@login_required
@permission_requise("peut_gerer_clients")
def modifier_client(request, pk):
    from .formulaires import FormulaireClient

    client = get_object_or_404(Client, pk=pk)
    if request.method == "POST":
        f = FormulaireClient(request.POST, instance=client)
        if f.is_valid():
            f.save()
            messages.success(request, "Client modifié.")
            return redirect("clients:detail", pk=pk)
    else:
        f = FormulaireClient(instance=client)
    return render(
        request,
        "clients/formulaire.html",
        {
            "formulaire": f,
            "titre": "Modifier client",
            "client": client,
            "bouton": "Enregistrer",
        },
    )


@login_required
def liste_ordonnances(request):
    ordonnances = Ordonnance.objects.select_related("client").order_by(
        "-date_prescription"
    )
    q = request.GET.get("q", "")
    if q:
        ordonnances = ordonnances.filter(
            Q(numero__icontains=q)
            | Q(client__nom__icontains=q)
            | Q(medecin__icontains=q)
        )
    paginator = Paginator(ordonnances, 20)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "clients/ordonnances.html", {"ordonnances": page, "q": q})


@login_required
def creer_ordonnance(request):
    from .formulaires import FormulaireOrdonnance

    if request.method == "POST":
        f = FormulaireOrdonnance(request.POST, request.FILES)
        if f.is_valid():
            ord_ = f.save()
            messages.success(request, f"Ordonnance {ord_.numero} enregistrée.")
            return redirect("clients:detail_ordonnance", pk=ord_.pk)
    else:
        f = FormulaireOrdonnance(initial={"client": request.GET.get("client")})
    return render(
        request,
        "clients/formulaire_ordonnance.html",
        {"formulaire": f, "titre": "Nouvelle ordonnance"},
    )


@login_required
def detail_ordonnance(request, pk):
    ordonnance = get_object_or_404(Ordonnance.objects.select_related("client"), pk=pk)
    lignes = ordonnance.lignes.select_related("medicament")
    return render(
        request,
        "clients/detail_ordonnance.html",
        {"ordonnance": ordonnance, "lignes": lignes},
    )
