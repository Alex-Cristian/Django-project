from django.db import models # type: ignore
import uuid


class Categorie(models.Model):
    nume = models.CharField(max_length=50, unique=True)   
    culoare = models.CharField(max_length=20, blank=True, null=True)  
    icon_fa = models.CharField(max_length=60, blank=True, null=True)  
    imagine = models.ImageField(upload_to="categorii/", blank=True, null=True)

    def __str__(self):
        return self.nume

class Model(models.Model):
    nume = models.CharField(max_length=50, unique=True)
    caroserie = models.CharField(max_length=30, null=True, blank=True)
    an_start = models.SmallIntegerField(default=2016)
    an_sfarsit = models.SmallIntegerField(null=True, blank=True)
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True, related_name="modele")
    
    def __str__(self):
        return self.nume
    
    
class Versiune(models.Model):
    TRACTIUNE_CHOICES = [
        ('fata', 'Față'),
        ('spate', 'Spate'),
        ('quattro', 'Quattro'),
    ]
    
    model = models.ForeignKey(Model, on_delete=models.CASCADE)
    nume = models.CharField(max_length=50)
    motor = models.CharField(max_length=50)
    transmisie = models.CharField(max_length=50)
    tractiune = models.CharField(max_length=10, choices=TRACTIUNE_CHOICES)
    pret_baza = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.model.nume} - {self.nume}"
    

class Optiune(models.Model):
    CATEGORIE_CHOICES = [
        ('interior', 'Interior'),
        ('exterior', 'Exterior'),
        ('tehnologie', 'Tehnologie'),
    ]

    cod = models.CharField(max_length=20, unique=True)
    nume = models.CharField(max_length=50)
    categorie = models.CharField(max_length=20, choices=CATEGORIE_CHOICES)
    pret = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    activa = models.BooleanField(default=True)

    def __str__(self):
        return self.nume
    
    
    
    
class Configuratie(models.Model):
    versiune = models.ForeignKey(Versiune, on_delete=models.CASCADE, related_name='configuratii')

    culoare = models.CharField(max_length=30)
    interior = models.CharField(max_length=30, null=True, blank=True)
    jante = models.CharField(max_length=30)

    optiuni = models.ManyToManyField(Optiune, blank=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ('activ', 'Activă'),
            ('arhivata', 'Arhivată'),
            ('in_lucru', 'În lucru')
        ],
        default='activ'
    )

    cantitate = models.PositiveIntegerField(default=0)
    pret_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    este_stoc = models.BooleanField(default=True)
    data_creare = models.DateTimeField(auto_now_add=True)
    imagine_nume = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.versiune.model.nume} {self.versiune.nume} - {self.culoare} ({self.cantitate} în stoc)"

    
class Oferta(models.Model):
    optiune = models.ForeignKey(Optiune, on_delete=models.CASCADE)
    observatii = models.CharField(max_length=200, blank=True)
    procent_reducere = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    conditii_reducere = models.CharField(max_length=100, null=True, blank=True)
    pret_final = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    data_adaugare = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Ofertă {self.optiune.nume} - {self.procent_reducere}%"
    
class Utilizator(models.Model):
    SEX_CHOICES = (
        ("M", "Masculin"),
        ("F", "Feminin"),
        ("N", "Neprecizat"),
    )

    username = models.CharField(max_length=50, unique=True)
    nume = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    parola = models.CharField(max_length=128)
    telefon = models.CharField(max_length=20)
    judet = models.CharField(max_length=60)
    oras = models.CharField(max_length=80)
    strada = models.CharField(max_length=160)
    sex = models.CharField(max_length=1, choices=SEX_CHOICES, default="N")
    data_inregistrare = models.DateTimeField(auto_now_add=True)
    tara = models.CharField(max_length=60, blank=True, null=True)
    cod_postal = models.CharField(max_length=10, blank=True, null=True)
    varsta = models.PositiveIntegerField(blank=True, null=True)
    ocupatie = models.CharField(max_length=100, blank=True, null=True)
    descriere = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.email})"

# Create your models here.
