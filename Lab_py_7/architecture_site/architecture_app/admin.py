from django.contrib import admin
from .models import Style, Architect, Building

@admin.register(Style)
class StyleAdmin(admin.ModelAdmin):
    list_display = ('name', 'era')
    search_fields = ('name',)
    list_filter = ('era',)

@admin.register(Architect)
class ArchitectAdmin(admin.ModelAdmin):
    list_display = ('name', 'birth_year', 'style')
    list_filter = ('style', 'birth_year')
    search_fields = ('name',)

@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'year', 'architect', 'style')
    list_filter = ('style', 'architect', 'year')
    search_fields = ('name', 'location')
    date_hierarchy = 'year'