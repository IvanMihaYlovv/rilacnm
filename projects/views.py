from django.urls import reverse
from django.views.generic import DetailView, ListView
from django.utils.translation import gettext_lazy as _

from core.seo import SeoPageMixin, item_list_node

from .clients import client_groups, client_list
from .models import Client, Project

# How a custom order goes, shown in the "Изработка по поръчка" section of the clients page.
CUSTOM_STEPS = [
    (_('Изпращате идея или чертеж'),
     _('Скица на ръка, PDF или CAD файл (DWG, DXF, STEP), снимка на образец — каквото имате.')),
    (_('Инженерите ни предлагат решение'),
     _('Уточняваме материала, размерите и покритието и ви изпращаме оферта с цена и срок.')),
    (_('Произвеждаме в завода в Рила'),
     _('Рязане, огъване, заваряване и прахово боядисване — всичко под един покрив.')),
]


class ProjectListView(SeoPageMixin, ListView):
    template_name = 'projects/project_list.html'
    context_object_name = 'projects'
    page_type = 'CollectionPage'
    page_eyebrow = _('Проекти')
    kind = None
    list_url_name = None

    def get_queryset(self):
        return Project.objects.published().filter(kind=self.kind)

    def get_breadcrumbs(self):
        return [(self.page_heading, reverse(self.list_url_name))]

    def get_schema_nodes(self):
        return [item_list_node((p.title, p.get_absolute_url()) for p in self.object_list)]


class EuProjectListView(ProjectListView):
    kind = Project.Kind.EU_FUNDED
    list_url_name = 'projects:eu'
    page_title = _('Проекти с европейско финансиране')
    page_heading = _('Проекти с Европейско финансиране')
    page_lead = _('С подкрепата на европейските програми обновихме машинния парк, увеличихме капацитета '
                 'и подготвихме производството за кръгова икономика.')
    page_description = _('Проекти на РИЛА-СНМ ЕООД, съфинансирани от Европейския съюз по програмите '
                        '„Иновации и конкурентоспособност“ и „Конкурентоспособност и иновации“.')


class ClientsView(ProjectListView):
    """Satisfied clients, then examples of work made for them (projects of kind CLIENT), if any."""
    template_name = 'projects/clients.html'
    kind = Project.Kind.CLIENT
    list_url_name = 'projects:clients'
    page_eyebrow = _('Клиенти')
    page_title = _('Доволни клиенти — общини и фирми')
    page_heading = _('Доволни клиенти')
    page_lead = _('Общини и фирми, за които сме произвели контейнери, паркови кошчета и метални конструкции.')
    page_description = _('Общини и фирми, които работят с РИЛА-СНМ: контейнери за отпадъци, паркови кошчета '
                         'и метални конструкции от завода в гр. Рила.')

    def get_noindex(self):
        # An empty page would only be thin content; it joins the index with its first client.
        return not self.object_list and not Client.objects.filter(is_published=True).exists()

    def get_context_data(self, **kwargs):
        clients, is_sample = client_list()
        return super().get_context_data(client_groups=client_groups(clients), is_sample=is_sample,
                                        custom_steps=CUSTOM_STEPS, **kwargs)


class ProjectDetailView(SeoPageMixin, DetailView):
    template_name = 'projects/project_detail.html'
    context_object_name = 'project'
    page_type = 'ItemPage'
    page_eyebrow = _('Проекти')
    list_view = None

    def get_queryset(self):
        return Project.objects.published().filter(kind=self.list_view.kind)

    def get_page_title(self):
        return self.object.title

    def get_seo_title(self):
        return self.object.meta_title or self.object.title

    def get_page_lead(self):
        return self.object.summary

    def get_page_description(self):
        return self.object.seo_description

    def get_breadcrumbs(self):
        return [
            (self.list_view.page_heading, reverse(self.list_view.list_url_name)),
            (self.object.title, self.object.get_absolute_url()),
        ]

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(list_url=reverse(self.list_view.list_url_name),
                   list_heading=self.list_view.page_heading,
                   others=self.get_queryset().exclude(pk=self.object.pk))
        return ctx


class EuProjectDetailView(ProjectDetailView):
    list_view = EuProjectListView


class RealizedProjectDetailView(ProjectDetailView):
    list_view = ClientsView
    page_eyebrow = _('Доволни клиенти')
