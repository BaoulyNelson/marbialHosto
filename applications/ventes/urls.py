from django.urls import path
from . import views

app_name = "ventes"
urlpatterns = [
    path("", views.liste_ventes, name="liste"),
    path("pos/", views.point_de_vente, name="pos"),
    path("creer/", views.creer_vente, name="creer"),
    path("<int:pk>/", views.detail_vente, name="detail"),
    path("<int:pk>/recu/", views.recu_vente, name="recu"),
    path("<int:pk>/annuler/", views.annuler_vente, name="annuler"),
    path(
        "api/rechercher-medicament/",
        views.rechercher_medicament,
        name="rechercher_medicament",
    ),
]
