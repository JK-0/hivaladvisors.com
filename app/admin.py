from django.contrib import admin
from django.utils.html import format_html
from .models import PDFBlog


@admin.register(PDFBlog)
class PDFBlogAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "created_at", "has_preview")
    list_filter = ("author", "created_at")
    search_fields = ("title", "content")

    fieldsets = (
        (None, {
            "fields": ("title", "author", "pdf_file", "preview_image", "content", "preview_image_display")
        }),
    )
    readonly_fields = ("preview_image_display",)  # ✅ only here

    def has_preview(self, obj):
        return bool(obj.preview_image)
    has_preview.boolean = True  # ✅ show ✅/❌ icon

    def preview_image_display(self, obj):
        if obj.preview_image:
            return format_html(
                '<img src="{}" width="200" style="border:1px solid #ccc;"/>',
                obj.preview_image.url
            )
        return "No preview"
    preview_image_display.short_description = "Preview"
