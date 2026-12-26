from django.contrib import admin
from modeltranslation.admin import TranslationAdmin

from .models import Client, Project


@admin.register(Project)
class ProjectAdmin(TranslationAdmin):
    list_display = ['title', 'kind', 'is_custom', 'client', 'contract_number', 'start_date', 'order', 'is_published']
    list_editable = ['order', 'is_published']
    list_filter = ['kind', 'is_custom', 'is_published']
    search_fields = ['title', 'client', 'contract_number', 'programme']
    date_hierarchy = 'start_date'


@admin.register(Client)
class ClientAdmin(TranslationAdmin):
    list_display = ['name', 'kind', 'order', 'is_published']
    list_editable = ['order', 'is_published']
    list_filter = ['kind', 'is_published']
    search_fields = ['name']
