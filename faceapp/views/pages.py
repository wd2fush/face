from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render


@login_required
def index(request):
    return redirect("recognize_page")


@login_required
def recognize_page(request):
    return render(request, "recognize.html")


@login_required
def person_page(request):
    return render(request, "persons.html")


@login_required
def record_page(request):
    return render(request, "records.html")


@login_required
def dashboard_page(request):
    return render(request, "dashboard.html")
