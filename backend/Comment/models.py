from django.db import models
from articles.models import Article
from django.conf import settings

# Create your models here.

class Comment(models.Model):
    article = models.ForeignKey(
        Article,
        related_name="comments",
        on_delete=models.CASCADE,
        verbose_name="Artículo"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="comments",
        on_delete=models.CASCADE,
        verbose_name="Usuario"
    )
    body = models.TextField("Contenido")
    created_at = models.DateTimeField("Fecha de creación", auto_now_add=True)
    updated_at = models.DateTimeField("Fecha de actualización", auto_now=True)

    class Meta:
        verbose_name = "Comentario"
        verbose_name_plural = "Comentarios"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.body[:20]}..."