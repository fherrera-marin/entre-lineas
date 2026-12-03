from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from accounts.mixins import WriterRequiredMixin
from .models import Article, Category, Like
from django.contrib.auth import get_user_model
from django.db.models import Count
from .forms import ArticleForm
from django.contrib import messages
from django.http import JsonResponse
from editorial.models import Review
# Create your views here.
class ArticleListView(ListView):
    model = Article
    template_name = "home.html"
    context_object_name = "articles"
    paginate_by = 9

    def get_queryset(self):
        queryset = Article.objects.filter(
            status = Article.Status.PUBLISHED
            ).select_related(
                "author", "category"
            ).annotate(
                likes_count=Count("likes")
            ).order_by("-published_at")

        params = self.request.GET
        q = params.get("q", "").strip()
        category = params.get("category", "").strip()
        author = params.get("author", "").strip()

        if q:
            queryset = queryset.filter(
                Q(title__icontains=q)
                | Q(excerpt__icontains=q)
                | Q(body__icontains=q)
                | Q(category__name__icontains=q)
                | Q(author__username__icontains=q)
                | Q(author__first_name__icontains=q)
                | Q(author__last_name__icontains=q)
            )
        if category:
            queryset = queryset.filter(category__slug=category)
        if author:
            queryset = queryset.filter(author__username=author)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET
        context["categories"] = Category.objects.filter(
            articles__status=Article.Status.PUBLISHED
        ).distinct().order_by("name")
        context["current_category"] = Category.objects.filter(slug=params.get("category", "").strip()).first()
        context["current_author"] = get_user_model().objects.filter(username=params.get("author", "").strip()).first()
        context["is_filtered"] = any(params.get(k, "").strip() for k in ("q", "category", "author"))
        return context

from django.db.models import Q
from editorial.forms import ReviewForm
from Comment.forms import CommentForm

class ArticleDetailView(DetailView):
    model = Article
    template_name = "articles/article_detail.html"
    context_object_name = "article"

    def get_queryset(self):

        queryset = (
        Article.objects
        .select_related("author", "category")
        .prefetch_related("tags")
        )

        # 2. Con sesión: publicados O míos
        if self.request.user.is_authenticated:
            condition = Q(status=Article.Status.PUBLISHED) | Q(author=self.request.user)
            if self.request.user.is_editor:
                condition |= Q(status=Article.Status.IN_REVIEW)
            return queryset.filter(condition)

        # 3. Sin sesión: solo publicados
        return queryset.filter(status=Article.Status.PUBLISHED)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        article = self.object
        context["comments"] = article.comments.select_related("author").order_by("created_at")
        # Otros artículos publicados de la misma categoría
        context["related_articles"] = (
            Article.objects.filter(status=Article.Status.PUBLISHED, category=article.category)
            .exclude(pk=article.pk)
            .select_related("author", "category")
            .order_by("-published_at")[:3]
        )
        context["decisions"] = Review.Decision.choices
        context["review_form"] = ReviewForm()
        context["comment_form"] = CommentForm()
        context["likes_count"] = article.likes.count()
        context["user_liked"] = (
            self.request.user.is_authenticated
            and article.likes.filter(user=self.request.user).exists()
        )

        if self.request.user == article.author and article.status in [Article.Status.REJECTED, Article.Status.MODIFICATION_REQUESTED]:
            context["last_review"] = article.reviews.first()  # La más reciente, por created_at descendente
        
        return context


class ArticleCreateView(WriterRequiredMixin, CreateView):
    model = Article
    template_name = "articles/article_create.html"
    form_class = ArticleForm
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "Artículo creado exitosamente.")
        return super().form_valid(form)


class MyArticleListView(WriterRequiredMixin, ListView):
    model = Article
    template_name = "articles/my_articles.html"
    context_object_name = "articles"

    def get_queryset(self):

        queryset = (
            Article.objects
            .filter(author=self.request.user)
            .select_related("author", "category")
            .order_by("-created_at")
        )

        # Lo nuevo: leer lo que viene detrás de ?status= en la URL
        status = self.request.GET.get("status")

        # Si viene un estado válido, filtrar también por él
        if status in Article.Status.values:
            queryset = queryset.filter(status=status)

        return queryset

class ArticleUpdateView(WriterRequiredMixin, UpdateView):
    model = Article
    template_name = "articles/article_update.html"
    form_class = ArticleForm
    success_url = reverse_lazy("articles:my-articles")

    def get_queryset(self):
        queryset =(
             Article.objects.filter(
                 author=self.request.user, 
                 status__in=Article.EDITABLE_STATUSES)
        ) 
        return queryset

    def form_valid(self, form):
        messages.success(self.request, "Artículo actualizado exitosamente.")
        return super().form_valid(form)

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.shortcuts import redirect, get_object_or_404

@login_required
@require_POST
def submit_for_review_view(request, slug):
    
    try:
        article = get_object_or_404(Article, slug=slug, author=request.user)
        article.submit_for_review()
        messages.success(request, "Artículo enviado para revisión exitosamente.")
    except ValueError as e:
        messages.error(request, str(e))
    return redirect("articles:my-articles")

@login_required
@require_POST
def like_article_ajax(request, slug):
    article = get_object_or_404(Article, slug=slug, status=Article.Status.PUBLISHED)
    like, created = Like.objects.get_or_create(article=article, user=request.user)

    if created:
        liked = True      # no tenía like → se añade
    else:
        like.delete()     # ya tenía like → se quita
        liked = False

    return JsonResponse({"liked": liked, "likes_count": article.likes.count()})
