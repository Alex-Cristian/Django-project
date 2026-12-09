from functools import wraps
from django.shortcuts import redirect
from django.urls import reverse
from .models import Utilizator

def require_login(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        uid = request.session.get("uid")
        request.client_user = Utilizator.objects.filter(pk=uid).first() if uid else None
        if request.client_user is None:
            request.session.pop("uid", None)
            login_url = reverse("magazin_audi:login")
            return redirect(f"{login_url}?next={request.path}")
        return view(request, *args, **kwargs)
    return wrapper
