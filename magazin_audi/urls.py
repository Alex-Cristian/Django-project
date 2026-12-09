from django.urls import path # type: ignore
from . import views

app_name = "magazin_audi"

urlpatterns = [
    path("", views.index, name="index"),
    path("info/", views.info, name="info"),
    path("log/", views.log, name="log"),
    path("exemplu/", views.afis_template, name="exemplu"),
    path("contact/", views.contact, name="contact"),
    path("despre/", views.despre, name="despre"),
    path("produse/", views.produse, name="produse"),
    path("cos_virtual/", views.cos_virtual, name="cos_virtual"),
    path("configurator/", views.produse, name="configurator"),
    path("oferte/", views.oferte, name="oferte"),
    path("produs/<int:id>/", views.produs_detaliu, name="produs_detaliu"),
    path("categorie/<str:caroserie>/", views.produse, name="categorie"),
    path("oferte/adauga/", views.oferta_create, name="oferta_create"),
    path("inregistrare/", views.inregistrare, name="inregistrare"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("utilizator/", views.utilizator_view, name="utilizator"),
    path("schimbare-parola/", views.schimbare_parola, name="schimbare_parola"),
]
