from django.urls import path
from . import views

app_name = "achats"
urlpatterns = [
    path("", views.liste_commandes, name="liste"),
    path("creer/", views.creer_commande, name="creer"),
    path("<int:pk>/", views.detail_commande, name="detail"),
    path("<int:pk>/receptionner/", views.receptionner_commande, name="receptionner"),
]
