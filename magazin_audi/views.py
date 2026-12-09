import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.decorators import permission_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import formats, timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from .forms import ConfiguratorForm, ContactForm, InregistrareForm, LoginForm, OfertaForm, ProdusFilterForm, SchimbareParolaForm
from .models import Categorie, Configuratie, Model as CarModel, Oferta, Utilizator
from .utils import require_login


def afis_data(parametru):
    moment = timezone.localtime()
    if parametru == "zi":
        return formats.date_format(moment, "l, d F Y")
    if parametru == "timp":
        return moment.strftime("%H:%M:%S")
    return formats.date_format(moment, "d F Y, H:i:s")


log_cereri = []

def _get_ip(request):
    return request.META.get("REMOTE_ADDR", "necunoscut")


def info(request):
    
    moment = afis_data(request.GET.get("data"))
    log_cereri.append(f"{moment} - {request.path}")
    return render(request, "magazin_audi/info.html", {"moment": moment})


class Accesare:
    id_curent = 0

    def __init__(self, ip_client, url, data=None):
        Accesare.id_curent += 1
        self.id = Accesare.id_curent
        self.ip_client = ip_client
        self.url = url
        self.data_acces = data or timezone.localtime()

    def lista_parametri(self):
        if '?' not in self.url:
            return []
        query = self.url.split('?', 1)[1]
        return [tuple(p.split('=', 1)) if '=' in p else (p, None)
                for p in query.split('&')]

    def url_complet(self):
        return self.url

    def data(self, format_str=None):
        return self.data_acces.strftime(format_str) if format_str else self.data_acces

    def pagina(self):
        return self.url.split('?', 1)[0]

    

def afis_template(request):
    return render(request,"magazin_audi/simplu.html",
        {
            "param":"valoare parametru",
        }
    )
    


def index(request):
    log_cereri.append(f"{afis_data(None)} - {request.path}")
    categorii = Categorie.objects.annotate(total=Count("modele__versiune__configuratii")).order_by("nume")
    return render(request, "magazin_audi/index.html", {"categorii": categorii})


def log(request):
    log_cereri.append(f"{afis_data(None)} - {request.path}")

    n = request.GET.get("ultimele")
    if n is not None:
        try:
            n = int(n)
        except ValueError:
            return render(request, "magazin_audi/log.html", {
                "mesaj": "Parametrul «ultimele» trebuie să fie un număr întreg.",
                "continut": [],
                "total": len(log_cereri),
                "accesari": ""
            })
    else:
        n = 0

    nr = request.GET.get("accesari")
    if nr is None:
        nr = ""
    contor = 0
    total = len(log_cereri)
    
    id = request.GET.getlist("iduri")
    if id is None:
        id=""
        
    rezultat_id = [
    log_cereri[int(x) - 1]
    for r in id
    for x in r.split(',')
    if x.strip().isdigit() and 0 < int(x) <= len(log_cereri)
    ]
    
    rezultat_id_final = []
    for item in rezultat_id:
        if item not in rezultat_id_final:
            rezultat_id_final.append(item)
            
    nr_log = 0
    nr_info = 0
    nr_index = 0
    
    for i in range(total):
        if "log" in log_cereri[i]:
            nr_log+=1
        elif "info" in log_cereri[i]:
            nr_info+=1
        else:
            nr_index+=1
        
    mx = nr_index
    mx_nume = "index"
    mm_nume = "index"
    mm = nr_index
    if nr_info > mx:
        mx = nr_info
        mx_nume = "info"
    if nr_log > mx:
        mx = nr_log
        mx_nume = "log"
        
    if nr_info < mm:
        mm = nr_info
        mm_nume = "info"
    if nr_log < mm:
        mm = nr_log
        mm_nume = "log"
        
    for i in range(total):
        if "log" in log_cereri[i]:
            contor=contor+1

    nr="Numarul de accesari este " + str(contor)
    
    n = int(n)
    if n > total:
        continut = log_cereri
        mesaj = f"Există doar {total} accesări față de {n} accesări cerute"
    else:
        continut = log_cereri[-n:] if n > 0 else log_cereri
        mesaj = ""
        
    tabel = request.GET.get("tabel")
    if tabel is None:
        tabel=""
        
    detalii=[]
    intrare_tabel = 0
    if tabel == "tot":
        intrare_tabel=3
        for idx, cerere in enumerate(log_cereri, start=1):
            data, url = cerere.split(" - ")
            detalii.append({
                "id": idx,
                "data": data,
                "url": url,
            })
            
    elif tabel == "id,url":
        intrare_tabel=2
        for idx, cerere in enumerate(log_cereri, start=1):
            data, url = cerere.split(" - ")
            detalii.append({
                "id": idx,
                "url": url,
            })

    return render(request, "magazin_audi/log.html", {
        "continut": continut,
        "total": total,
        "n": n,
        "accesari": nr,
        "mesaj": mesaj,
        "rez_id": rezultat_id_final,
        "id": id,
        "maxim": mx_nume,
        "minim": mm_nume,
        "detalii_tabel": detalii,
        "nr_coloane": intrare_tabel,
        "modele": CarModel.objects.values("caroserie").distinct(),
    })
    
def despre(request):
    ctx = {
        "user_ip": _get_ip(request),
        "modele": CarModel.objects.values("caroserie").distinct(),
    }
    return render(request, "magazin_audi/despre.html", ctx)

def produse(request, caroserie=None):
    categorie_obj = get_object_or_404(Categorie, nume=caroserie) if caroserie else None
    qs = Configuratie.objects.select_related("versiune__model__categorie").all()
    configurator = request.resolver_match.url_name == "configurator"
    form_class = ConfiguratorForm if configurator else ProdusFilterForm
    form = form_class(request.GET or None, initial={"caroserie": caroserie or ""})
    if categorie_obj:
        qs = qs.filter(versiune__model__categorie=categorie_obj)
        form.fields["caroserie"].disabled = True
    per_page = 6
    if form.is_valid():
        for field, lookup in (("model", "versiune__model"), ("versiune", "versiune"),
                              ("caroserie", "versiune__model__caroserie"),
                              ("pret_min", "pret_total__gte"), ("pret_max", "pret_total__lte"),
                              ("culoare", "culoare"), ("jante", "jante")):
            value = form.cleaned_data.get(field)
            if value not in (None, ""):
                qs = qs.filter(**{lookup: value})
        per_page = form.cleaned_data.get("nr_elem_pag") or per_page
    sort = request.GET.get("sort", "")
    order = {"a": "pret_total", "d": "-pret_total"}.get(sort, "versiune__model__nume")
    page = Paginator(qs.order_by(order, "pk"), per_page).get_page(request.GET.get("page"))
    return render(request, "magazin_audi/produse.html", {
        "form": form, "page_obj": page, "categorie": categorie_obj, "sort": sort,
        "configurator": configurator,
    })


def produs_detaliu(request, id):
    produs = get_object_or_404(Configuratie.objects.select_related("versiune__model__categorie"), pk=id)
    return render(request, "magazin_audi/produs_detaliu.html", {"produs": produs,
                  "salvat": id in request.session.get("selectie", [])})


def contact(request):
    
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            cleaned = form.cleaned_data
            load = cleaned.copy()
            
            born = cleaned["data_nastere"]
            today = timezone.localdate()
            
            months = (today.year - born.year) * 12 + (today.month - born.month)
            if today.day < born.day:
                months -= 1
                
            yrs = months // 12
            months = months % 12
            
            load["varsta"] = f"{yrs} ani si {months} luni"
            load.pop("data_nastere", None)
            
            msj = cleaned["mesaj"]
            mesaj = msj.replace("\n", " ")
            mesaj = " ".join(mesaj.split())
            load["mesaj"] = mesaj
            
            rezultat = ""
            bool = True
            for ch in mesaj:
                if bool and ch.isalpha():
                    rezultat += ch.upper()
                    bool = False
                else:
                    rezultat += ch
                    
                if ch in "?.!":
                    bool = True
            
            load["mesaj"] = rezultat
            
            tip = cleaned["tip_mesaj"]
            zile = cleaned["zile_asteptare"]

            if tip == "review":
                minim = 4
            else:
                minim = 2  

            load["urgent"] = (zile == minim)
            
            load["user_ip"] = request.META.get("REMOTE_ADDR", "")
            
            load["ora_sosirii"] = afis_data(None)
            load.pop("CNP", None)
            folder = Path(settings.BASE_DIR) / "magazin_audi" / "Mesaje"
            folder.mkdir(exist_ok=True)
            filename = f"{uuid4().hex}{'_urgent' if load['urgent'] else ''}.json"
            path = folder / filename

            with path.open("w") as f:
                json.dump(load, f, indent=4)

            messages.success(request, "Mesajul a fost trimis. Îți răspundem cât putem de repede!")
            return redirect("magazin_audi:contact")
    else:
        form = ContactForm()
    
    ctx = {
        "form": form,
        "user_ip": _get_ip(request),
        "modele": CarModel.objects.values("caroserie").distinct(),
    }
    return render(request, "magazin_audi/contact.html", ctx)

@require_http_methods(["GET", "POST"])
def cos_virtual(request):
    selectie = request.session.get("selectie", [])
    if request.method == "POST":
        try:
            pk = int(request.POST.get("produs", ""))
        except ValueError:
            return HttpResponseBadRequest("Configurație invalidă.")
        get_object_or_404(Configuratie, pk=pk)
        action = request.POST.get("actiune")
        if action == "adauga":
            if pk not in selectie:
                selectie.append(pk)
        elif action == "elimina":
            selectie = [item for item in selectie if item != pk]
        else:
            return HttpResponseBadRequest("Acțiune necunoscută.")
        request.session["selectie"] = selectie
        return redirect("magazin_audi:cos_virtual")
    produse_salvate = Configuratie.objects.select_related("versiune__model").filter(pk__in=selectie).order_by("pk")
    return render(request, "magazin_audi/cos_virtual.html", {"produse": produse_salvate})


def oferte(request):
    qs = Oferta.objects.select_related("optiune").order_by("-procent_reducere", "pk")
    return render(request, "magazin_audi/oferte.html", {"oferte": qs})


@permission_required("magazin_audi.add_oferta", login_url="admin:login")
def oferta_create(request):
    if request.method == "POST":
        form = OfertaForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            
            oferta = form.save(commit=False)
            
            pret_initial = cd["pret_initial"]
            pret_nou = cd["pret_nou"]
            
            oferta.pret_final = pret_nou
            
            procent = (pret_initial-pret_nou) / pret_initial * Decimal("100")
            procent = procent.quantize(Decimal("0.01"), rounding = ROUND_HALF_UP)
            oferta.procent_reducere = procent
            
            oferta.save()
    
            messages.success(request, "Oferta a fost salvată.")
            return redirect("magazin_audi:oferte")
    else:
        form = OfertaForm()
        
    ctx = {
        "form": form,
    }
        
    return render(request, "magazin_audi/oferta_form.html", ctx)



def inregistrare(request):
    if request.method == "POST":
        form = InregistrareForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.parola = make_password(form.cleaned_data["parola"])
            user.save()
            messages.success(request, "Contul tău a fost creat. Te poți autentifica.")
            return redirect("magazin_audi:login")  
    else:
        form = InregistrareForm()
    return render(request, "magazin_audi/inregistrare.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            parola   = form.cleaned_data["password"]

            try:
                user = Utilizator.objects.get(username=username)
            except Utilizator.DoesNotExist:
                form.add_error(None, "Nume de utilizator sau parolă incorectă.")
                return render(request, "magazin_audi/login.html", {"form": form})

            if not check_password(parola, user.parola):
                form.add_error(None, "Nume de utilizator sau parolă incorectă.")
                return render(request, "magazin_audi/login.html", {"form": form})

            request.session.cycle_key()
            request.session["uid"] = user.id
            request.session["username"] = user.username
            
            if form.cleaned_data["remember_me"]:
                request.session.set_expiry(60 * 60 * 24)
            else:
                request.session.set_expiry(0)

            next_url = request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
                return redirect(next_url)
            return redirect("magazin_audi:utilizator")

    else:
        form = LoginForm()
        
    ctx = {
        "form": form,
        "user_ip": _get_ip(request),
    }

    return render(request, "magazin_audi/login.html", {"form": form})


@require_POST
def logout_view(request):
    request.session.flush()
    return redirect("magazin_audi:login")

@require_login
def utilizator_view(request):
    return render(request, "magazin_audi/utilizator.html", {"u": request.client_user})


@require_login
def schimbare_parola(request):
    user = request.client_user
    if request.method == "POST":
        form = SchimbareParolaForm(request.POST)
        if form.is_valid():
            veche = form.cleaned_data["parola_veche"]
            n1 = form.cleaned_data["parola_noua1"]
            n2 = form.cleaned_data["parola_noua2"]

            if not check_password(veche, user.parola):
                form.add_error("parola_veche", "Parola veche este incorectă.")
            elif n1 != n2:
                form.add_error("parola_noua2", "Parolele noi nu coincid.")
            elif len(n1) < 8:
                form.add_error("parola_noua1", "Parola nouă trebuie să aibă minim 8 caractere.")
            else:
                user.parola = make_password(n1)
                request.session.cycle_key()
                user.save()
                return redirect("magazin_audi:utilizator")
    else:
        form = SchimbareParolaForm()
        
    ctx = {
        "form": form,
        "user_ip": _get_ip(request),
    }

    return render(request, "magazin_audi/schimbare-parola.html", ctx)


