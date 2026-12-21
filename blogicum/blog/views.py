from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db.models import Count
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now
from django.views.decorators.http import require_POST
from core.constants import POSTS_BY_PAGE
from .forms import PostForm, CommentForm, ProfileForm
from .models import Category, Post, Comment

User = get_user_model()

def filtered_select_posts(posts):
    return posts.select_related("author", "category", "location").filter(
        is_published=True, pub_date__lte=now(), category__is_published=True)

def paginate(request, queryset):
    return Paginator(queryset, POSTS_BY_PAGE).get_page(request.GET.get("page"))

def index(request):
    posts = filtered_select_posts(Post.objects).annotate(comment_count=Count("comments"))
    return render(request, "blog/index.html", {"page_obj": paginate(request, posts)})

def post_detail(request, post_id):
    post = get_object_or_404(Post.objects.select_related("author", "category", "location"), pk=post_id)
    if not (post.is_published and post.pub_date <= now()
            and post.category and post.category.is_published):
        if not request.user.is_authenticated or request.user != post.author:
            from django.http import Http404
            raise Http404
    comments = post.comments.select_related("author").all()
    return render(request, "blog/detail.html", {
        "post": post, "comments": comments, "form": CommentForm()})

def category_posts(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug, is_published=True)
    posts = filtered_select_posts(category.posts).annotate(comment_count=Count("comments"))
    return render(request, "blog/category.html", {"page_obj": paginate(request, posts),
        "category": category})

def profile(request, username):
    profile = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=profile).select_related("author", "category", "location").annotate(comment_count=Count("comments"))
    if request.user != profile:
        posts = posts.filter(is_published=True, pub_date__lte=now(), category__is_published=True)
    return render(request, "blog/profile.html", {"profile": profile, "page_obj": paginate(request, posts)})

@login_required
def create_post(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False); post.author = request.user; post.save()
        return redirect("blog:profile", username=request.user.username)
    return render(request, "blog/create.html", {"form": form})

@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect("blog:post_detail", post_id=post.id)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if form.is_valid():
        form.save(); return redirect("blog:post_detail", post_id=post.id)
    return render(request, "blog/create.html", {"form": form})

@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user: return redirect("blog:post_detail", post_id=post.id)
    if request.method == "POST":
        post.delete(); return redirect("blog:profile", username=request.user.username)
    return render(request, "blog/create.html", {"form": PostForm(instance=post)})

@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    form = CommentForm(request.POST or None)
    if form.is_valid():
        comment = form.save(commit=False); comment.post = post; comment.author = request.user; comment.save()
    return redirect("blog:post_detail", post_id=post.id)

@login_required
def edit_comment(request, post_id, comment_id):
    post = get_object_or_404(Post, pk=post_id)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)
    if comment.author != request.user: return redirect("blog:post_detail", post_id=post.id)
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid(): form.save(); return redirect("blog:post_detail", post_id=post.id)
    return render(request, "blog/comment.html", {"form": form, "comment": comment})

@login_required
def delete_comment(request, post_id, comment_id):
    post = get_object_or_404(Post, pk=post_id)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)
    if comment.author != request.user: return redirect("blog:post_detail", post_id=post.id)
    if request.method == "POST":
        comment.delete(); return redirect("blog:post_detail", post_id=post.id)
    return render(request, "blog/comment.html", {"comment": comment, "form": CommentForm()})

@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if form.is_valid(): form.save(); return redirect("blog:profile", username=request.user.username)
    return render(request, "blog/user.html", {"form": form})

def registration(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid(): form.save(); return redirect("login")
    return render(request, "registration/registration_form.html", {"form": form})
