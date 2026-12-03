from django import forms
from .models import Article

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title","excerpt", "body", "cover", "category", "tags"]
        widgets = {
            "tags": forms.CheckboxSelectMultiple,
            "body": forms.Textarea(attrs={"rows": 15}),
        }

    def clean_title(self):
        title = self.cleaned_data.get("title")
        if len(title) < 10:
            raise forms.ValidationError("El título debe tener al menos 10 caracteres.")
        return title

    def clean_cover(self):
        cover = self.cleaned_data.get("cover")
        if cover and cover.size > 2 * 1024 * 1024:  # 2MB
            raise forms.ValidationError("La imagen de cubierta no debe superar los 2MB.")
        return cover

