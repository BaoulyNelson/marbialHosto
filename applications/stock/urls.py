from django.urls import path
from . import views

app_name = "stock"
urlpatterns = [
    path("", views.tableau_stock, name="tableau"),
    path("lots/", views.liste_lots, name="lots"),
    path("lots/ajouter/", views.ajouter_lot, name="ajouter_lot"),
    path("mouvements/", views.mouvements_stock, name="mouvements"),
    path("alertes/", views.alertes_stock, name="alertes"),
    path("alertes/<int:pk>/resoudre/", views.resoudre_alerte, name="resoudre_alerte"),
    path("inventaires/", views.inventaire_liste, name="inventaires"),
    path("inventaires/nouveau/", views.nouvel_inventaire, name="nouvel_inventaire"),
    path("inventaires/<int:pk>/", views.inventaire_detail, name="inventaire_detail"),
]
