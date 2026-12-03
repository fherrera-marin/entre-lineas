from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from articles.models import Article

from .forms import CommentForm


@login_required
@require_POST
def add_comment_view(request, slug):
    # Solo se puede comentar en artículos publicados
    article = get_object_or_404(Article, slug=slug, status=Article.Status.PUBLISHED)
    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.article = article
        comment.author = request.user
        comment.save()
        messages.success(request, "Comentario publicado.")
        return redirect(f"{article.get_absolute_url()}#comment-{comment.pk}")

    for error in form.errors.get("body", []):
        messages.error(request, error)
    return redirect(f"{article.get_absolute_url()}#comments-title")
