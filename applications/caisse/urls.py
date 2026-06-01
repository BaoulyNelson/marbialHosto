from django.urls import path
from . import views

app_name = "caisse"
urlpatterns = [
    path("", views.tableau_caisse, name="tableau"),
    path("ouvrir/", views.ouvrir_session, name="ouvrir"),
    path("fermer/<int:pk>/", views.fermer_session, name="fermer"),
    path("sessions/", views.historique_sessions, name="sessions"),
    path("sessions/<int:pk>/", views.detail_session, name="detail_session"),
]
