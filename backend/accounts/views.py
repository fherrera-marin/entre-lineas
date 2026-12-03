from django.shortcuts import render
from django.views.generic import CreateView, DetailView
from .forms import CustomUserCreationForm, ProfileForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import UpdateView
import django.contrib.messages as messages
from django.urls import reverse_lazy
from .mixins import WriterRequiredMixin, EditorRequiredMixin
from django.views.generic import TemplateView
from articles.models import Article
# Create your views here.

class RegisterView(CreateView):
    template_name = "accounts/register.html"
    form_class = CustomUserCreationForm
    success_url = reverse_lazy("home")

    def form_valid(self, form):
        messages.success(self.request, "Your account has been created successfully.")
        return super().form_valid(form)


class WriterView(WriterRequiredMixin, TemplateView):
    template_name = "accounts/zona_redactores.html"

class ArticleDetailView(DetailView):
    template_name = "articles/article_detail.html"
    model = Article
    context_object_name = "article"

class ProfileView(LoginRequiredMixin, UpdateView):
    template_name = "accounts/profile.html"
    form_class = ProfileForm
    success_url = reverse_lazy("accounts:profile")

    def get_object(self, queryset=None):
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["published_count"] = user.articles.filter(status=Article.Status.PUBLISHED).count()
        context["comments_count"] = user.comments.count()
        return context

    def form_valid(self, form):
        messages.success(self.request, "Perfil actualizado.")
        return super().form_valid(form)
