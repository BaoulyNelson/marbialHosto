from django.urls import path
from . import views

app_name = "clients"
urlpatterns = [
    path("", views.liste_clients, name="liste"),
    path("ajouter/", views.creer_client, name="creer"),
    path("<int:pk>/", views.detail_client, name="detail"),
    path("<int:pk>/modifier/", views.modifier_client, name="modifier"),
    path("ordonnances/", views.liste_ordonnances, name="ordonnances"),
    path("ordonnances/ajouter/", views.creer_ordonnance, name="creer_ordonnance"),
    path("ordonnances/<int:pk>/", views.detail_ordonnance, name="detail_ordonnance"),
]
