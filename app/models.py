from django.db import models
from pdf2image import convert_from_bytes
import os
from io import BytesIO
from django.core.files.base import ContentFile

# Create your models here.
class PDFBlog(models.Model):
    title = models.CharField(max_length=200)
    pdf_file = models.FileField(upload_to="blog_pdfs/")
    preview_image = models.ImageField(upload_to="blog_previews/", blank=True, null=True)
    content = models.TextField(blank=True, null=True)  # extracted text
    author = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if self.pdf_file and not self.preview_image:
            try:
                # Convert first page of PDF to image (read bytes: storage may be remote)
                self.pdf_file.open("rb")
                pages = convert_from_bytes(self.pdf_file.read(), first_page=1, last_page=1, fmt="jpeg")
                self.pdf_file.close()

                if pages:
                    img_io = BytesIO()
                    pages[0].save(img_io, format="JPEG")
                    img_filename = os.path.splitext(os.path.basename(self.pdf_file.name))[0] + ".jpg"
                    self.preview_image.save(img_filename, ContentFile(img_io.getvalue()), save=False)
                    super().save(update_fields=["preview_image"])
            except Exception as e:
                print("⚠️ Error generating PDF preview:", e)
