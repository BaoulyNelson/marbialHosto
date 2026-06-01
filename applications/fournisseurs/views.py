"""Vues fournisseurs - Pharmacie Pro"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Fournisseur
from applications.accounts.decorateurs import permission_requise


@login_required
def liste_fournisseurs(request):
    fournisseurs = Fournisseur.objects.filter(actif=True)
    q = request.GET.get("q", "")
    if q:
        fournisseurs = fournisseurs.filter(
            Q(nom__icontains=q) | Q(code__icontains=q) | Q(telephone__icontains=q)
        )
    paginator = Paginator(fournisseurs.order_by("nom"), 20)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "fournisseurs/liste.html", {"fournisseurs": page, "q": q})


@login_required
def detail_fournisseur(request, pk):
    fournisseur = get_object_or_404(Fournisseur, pk=pk)
    commandes = fournisseur.commandes.order_by("-date_commande")[:10]
    return render(
        request,
        "fournisseurs/detail.html",
        {"fournisseur": fournisseur, "commandes": commandes},
    )


@login_required
@permission_requise("peut_gerer_fournisseurs")
def creer_fournisseur(request):
    from .formulaires import FormulaireFournisseur

    if request.method == "POST":
        f = FormulaireFournisseur(request.POST)
        if f.is_valid():
            four = f.save()
            messages.success(request, f"Fournisseur {four.nom} créé.")
            return redirect("fournisseurs:detail", pk=four.pk)
    else:
        f = FormulaireFournisseur()
    return render(
        request,
        "fournisseurs/formulaire.html",
        {"formulaire": f, "titre": "Nouveau fournisseur"},
    )


@login_required
@permission_requise("peut_gerer_fournisseurs")
def modifier_fournisseur(request, pk):
    from .formulaires import FormulaireFournisseur

    four = get_object_or_404(Fournisseur, pk=pk)
    if request.method == "POST":
        f = FormulaireFournisseur(request.POST, instance=four)
        if f.is_valid():
            f.save()
            messages.success(request, "Fournisseur modifié.")
            return redirect("fournisseurs:detail", pk=pk)
    else:
        f = FormulaireFournisseur(instance=four)
    return render(
        request,
        "fournisseurs/formulaire.html",
        {"formulaire": f, "titre": "Modifier fournisseur", "fournisseur": four},
    )
