from django.db import models
from articles.models import Article
from django.conf import settings

# Create your models here.
class Review(models.Model):

    class Decision(models.TextChoices):
        APPROVED = "approved", "Aprobado"
        REJECTED = "rejected", "Rechazado"
        MODIFICATION_REQUESTED = "modification_requested", "Modificación solicitada"

    article = models.ForeignKey(
        Article,
        related_name="reviews",
        on_delete=models.CASCADE,
        verbose_name="Artículo",
        
    )

    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="reviews",
        on_delete=models.SET_NULL,
        verbose_name="Revisor",
        null=True,
        blank=True
    )

    decision = models.CharField(
        "Decisión",
        max_length=50,
        choices=Decision.choices,
    )

    feedback = models.TextField("Feedback", blank=True)
    created_at = models.DateTimeField("Fecha de creación", auto_now_add=True)


    class Meta:
        verbose_name = "Revisión"
        verbose_name_plural = "Revisiones"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Revisión en estado {self.get_decision_display()}"