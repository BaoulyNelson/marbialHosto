from django.urls import path
from applications.accounts import views

app_name = "employes"
urlpatterns = [
    path("", views.liste_utilisateurs_view, name="liste"),
    path("ajouter/", views.creer_utilisateur_view, name="creer"),
]
