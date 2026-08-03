from django.contrib import admin
from django.utils.html import format_html
from core.models import Product

# Unregister the existing Product admin
admin.site.unregister(Product)

# Register again with your custom dashboard admin
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'image_tag')

    def image_tag(self, obj):
        if hasattr(obj, 'image') and obj.image:
            return format_html('<img src="{}" style="height:50px;"/>', obj.image.url)
        return "-"
    image_tag.short_description = 'Image'
