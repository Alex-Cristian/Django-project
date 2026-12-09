import re
from django.core.exceptions import ValidationError

def no_links(value: str):
	text = (value or "").lower()
	if "http://" in text or "https://" in text or "www." in text:
		raise ValidationError("Nu introduce link-uri în câmpul de condiții.")

def no_contact_info(value: str):
	text = value or ""
	if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text):
		raise ValidationError("Nu include adrese de e-mail în condiții.")
	if re.search(r"\b(\+?\d[\d\s().-]{7,}\d)\b", text):
		raise ValidationError("Nu include numere de telefon în condiții.")