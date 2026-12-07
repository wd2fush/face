from django.contrib import admin

from .models import FaceFeature, Person, RecognizeLog


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "department", "status", "created_at")
    search_fields = ("code", "name")
    list_filter = ("status", "department")


@admin.register(FaceFeature)
class FaceFeatureAdmin(admin.ModelAdmin):
    list_display = ("person", "created_at")


@admin.register(RecognizeLog)
class RecognizeLogAdmin(admin.ModelAdmin):
    list_display = ("id", "person", "result", "distance", "created_at")
    list_filter = ("result",)
