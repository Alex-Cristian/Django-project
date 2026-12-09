import re
from django import forms # type: ignore
from .models import Utilizator, Configuratie, Oferta, Versiune, Model as CarModel
from .validators import no_links, no_contact_info # type: ignore


MAX_PRICE = 80000

class ProdusFilterForm(forms.Form):
    model = forms.ModelChoiceField(
        required=False,
        label="Model",
        queryset=CarModel.objects.all(),
        empty_label="Toate",
        widget=forms.Select()
    )

    caroserie = forms.ChoiceField(
        required=False,
        label="Caroserie",
        choices=lambda: [("", "Toate")] + [
            (c, c)
            for c in CarModel.objects.values_list("caroserie", flat=True).distinct()
        ],
        widget=forms.Select()
    )
    
    versiune = forms.ModelChoiceField(
        required=False, 
        label="Versiune",
        queryset=Versiune.objects.select_related("model").all(),
        empty_label="Toate",
        widget=forms.Select(attrs={"class": "sel"})
    )

    pret_min = forms.DecimalField(
        required=False,
        label="Preț minim",
        min_value=0,
        initial=0,
        widget=forms.NumberInput(attrs={
            "type": "number",
            "step": "100",
            "min": "0",
            "placeholder": "Ex: 20000",
        })
    )

    pret_max = forms.DecimalField(
        required=False,
        label="Preț maxim",
        min_value=0,
        initial=80000,
        widget=forms.NumberInput(attrs={
            "type": "number",
            "step": "100",
            "min": "0",
            "placeholder": "Ex: 45000",
        })
    )
    
    nr_elem_pag = forms.IntegerField(
        min_value=1, max_value=100,
        required=False,
        label="Configurații pe pagină",
        initial=6,
        widget=forms.NumberInput(attrs={
            "type": "number",
            "step": "1",
            "min": "1",
            "placeholder": "Ex: 6",
        })
    )
    
    def clean(self):
        cleaned = super().clean()
        model = cleaned.get("model")
        caroserie = cleaned.get("caroserie") or ""
        pmin = cleaned.get("pret_min")
        pmax = cleaned.get("pret_max")
        elem = cleaned.get("nr_elem_pag")

        if pmin is not None and pmax is not None and pmin > pmax:
            raise forms.ValidationError("Prețul minim nu poate fi mai mare decât prețul maxim.")

        if pmin is not None and pmin > MAX_PRICE:
            self.add_error("pret_min", f"Prețul minim nu poate depăși {MAX_PRICE} €.")
        if pmax is not None and pmax > MAX_PRICE:
            self.add_error("pret_max", f"Prețul maxim nu poate depăși {MAX_PRICE} €.")

        if model and caroserie and model.caroserie != caroserie:
            self.add_error("caroserie", f"Caroseria selectată („{caroserie}”) nu corespunde modelului „{model.nume}” ({model.caroserie}).")
        
        return cleaned
    

class ConfiguratorForm(ProdusFilterForm):
    culoare = forms.ChoiceField(label="Culoare", required=False)
    jante = forms.ChoiceField(label="Jante", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in ("culoare", "jante"):
            valori = Configuratie.objects.order_by(field).values_list(field, flat=True).distinct()
            self.fields[field].choices = [("", "Toate"), *((v, v) for v in valori if v)]


import datetime
    
def validate_major(value):
    today = datetime.date.today()
    age = today.year - value.year - (
        (today.month, today.day) < (value.month, value.day)
    )

    if age < 18:
        raise forms.ValidationError("Trebuie să aveți cel puțin 18 ani.")
    
def validate_word_count(value):
    clean = ""

    for ch in value:
        if ch.isalnum():
            clean += ch
        else:
            clean += " "

    words = clean.split()
    count = len(words)

    if count < 5 or count > 100:
        raise forms.ValidationError(
            f"Mesajul trebuie să conțină între 5 și 100 cuvinte (acum are {count})."
        )
        
def validate_len(value):
    clean = ""

    for ch in value:
        if ch.isalnum():
            clean += ch
        else:
            clean += " "

    words = clean.split()
    bool = True
    for ch in words:
        if len(ch) > 15:
            bool = False

    if bool == False:
        raise forms.ValidationError(
            f"Mesajul nu poate contine cuvinte cu lungime mai mare decat 15 caractere."
        )
        
def validate_link(value):
    
    if "http://" in value or "https://" in value:
        raise forms.ValidationError(
            f"Mesajul nu poate contine linkuri."
        )
        
def validate_type(value):
    if value == "":
        raise forms.ValidationError("Tipul de mesaj nu poate sa fie Nesalectat")
    
def validate_cnp_digits(value: str):
    if not value:
        return
    if not value.isdigit():
        raise forms.ValidationError("CNP trebuie să conțină doar cifre.")

def validate_cnp(value: str):
    if not value:
        return

    if not re.fullmatch(r"[1-8][0-9]{12}", value):
        raise forms.ValidationError("Introdu un CNP valid de 13 cifre.")
    if value[0] in "123456":
        try:
            cnp_birth_date(value)
        except ValueError:
            raise forms.ValidationError("CNP conține o dată invalidă.")


def cnp_birth_date(value):
    century = {"1": 1900, "2": 1900, "3": 1800, "4": 1800, "5": 2000, "6": 2000}
    return datetime.date(century[value[0]] + int(value[1:3]), int(value[3:5]), int(value[5:7]))


def validate_email(value):
    if "guerillamail.com" in value or "yopmail.com" in value:
        raise forms.ValidationError("Introduceti un E-mail care nu este temporar.")
    
def validate_text(value: str):
    if not value :
        return
    
    if not value[0].isalpha() or not value[0].isupper():
        raise forms.ValidationError("Textul trebuie sa inceapa cu litera mare.")
    
    for ch in value:
        if not (ch.isalpha() or ch == " " or ch == "-"):
            raise forms.ValidationError("Textul poate contine doar litere, spatii si cratima.")
        
def validate_name(value: str):
    if not value:
        return
    
    for i in range(len(value)):
        if value[i] == " " or value[i] == "-":
            if i + 1 == len(value) or not value[i+1].isupper():
                raise forms.ValidationError("Numele nu poate incepe cu litera mica.")
    
class ContactForm(forms.Form):
    TIPURI = [
        ("", "Neselectat"),
        ("reclamatie", "Reclamatie"),
        ("intrebare", "Intrebare"),
        ("review", "Review"),
        ("cerere", "Cerere"),
        ("programare", "Programare"),
    ]
    
    nume = forms.CharField(
        required=True,
        label="Nume",
        max_length=10,
        validators=[validate_text,validate_name],
    )
    
    prenume = forms.CharField(
        required=False,
        label="Prenume",
        max_length=10,
        validators=[validate_text,validate_name],
    )
    
    CNP = forms.CharField(
        required=False,
        label="CNP (opțional)",
        min_length=13,
        max_length=13,
        validators=[validate_cnp,validate_cnp_digits],
    )
    
    data_nastere = forms.DateField(
        required=True,
        label="Data nașterii",
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        input_formats=["%Y-%m-%d"],
        validators=[validate_major],
    )
    
    email = forms.EmailField(
        required=True,
        label="E-mail",
    )
    
    confirmare_email = forms.EmailField(
        required=True,
        label="Confirmare E-mail",
    )
    
    tip_mesaj = forms.ChoiceField(
        required=True,
        initial="",
        label="Tip mesaj",
        choices=TIPURI,
        widget=forms.Select,
        validators=[validate_type]
    )
    
    subiect = forms.CharField(
        required=True,
        max_length=100,
        label="Subiect",
        validators=[validate_link, validate_text],
    )
    
    zile_asteptare = forms.IntegerField(
        required=True,
        min_value=1,
        label="Termen de răspuns (zile)", help_text="Între 2 și 30 de zile. Pentru recenzii, minimum 4.",
    )
    
    mesaj = forms.CharField(
        required=True,
        label="Mesaj", help_text="Scrie 5–100 de cuvinte și semnează la final cu numele de familie.",
        widget=forms.Textarea(attrs={"rows": 5}),
        validators=[validate_word_count, validate_len, validate_link],
    )
    
    def clean_CNP(self):
        val = self.cleaned_data.get("CNP", "").strip()
        if not val:
            return val
        if not re.fullmatch(r"\d{13}", val):
            raise forms.ValidationError("CNP trebuie sa contina exact 13 cifre.")
        return val
    
    def clean_tip_mesaj(self):
        tip = self.cleaned_data["tip_mesaj"]
        if tip == "":
            raise forms.ValidationError("Selecteaza un tip de mesaj.")
        return tip
        
    def clean(self):
        data = super().clean()
        
        email = data.get("email")
        email_c = data.get("confirmare_email")
        if email and email_c and email != email_c:
            self.add_error("confirmare_email", "E-mailurile nu coincid.")
            
        tip = data.get("tip_mesaj", "")
        zile = data.get("zile_asteptare")
    
        
        if zile is not None:
            max_zile = 30
            if zile > max_zile:
                self.add_error("zile_asteptare", f"Maximul este {max_zile}.")
                
            min_cerut = 2
            if tip == "review":
                min_cerut = 4
            elif tip in ("cerere", "intrebare"):
                min_cerut = 2
                
            if zile < min_cerut:
                self.add_error("zile_asteptare", f"Pentru <<{tip}>> minimul este {min_cerut}.")
                
                
        nume = (data.get("nume") or "").strip()
        mesaj = data.get("mesaj") or ""
        
        if nume and mesaj:
            text_final = mesaj.rstrip().rstrip(".!,?;:- ")
            if not text_final.endswith(nume):
                self.add_error("mesaj", f"Incheie mesajul cu numele tau: {nume}")
                
        cnp = (data.get("CNP") or "").strip()
        dn = data.get("data_nastere")
        
        if cnp and dn and cnp[0] in "123456" and cnp_birth_date(cnp) != dn:
            self.add_error("CNP", "Data din CNP diferă de data nașterii.")
        return data

from decimal import Decimal, ROUND_HALF_UP

def validate_pret_initial(value):
            val = value
            if val is None:
                raise forms.ValidationError("Introdu pretul initial.")
            if val <= 0:
                raise forms.ValidationError("Pretul initial trebuie sa fie pozitiv, >0.")
            if val > 1000000:
                raise forms.ValidationError("Pretul initial este prea mare (maxim 1.000.000).")
            
def validate_pret_nou(value):
            val = value
            if val is None:
                raise forms.ValidationError("Introdu pretul ofertat.")
            if val <= 0:
                raise forms.ValidationError("Pretul ofertat trebuie sa fie pozitiv, >0.")
            if val > Decimal("1000000"):
                raise forms.ValidationError("Prețul ofertat este prea mare (maxim 1.000.000).")
            
def validate_no_links(value: str):
    text = (value or "").lower()
    if "http://" in text or "https://" in text or "www." in text:
        raise forms.ValidationError("Nu introduce link-uri în câmpul de condiții.")

def validate_no_contact_info(value: str):
    text = value or ""
    if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text):
        raise forms.ValidationError("Nu include adrese de e-mail în condiții.")
            
class OfertaForm(forms.ModelForm):
    
    pret_initial = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Pret initial",
        validators=[validate_pret_initial],
        help_text="Prețul de listă, înainte de reducere.",
    )
    
    pret_nou = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        label="Pret ofertat",
        validators=[validate_pret_nou],
        help_text="Prețul final propus clientului."
    )
    
    observatii = forms.CharField(
        required=False,
        max_length=200,
        label="Observații",
        help_text="Ex.: „se aplică pentru flote”, „se negociază la cantitate”",
        validators=[validate_no_links, validate_no_contact_info],
    )
    
    class Meta:
        model = Oferta
        
        fields = ["optiune", "conditii_reducere", "observatii"]
        
        labels = {
            "optiune": "Alege optiunea",
            "conditii_reducere": "Conditii de aplicare",
        }
        
        help_texts = {
            "optiune": "Selectează opțiunea asupra căreia se aplică oferta.",
            "conditii_reducere": "Ex.: doar online / stoc limitat / până la sfârșitul lunii.",
        }

        
    def clean(self):
        data = super().clean()
        
        pret_initial = data.get("pret_initial")
        pret_nou = data.get("pret_nou")
        
        if pret_initial is None or pret_nou is None:
            return data
        
        if pret_nou > pret_initial:
            self.add_error("pret_nou", "Pretul ofertat trebuie sa fie mai mic sau egal cu pretul initial.")
            
        return data
        
        
class InregistrareForm(forms.ModelForm):
    parola = forms.CharField(widget=forms.PasswordInput, label="Parolă")

    class Meta:
        model = Utilizator

        fields = [
            "username", "nume", "email", "parola", "telefon",
            "judet", "oras", "strada", "sex",
            "tara", "cod_postal", "varsta", "ocupatie", "descriere"
        ]
        labels = {
            "username": "Nume de utilizator",
            "nume": "Nume complet",
            "email": "Adresă de email",
            "telefon": "Număr de telefon",
            "judet": "Județ",
            "oras": "Oraș",
            "strada": "Stradă",
            "sex": "Sex",
            "tara": "Țară",
            "cod_postal": "Cod poștal",
            "varsta": "Vârstă",
            "ocupatie": "Ocupație",
            "descriere": "Descriere (opțional)",
        }

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if Utilizator.objects.filter(email=email).exists():
            raise forms.ValidationError("Există deja un cont cu acest email.")
        return email

    def clean_telefon(self):
        telefon = self.cleaned_data.get("telefon", "").strip()
        if not re.match(r"^(?:\+40|0)?7\d{8}$", telefon):
            raise forms.ValidationError("Introduceți un număr de telefon valid (ex: 07xxxxxxxx).")
        return telefon

    def clean_parola(self):
        parola = self.cleaned_data.get("parola")
        if len(parola) < 8:
            raise forms.ValidationError("Parola trebuie să aibă cel puțin 8 caractere.")
        return parola

    def clean_varsta(self):
        varsta = self.cleaned_data.get("varsta")
        if varsta and (varsta < 14 or varsta > 120):
            raise forms.ValidationError("Introduceți o vârstă între 14 și 120.")
        return varsta
    

class LoginForm(forms.Form):
    username = forms.CharField(label="Nume de utilizator")
    password   = forms.CharField(label="Parolă", widget=forms.PasswordInput)
    remember_me = forms.BooleanField(required=False, initial=False, label="Păstrează-mă autentificat")
    
class SchimbareParolaForm(forms.Form):
    parola_veche = forms.CharField(
        label="Parola veche",
        widget=forms.PasswordInput
    )
    parola_noua1 = forms.CharField(
        label="Parola nouă",
        widget=forms.PasswordInput
    )
    parola_noua2 = forms.CharField(
        label="Confirmare parolă nouă",
        widget=forms.PasswordInput
    )
        
