import os, sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dealership_audi.settings')

import django
django.setup()

from decimal import Decimal
from typing import Dict, List


class DataSeeder:

    MODELE: List[Dict] = [
        {"nume": "A1", "caroserie": "Hatchback", "an_start": 2018},
        {"nume": "A3", "caroserie": "Hatchback", "an_start": 2019},
        {"nume": "A4", "caroserie": "Sedan",     "an_start": 2016},
        {"nume": "A6", "caroserie": "Sedan",     "an_start": 2018},
        {"nume": "Q3", "caroserie": "SUV",       "an_start": 2017},
        {"nume": "Q5", "caroserie": "SUV",       "an_start": 2019},
        {"nume": "Q8", "caroserie": "SUV",       "an_start": 2020},
    ]

    VERSIUNI: List[Dict] = [
        {"model": "A1", "nume": "Urban",     "motor": "1.0 TFSI",     "transmisie": "Manuală",  "tractiune": "fata",    "pret_baza": Decimal("20000")},
        {"model": "A3", "nume": "Sportback", "motor": "1.5 TFSI",     "transmisie": "S tronic", "tractiune": "fata",    "pret_baza": Decimal("28000")},
        {"model": "A4", "nume": "S line",    "motor": "2.0 TDI 190", "transmisie": "S tronic", "tractiune": "quattro", "pret_baza": Decimal("35000")},
        {"model": "A6", "nume": "Business",  "motor": "2.0 TDI 204", "transmisie": "S tronic", "tractiune": "fata",    "pret_baza": Decimal("47000")},
        {"model": "Q3", "nume": "Sport",     "motor": "1.5 TFSI",     "transmisie": "S tronic", "tractiune": "fata",    "pret_baza": Decimal("32000")},
        {"model": "Q5", "nume": "Advanced",  "motor": "2.0 TFSI",     "transmisie": "S tronic", "tractiune": "quattro", "pret_baza": Decimal("52000")},
        {"model": "Q8", "nume": "e-tron",    "motor": "Electric",    "transmisie": "Automată", "tractiune": "quattro", "pret_baza": Decimal("75000")},
        {"model": "A4", "nume": "Avant",     "motor": "2.0 TDI 163", "transmisie": "Manuală",  "tractiune": "fata",    "pret_baza": Decimal("31000")},
    ]

    CONFIGURATII: List[Dict] = [
        {"versiune": ("A1", "Urban"),      "culoare": "Alb Ibis",         "interior": "Stofă",     "jante": '16"', "status": "activ",    "pret_total": Decimal("21000"), "este_stoc": True},
        {"versiune": ("A3", "Sportback"),  "culoare": "Alb Glacier",      "interior": "Piele",     "jante": '17"', "status": "activ",    "pret_total": Decimal("29500"), "este_stoc": True},
        {"versiune": ("A3", "Sportback"),  "culoare": "Roșu Tango",       "interior": "Stofă",     "jante": '18"', "status": "activ",    "pret_total": Decimal("30000"), "este_stoc": True},
        {"versiune": ("A4", "S line"),     "culoare": "Gri Daytona",      "interior": "Alcantara", "jante": '19"', "status": "in_lucru", "pret_total": Decimal("36200"), "este_stoc": True},
        {"versiune": ("A4", "Avant"),      "culoare": "Negru Mythos",     "interior": "Piele",     "jante": '18"', "status": "activ",    "pret_total": Decimal("32500"), "este_stoc": True},
        {"versiune": ("A6", "Business"),   "culoare": "Argintiu Floret",  "interior": "Stofă",     "jante": '18"', "status": "activ",    "pret_total": Decimal("48000"), "este_stoc": False},
        {"versiune": ("A6", "Business"),   "culoare": "Negru Mythos",     "interior": "Piele",     "jante": '19"', "status": "activ",    "pret_total": Decimal("49000"), "este_stoc": True},
        {"versiune": ("Q3", "Sport"),      "culoare": "Albastru Turbo",   "interior": "Stofă",     "jante": '19"', "status": "activ",    "pret_total": Decimal("33500"), "este_stoc": True},
        {"versiune": ("Q3", "Sport"),      "culoare": "Negru Mythos",     "interior": "Piele",     "jante": '20"', "status": "in_lucru", "pret_total": Decimal("34800"), "este_stoc": True},
        {"versiune": ("Q5", "Advanced"),   "culoare": "Albastru Navarra", "interior": "Stofă",     "jante": '20"', "status": "arhivata", "pret_total": Decimal("53900"), "este_stoc": True},
        {"versiune": ("Q5", "Advanced"),   "culoare": "Gri Manhattan",    "interior": "Piele",     "jante": '21"', "status": "activ",    "pret_total": Decimal("55000"), "este_stoc": True},
        {"versiune": ("Q8", "e-tron"),     "culoare": "Gri Quantum",      "interior": "Piele",     "jante": '21"', "status": "activ",    "pret_total": Decimal("78500"), "este_stoc": True},
        {"versiune": ("Q8", "e-tron"),     "culoare": "Negru Mythos",     "interior": "Piele",     "jante": '22"', "status": "activ",    "pret_total": Decimal("79000"), "este_stoc": True},
        {"versiune": ("Q8", "e-tron"),     "culoare": "Alb Ibis",         "interior": "Alcantara", "jante": '22"', "status": "activ",    "pret_total": Decimal("79500"), "este_stoc": True},
    ]

    OPTIUNI: List[Dict] = [
        {"cod": "PK-TECH",  "nume": "Pachet Tehnologie", "categorie": "tehnologie", "pret": Decimal("1800"), "activa": True},
        {"cod": "JANTE-19", "nume": "Jante 19\"",        "categorie": "exterior",   "pret": Decimal("1200"), "activa": True},
        {"cod": "SUNROOF",  "nume": "Trapa panoramică",  "categorie": "exterior",   "pret": Decimal("1500"), "activa": True},
        {"cod": "LED-MTX",  "nume": "Faruri Matrix LED", "categorie": "tehnologie", "pret": Decimal("2000"), "activa": True},
        {"cod": "INT-S",    "nume": "Interior sport",    "categorie": "interior",   "pret": Decimal("900"),  "activa": True},
        {"cod": "HUD-DSP",  "nume": "Head-Up Display",   "categorie": "tehnologie", "pret": Decimal("1700"), "activa": True},
        {"cod": "AUDIO-B&O","nume": "Bang & Olufsen",    "categorie": "audio",      "pret": Decimal("2300"), "activa": True},
        {"cod": "AMBI-LGT", "nume": "Lumini ambientale", "categorie": "interior",   "pret": Decimal("700"),  "activa": True},
    ]

    OFERTE: List[Dict] = [
        {"optiune": "PK-TECH",  "procent_reducere": Decimal("10.00")},
        {"optiune": "JANTE-19", "procent_reducere": Decimal("15.00")},
        {"optiune": "SUNROOF",  "procent_reducere": Decimal("5.00")},
        {"optiune": "LED-MTX",  "procent_reducere": Decimal("12.50")},
        {"optiune": "INT-S",    "procent_reducere": Decimal("20.00")},
        {"optiune": "HUD-DSP",  "procent_reducere": Decimal("7.50")},
        {"optiune": "AUDIO-B&O","procent_reducere": Decimal("10.00")},
        {"optiune": "AMBI-LGT", "procent_reducere": Decimal("5.00")},
    ]
    
    


