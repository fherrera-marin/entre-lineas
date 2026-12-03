from django.contrib import admin
from .models import Category, Tag, Article, Like
from editorial.models import Review
from Comment.models import Comment

# Register your models here.
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "description")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "description")
    ordering = ("name",)

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 1


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 1


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title","category", "status", "author", "created_at", "published_at")
    search_fields = ("author__username","title", "excerpt", "body")
    list_select_related = ("author", "category")
    list_filter = ("status", "category")
    date_hierarchy = "published_at"
    inlines = [ReviewInline, CommentInline]
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("-created_at",)    
    










@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("article", "user", "created_at")
    list_select_related = ("article", "user")
    search_fields = ("article__title", "user__username")
