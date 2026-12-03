from django import forms

from .models import Comment


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        labels = {"body": "Tu comentario"}
        widgets = {
            "body": forms.Textarea(attrs={
                "rows": 3,
                "class": "form-control",
                "placeholder": "Escribe tu comentario...",
            }),
        }

    def clean_body(self):
        body = self.cleaned_data.get("body", "").strip()
        if len(body) < 2:
            raise forms.ValidationError("El comentario es demasiado corto.")
        if len(body) > 2000:
            raise forms.ValidationError("El comentario no puede superar los 2000 caracteres.")
        return body
