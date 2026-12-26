"""The satisfied clients shown on the home page and on "Доволни клиенти"."""
from django.conf import settings

from core.content import SAMPLE_CLIENTS

from .models import Client


def client_list():
    """(clients, is_sample), municipalities first. Samples only where SHOW_SAMPLE_REVIEWS is on."""
    clients = list(Client.objects.filter(is_published=True))
    is_sample = not clients and settings.SHOW_SAMPLE_REVIEWS
    if is_sample:
        clients = SAMPLE_CLIENTS
    kinds = Client.Kind.values
    return sorted(clients, key=lambda c: kinds.index(_kind(c))), is_sample


def client_groups(clients):
    """[(heading, clients)] per kind, without the empty ones."""
    groups = [(label, [c for c in clients if _kind(c) == kind]) for kind, label in Client.Kind.choices]
    return [group for group in groups if group[1]]


def _kind(client):
    return client['kind'] if isinstance(client, dict) else client.kind
