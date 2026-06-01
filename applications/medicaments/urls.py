from django.urls import path
from . import views

app_name = "medicaments"
urlpatterns = [
    path("", views.liste_medicaments, name="liste"),
    path("ajouter/", views.creer_medicament, name="creer"),
    path("<int:pk>/", views.detail_medicament, name="detail"),
    path("<int:pk>/modifier/", views.modifier_medicament, name="modifier"),
    path("<int:pk>/supprimer/", views.supprimer_medicament, name="supprimer"),
    path("<int:pk>/api/", views.api_medicament_info, name="api_info"),
    path("categories/", views.liste_categories, name="categories"),
    path("categories/ajouter/", views.creer_categorie, name="creer_categorie"),
    path(
        "categories/<int:pk>/modifier/",
        views.modifier_categorie,
        name="modifier_categorie",
    ),
]
