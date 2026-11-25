from django.views.generic import ListView, DetailView
from django.utils import timezone
from django.db.models import Q
from .models import Post, Category, Tag


class PublishedPostMixin:
    def published_queryset(self):
        return Post.objects.filter(
            status=Post.STATUS_PUBLISHED,
            published_at__lte=timezone.now(),
        ).select_related('author', 'category').prefetch_related('tags')


class BlogListView(PublishedPostMixin, ListView):
    model = Post
    template_name = 'blog/blog_list.html'
    context_object_name = 'posts'
    paginate_by = 9

    def get_queryset(self):
        qs = self.published_queryset()
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(title__icontains=q) |
                Q(excerpt__icontains=q) |
                Q(content__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = Category.objects.all()
        ctx['featured_posts'] = self.published_queryset().filter(featured=True)[:3]
        ctx['search_query'] = self.request.GET.get('q', '')
        ctx['title'] = 'jambo , Welcome Kenya'
        ctx['meta_description'] = (
            'Stories, guides, and inspiration from across Kenya — safaris, beaches, '
            'stays, and travel tips from the bnb.co.ke team.'
        )
        return ctx


class BlogDetailView(DetailView):
    model = Post
    template_name = 'blog/blog_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        return Post.objects.filter(
            status=Post.STATUS_PUBLISHED,
            published_at__lte=timezone.now(),
        ).select_related('author', 'category').prefetch_related('tags')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        post = self.object

        # Related posts: same category, then same tag, excluding current
        related = Post.objects.filter(
            status=Post.STATUS_PUBLISHED,
            published_at__lte=timezone.now(),
        ).exclude(pk=post.pk)

        if post.category:
            same_cat = related.filter(category=post.category)[:3]
        else:
            same_cat = Post.objects.none()

        ctx['related_posts'] = list(same_cat)
        ctx['title'] = post.seo_title()
        ctx['meta_description'] = post.seo_description()
        ctx['og_image'] = post.cover
        return ctx


class BlogCategoryView(PublishedPostMixin, ListView):
    model = Post
    template_name = 'blog/blog_category.html'
    context_object_name = 'posts'
    paginate_by = 9

    def get_queryset(self):
        qs = self.published_queryset()
        self.category = Category.objects.filter(slug=self.kwargs['slug']).first()
        if self.category:
            qs = qs.filter(category=self.category)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['category'] = self.category
        ctx['categories'] = Category.objects.all()
        if self.category:
            ctx['title'] = f'{self.category.name}  Welcome to Kenya'
            ctx['meta_description'] = self.category.description or (
                f'Articles about {self.category.name} on  Welcome Kenya .'
            )
        return ctx