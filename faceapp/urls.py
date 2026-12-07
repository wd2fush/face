from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", views.index, name="index"),
    path("persons/", views.person_page, name="person_page"),
    path("api/persons/", views.person_list),
    path("api/persons/save/", views.person_save),
    path("api/persons/<int:person_id>/delete/", views.person_delete),
    path("api/face/register/", views.face_register),
    path("api/face/<int:person_id>/delete/", views.face_delete),
    path("recognize/", views.recognize_page, name="recognize_page"),
    path("api/recognize/", views.recognize),
    path("records/", views.record_page, name="record_page"),
    path("dashboard/", views.dashboard_page, name="dashboard_page"),
    path("api/records/", views.record_list),
    path("api/records/export/", views.record_export),
    path("api/stats/", views.stats),
]
