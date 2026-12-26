from modeltranslation.translator import TranslationOptions, register

from .models import Client, Project


@register(Project)
class ProjectTranslation(TranslationOptions):
    fields = ('title', 'summary', 'body', 'client', 'location', 'programme', 'funding_statement',
              'documents', 'image_alt', 'meta_title')


@register(Client)
class ClientTranslation(TranslationOptions):
    fields = ('name', 'text')
