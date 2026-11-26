from django.contrib import admin
from .models import Comment
# Register your models here.
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['article', 'author', 'body', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['article__title', 'author__username', 'body']
