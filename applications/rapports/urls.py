from django.urls import path
from . import views

app_name = "rapports"
urlpatterns = [
    path("", views.tableau_rapports, name="tableau"),
    path("ventes/", views.rapport_ventes, name="ventes"),
    path("stock/", views.rapport_stock, name="stock"),
    path("achats/", views.rapport_achats, name="achats"),
    path("export/ventes/", views.export_ventes_excel, name="export_ventes"),
    path("export/stock/", views.export_stock_excel, name="export_stock"),
]
