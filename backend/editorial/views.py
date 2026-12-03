from django.shortcuts import render
from accounts.mixins import EditorRequiredMixin
from django.views.generic import ListView

from articles.models import Article
from .forms import ReviewForm
from .models import Review

# Create your views here.
class EditorPanelView(EditorRequiredMixin, ListView):
    
    template_name = "editorial/editor_panel.html"
    context_object_name = "articles"

    def get_queryset(self):
        return Article.objects.filter(status=Article.Status.IN_REVIEW).select_related("author", "category").order_by("updated_at")
    
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages

@login_required
@require_POST
def make_review_decision(request, slug):
    if not request.user.is_editor:
        raise PermissionDenied("No tienes permiso para realizar esta acción.")

    article = get_object_or_404(Article, slug=slug, status=Article.Status.IN_REVIEW)

    # Un solo formulario, creado con los datos que llegan del navegador
    form = ReviewForm(request.POST)

    # Si no es válido, volvemos a pintar el detalle con el formulario y sus errores.
    # Sin messages.error: el error ya aparece junto al campo.
    if not form.is_valid():
        return render(request, "articles/article_detail.html", {
            "article": article,
            "review_form": form,
            "decisions": Review.Decision.choices,
        })

    # Sin comprobar Decision.values: el formulario ya lo ha validado
    decision = form.cleaned_data["decision"]
    feedback = form.cleaned_data["feedback"]

    try:
        if decision == Review.Decision.APPROVED:
            article.approve(request.user, feedback=feedback)
        elif decision == Review.Decision.MODIFICATION_REQUESTED:
            article.request_changes(request.user, feedback=feedback)
        elif decision == Review.Decision.REJECTED:
            article.reject(request.user, feedback=feedback)
    except ValueError as e:
        # Ha fallado: el artículo sigue en revisión, así que el detalle sí se puede ver
        messages.error(request, str(e))
        return redirect("articles:detail", slug=slug)

    # Éxito en cualquiera de los tres casos: mensaje y vuelta al panel.
    # Al detalle no, porque el artículo ya no está en revisión y el revisor vería un 404.
    messages.success(request, "Decisión de revisión registrada correctamente.")
    return redirect("editorial:editor-panel")

     
