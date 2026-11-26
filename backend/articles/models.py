from django.db import models
from django.conf import settings

# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        verbose_name = "Etiqueta"
        verbose_name_plural = "Etiquetas"
        ordering = ["name"]

    def __str__(self):
        return self.name

class Article(models.Model):

    class Status(models.TextChoices):
        DRAFT = "draft", "Borrador"
        IN_REVIEW = "in_review", "En revisión"
        PUBLISHED = "published", "Publicado"
        ARCHIVED = "archived", "Archivado"
        MODIFICATION_REQUESTED = "modification_requested", "Modificación solicitada"
        REJECTED = "rejected", "Rechazado"

    title = models.CharField("Título", max_length=200)
    slug = models.SlugField("Slug", max_length=200, unique=True)
    excerpt = models.CharField("Extracto", max_length=200, blank=True)
    body = models.TextField("Cuerpo")
    cover = models.ImageField("Cubierta", upload_to="articles/covers/", blank=True)
    status = models.CharField(
        "Estado",
        max_length=50, 
        choices=Status.choices, 
        default=Status.DRAFT
    )
    created_at = models.DateTimeField("Fecha de creación", auto_now_add=True)
    updated_at = models.DateTimeField("Fecha de actualización", auto_now=True)
    published_at = models.DateTimeField("Fecha de publicación", blank=True, null=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        related_name="articles", 
        verbose_name="Autor",
        on_delete=models.CASCADE)
    
    category = models.ForeignKey(
        Category, 
        related_name="articles", 
        verbose_name="Categoría",
        on_delete=models.PROTECT,
    )

    tags = models.ManyToManyField(
        Tag, 
        related_name="articles", 
        verbose_name="Etiquetas", 
        blank=True)

    class Meta:
        verbose_name = "Artículo"
        verbose_name_plural = "Artículos"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    



    
