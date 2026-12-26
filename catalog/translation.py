from modeltranslation.translator import TranslationOptions, register

from .models import Category, Product, ProductImage


@register(Category)
class CategoryTranslation(TranslationOptions):
    fields = ('name', 'description', 'note', 'body', 'meta_description')


@register(Product)
class ProductTranslation(TranslationOptions):
    # `colors` and `variants` stay in one language: they are the keys that link swatches to
    # photos. Their labels are translated in the template (catalog.labels).
    fields = ('name', 'short_description', 'suitable_for', 'description', 'highlight', 'specifications',
              'standards', 'options', 'meta_title', 'meta_description')


@register(ProductImage)
class ProductImageTranslation(TranslationOptions):
    fields = ('alt_text',)
