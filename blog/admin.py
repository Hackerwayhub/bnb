from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Tag, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'post_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

    def post_count(self, obj):
        return obj.posts.count()
    post_count.short_description = 'Posts'


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'post_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

    def post_count(self, obj):
        return obj.posts.count()
    post_count.short_description = 'Posts'


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status', 'featured', 'published_at', 'cover_preview')
    list_filter = ('status', 'featured', 'category', 'tags', 'created_at')
    search_fields = ('title', 'excerpt', 'content')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('tags',)
    date_hierarchy = 'published_at'
    list_editable = ('status', 'featured')
    readonly_fields = ('created_at', 'updated_at', 'published_at', 'reading_time_minutes', 'cover_preview')

    fieldsets = (
        ('Content', {
            'fields': ('title', 'slug', 'author', 'category', 'tags', 'excerpt', 'content')
        }),
        ('Media', {
            'fields': ('cover_image', 'cover_image_url', 'cover_preview')
        }),
        ('Publishing', {
            'fields': ('status', 'featured', 'published_at', 'created_at', 'updated_at', 'reading_time_minutes')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description'),
            'classes': ('collapse',),
        }),
    )

    def cover_preview(self, obj):
        url = obj.cover
        if url:
            return format_html('<img src="{}" style="max-height:80px;border-radius:6px;" />', url)
        return '—'
    cover_preview.short_description = 'Preview'