from django.contrib import admin
from .models import MissingPerson
import os

@admin.register(MissingPerson)
class MissingPersonAdmin(admin.ModelAdmin):
    list_display = ['name', 'age', 'gender', 'location', 'date_reported', 'is_found']
    search_fields = ['name', 'location']
    list_filter = ['gender', 'is_found']
    actions = ['mark_as_found']

    def mark_as_found(self, request, queryset):
        queryset.update(is_found=True)
    mark_as_found.short_description = "Mark selected persons as Found"

    def delete_model(self, request, obj):
        # Delete photo file when record deleted
        if obj.photo:
            if os.path.isfile(obj.photo.path):
                os.remove(obj.photo.path)
                print(f"Deleted photo: {obj.photo.path}")
        obj.delete()

    def delete_queryset(self, request, queryset):
        # Delete all photo files for bulk delete
        for obj in queryset:
            if obj.photo:
                if os.path.isfile(obj.photo.path):
                    os.remove(obj.photo.path)
                    print(f"Deleted photo: {obj.photo.path}")
        queryset.delete()