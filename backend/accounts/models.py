from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """
    Modelo de usuario personalizado que hereda de AbstractUser.
    Se pueden agregar campos adicionales si es necesario.
    """
    class Role(models.TextChoices):
        READER = "reader", "Lector"
        WRITER = "writer", "Escritor"
        EDITOR = "editor", "Editor"

    role = models.CharField(
        "Rol",
        max_length=10,
        choices=Role.choices,
        default=Role.READER
    )

    bio = models.TextField("Biografía", blank=True, null=True)
    avatar = models.ImageField("Avatar", upload_to="avatars/", blank=True, null=True)

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    def __str__(self):
        return self.username

    @property
    def is_writer(self):
        return self.role in {self.Role.WRITER, self.Role.EDITOR} or self.is_superuser

    @property
    def is_editor(self):
        return self.role == self.Role.EDITOR or self.is_superuser