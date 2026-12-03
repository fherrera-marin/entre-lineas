from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["decision", "feedback"]
        widgets = {
            "feedback": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

    def clean(self):
        cleaned_data = super().clean()
        decision = cleaned_data.get("decision")
        feedback = cleaned_data.get("feedback").split() if cleaned_data.get("feedback") else []

        if decision in [Review.Decision.REJECTED, Review.Decision.MODIFICATION_REQUESTED] and not feedback:
           self.add_error("feedback", "Se requiere feedback para esta decisión.")

        return cleaned_data
