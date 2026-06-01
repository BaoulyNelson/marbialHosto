from django.urls import path
from . import views

app_name = "parametres"
urlpatterns = [
    path("", views.configuration, name="configuration"),
    path("sauvegarder/", views.sauvegarder_configuration, name="sauvegarder"),
]
