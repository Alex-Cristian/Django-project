from django.contrib import admin # type: ignore
from .models import Model, Versiune, Optiune, Configuratie, Oferta, Categorie



@admin.register(Model)
class ModelAdmin(admin.ModelAdmin):
    search_fields = ("nume", "caroserie")
    list_display = ("nume", "caroserie", "categorie", "an_start", "an_sfarsit")
    list_filter = ("categorie", "caroserie")

@admin.register(Versiune)
class VersiuneAdmin(admin.ModelAdmin):
    list_display  = ("nume", "model", "motor", "transmisie", "tractiune", "pret_baza")
    search_fields = ("nume", "motor", "model__nume")
    ordering      = ("-pret_baza",)

@admin.register(Configuratie)
class ConfiguratieAdmin(admin.ModelAdmin):
    search_fields = ("versiune__nume", "versiune__model__nume", "culoare", "interior", "imagine_nume")
    list_filter   = ("status", "este_stoc", "versiune")
    list_per_page = 5
    fieldsets = (
        ("Informații principale", {
            "fields": ("versiune", "culoare", "interior", "jante", "pret_total", "imagine_nume")
        }),
        ("Detalii opționale", {
            "fields": ("status", "este_stoc", "optiuni"),
            "classes": ("collapse",),
        }),
    )

@admin.register(Optiune)
class OptiuneAdmin(admin.ModelAdmin):
    search_fields = ("nume", "categorie")

@admin.register(Oferta)
class OfertaAdmin(admin.ModelAdmin):
    search_fields = ("optiune__nume", "conditii_reducere")
    
@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ("nume", "culoare", "icon_fa")
    search_fields = ("nume",)

admin.site.site_header = "Dealership Audi – Panou administrare"
admin.site.site_title  = "Admin Dealership Audi"
admin.site.index_title = "Administrare modele, versiuni, configurații și oferte"

# Register your models here.
