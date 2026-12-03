from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils.text import slugify

from django.utils import timezone

  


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

    EDITABLE_STATUSES = [Status.DRAFT, Status.MODIFICATION_REQUESTED]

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

    @property
    def reading_time(self):
        """Minutos estimados de lectura (~200 palabras por minuto)."""
        return max(1, round(len(self.body.split()) / 200))

    @property
    def is_editable(self):
        return self.status in self.EDITABLE_STATUSES
    
    def get_absolute_url(self):
        return reverse("articles:detail", kwargs={"slug": self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            slug_base = slugify(self.title)[:190]
            slug = slug_base
            for i in range(2, 1000):  # Limitar el número de intentos
                if not Article.objects.filter(slug=slug).exists():
                    break
                slug = f"{slug_base}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)

    def create_review(self, reviewer, decision, feedback=""):
        from editorial.models import Review

        if self.status != self.Status.IN_REVIEW:
            raise ValueError("El artículo no está en revisión y no puede ser revisado.")

        if decision not in Review.Decision.values:
            raise ValueError("Decisión inválida.")

        if decision == Review.Decision.APPROVED:
            self.status = self.Status.PUBLISHED
            self.published_at = timezone.now()
            self.save(update_fields=["published_at","status", "updated_at"])

        else:
            if not feedback.strip():
                raise ValueError("Debes explicar la razón de tu decisión.")
            
            if decision == Review.Decision.REJECTED:
                self.status = self.Status.REJECTED

            elif decision == Review.Decision.MODIFICATION_REQUESTED:
                self.status = self.Status.MODIFICATION_REQUESTED

            self.save(update_fields=["status", "updated_at"])
        
        Review.objects.create(
            article=self,
            reviewer=reviewer,
            decision=decision,
            feedback=feedback
        )

    def approve(self, reviewer, feedback=""):
        from editorial.models import Review
        self.create_review(reviewer, Review.Decision.APPROVED, feedback=feedback)


    def request_changes(self, reviewer, feedback):
        from editorial.models import Review
        self.create_review(reviewer, Review.Decision.MODIFICATION_REQUESTED, feedback=feedback)


    def reject(self, reviewer, feedback):
        from editorial.models import Review
        self.create_review(reviewer, Review.Decision.REJECTED, feedback=feedback)


    def submit_for_review(self):
        if not self.is_editable:
            raise ValueError("El artículo no puede ser enviado para revisión desde su estado actual.")
        
        self.status = self.Status.IN_REVIEW
        self.save(update_fields=["status", "updated_at"])
        
        

    def __str__(self):
        return self.title



    


class Like(models.Model):
    article = models.ForeignKey(
        Article,
        related_name="likes",
        on_delete=models.CASCADE,
        verbose_name="Artículo",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="likes",
        on_delete=models.CASCADE,
        verbose_name="Usuario",
    )
    created_at = models.DateTimeField("Fecha", auto_now_add=True)

    class Meta:
        verbose_name = "Me gusta"
        verbose_name_plural = "Me gusta"
        constraints = [
            models.UniqueConstraint(fields=["article", "user"], name="unique_like_per_user"),
        ]

    def __str__(self):
        return f"{self.user} ♥ {self.article}"
