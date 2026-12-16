import os

from django import forms
from django.conf import settings
from django.template.defaultfilters import filesizeformat
from django.utils.translation import gettext_lazy as _

from catalog.models import Product

from .models import ContactMessage, Inquiry


class SubmissionForm(forms.ModelForm):
    # Honeypot: hidden from people via CSS, bots tend to fill it in.
    website = forms.CharField(required=False, label=_('Уебсайт'),
                              widget=forms.TextInput(attrs={'tabindex': '-1', 'autocomplete': 'off'}))

    autocomplete = {'name': 'name', 'email': 'email', 'phone': 'tel', 'company': 'organization'}
    # Visitor-facing labels, translated; the models keep their Bulgarian names for the admin.
    labels = {
        'name': _('Име'), 'company': _('Фирма / община'), 'email': _('Имейл'), 'phone': _('Телефон'),
        'product': _('Продукт'), 'quantity': _('Количество'), 'subject': _('Тема'), 'message': _('Съобщение'),
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name in self.labels:
                field.label = self.labels[name]
            field.widget.attrs.setdefault('placeholder', ' ')
            if name in self.autocomplete:
                field.widget.attrs['autocomplete'] = self.autocomplete[name]
        self.fields['phone'].widget.input_type = 'tel'
        self.fields['message'].widget.attrs['rows'] = 4

    def is_spam(self):
        return bool(self.cleaned_data.get('website'))


# Drawings (CAD and PDF), photos, office documents and archives. Never HTML, SVG or anything
# a browser would run: staff only download the files, but this keeps them harmless.
ATTACHMENT_EXTENSIONS = (
    '.pdf', '.dwg', '.dxf', '.dwf', '.step', '.stp', '.iges', '.igs', '.stl',
    '.jpg', '.jpeg', '.png', '.webp', '.heic',
    '.doc', '.docx', '.xls', '.xlsx', '.odt', '.ods', '.txt',
    '.zip', '.rar', '.7z',
)


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    """Several files in one input; cleans to a list (empty when nothing was chosen)."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        files = data if isinstance(data, (list, tuple)) else [data]
        return [super(MultipleFileField, self).clean(f, initial) for f in files if f]

    def validate(self, value):
        # One file at a time comes through FileField.clean(); the list is checked by the form.
        pass


class InquiryForm(SubmissionForm):
    prefix = 'inq'

    attachments = MultipleFileField(
        label=_('Чертежи, скици или снимки'), required=False,
    )
    attachment_types = _('PDF, DWG, DXF, STEP, JPG, PNG, ZIP и др.')

    class Meta:
        model = Inquiry
        fields = ['name', 'company', 'email', 'phone', 'product', 'quantity', 'message']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['product'].queryset = Product.objects.active().select_related('category')
        self.fields['product'].empty_label = _('Не съм сигурен / по проект')
        # Built per form, so the text follows the visitor's language.
        self.fields['attachments'].help_text = _('По желание · до %(files)s файла, до %(mb)s MB всеки') % {
            'files': settings.INQUIRY_MAX_FILES, 'mb': settings.INQUIRY_MAX_FILE_MB}
        self.fields['quantity'].widget.attrs['min'] = 1
        self.fields['attachments'].widget.attrs['accept'] = ','.join(ATTACHMENT_EXTENSIONS)

    def clean_attachments(self):
        files = self.cleaned_data['attachments']
        if len(files) > settings.INQUIRY_MAX_FILES:
            raise forms.ValidationError(
                _('Може да прикачите най-много %(n)s файла.') % {'n': settings.INQUIRY_MAX_FILES})
        for f in files:
            if os.path.splitext(f.name)[1].lower() not in ATTACHMENT_EXTENSIONS:
                raise forms.ValidationError(_('„%(name)s“: този вид файл не се приема.') % {'name': f.name})
            if f.size > settings.INQUIRY_MAX_FILE_MB * 1024 * 1024:
                raise forms.ValidationError(
                    _('„%(name)s“ е %(size)s: максимумът е %(mb)s MB.') % {
                        'name': f.name, 'size': filesizeformat(f.size), 'mb': settings.INQUIRY_MAX_FILE_MB})
        if sum(f.size for f in files) > settings.INQUIRY_MAX_TOTAL_MB * 1024 * 1024:
            raise forms.ValidationError(_('Общият размер е над %(mb)s MB.') % {'mb': settings.INQUIRY_MAX_TOTAL_MB})
        return files

    def save_attachments(self, inquiry):
        from .models import InquiryAttachment
        for f in self.cleaned_data.get('attachments', []):
            InquiryAttachment.objects.create(inquiry=inquiry, file=f, original_name=f.name[:255], size=f.size)


class ContactMessageForm(SubmissionForm):
    prefix = 'msg'

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']
