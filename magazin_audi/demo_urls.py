from django.urls import path
from . import views

app_name = "magazin_audi"
urlpatterns = [
    path('', views.index, name='index'),
    path('despre/', views.despre, name='despre'),
    path('produse/', views.produse, name='produse'),
    path('cos_virtual/', views.cos_virtual, name='cos_virtual'),
    path('configurator/', views.produse, name='configurator'),
    path('oferte/', views.oferte, name='oferte'),
    path('produs/<int:id>/', views.produs_detaliu, name='produs_detaliu'),
    path('categorie/<str:caroserie>/', views.produse, name='categorie'),
]
