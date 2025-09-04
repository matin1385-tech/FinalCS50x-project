from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from . import models
from .forms import RegisterForm, PostForm, CommentForm, MessageForm
from .models import Message, Post, Profile, Like

# Create your views here.
User = get_user_model()

@login_required(login_url='login')
def index(request):
    if not request.user.is_authenticated:
        return redirect('register')

    posts = Post.objects.all().order_by('-created_at')
    post_form = PostForm()
    comment_form = CommentForm()
    users = User.objects.exclude(id=request.user.id)

    if request.method == "POST":
        post_form = PostForm(request.POST)
        if post_form.is_valid():
            post = post_form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect("index")

    return render(request, "network/index.html", {
        "posts": posts,
        "post_form": post_form,
        "comment_form": comment_form,
        "users": users
    })

def register_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"]
            )
            Profile.objects.create(user=user)
            login(request, user)
            return redirect("index")
    else:
        form = RegisterForm()
    return render(request, "network/register.html", {"form": form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("index")
        else:
            return render(request, "network/login.html", {"error": "Username or Password Invalid !"})
    return render(request, "network/login.html")


@login_required(login_url='login')
def logout_view(request):
    logout(request)
    return redirect("login")

@login_required(login_url='login')
def profile_view(request, username):
    user_profile = get_object_or_404(User, username=username)
    profile = get_object_or_404(Profile, user=user_profile)
    posts = Post.objects.filter(author=user_profile).order_by("-created_at")
    is_following = profile.followers.filter(id=request.user.id).exists()

    return render(request, "network/profile.html", {
        "profile_user": user_profile,
        "profile": profile,
        "posts": posts,
        "is_following": is_following
    })

@login_required(login_url='login')
@require_POST
def follow_json(request, username):
    user_to_follow = get_object_or_404(User, username=username)
    profile = get_object_or_404(Profile, user=user_to_follow)
    if profile.followers.filter(id=request.user.id).exists():
        profile.followers.remove(request.user)
        following = False
    else:
        profile.followers.add(request.user)
        following = True
    return JsonResponse({"following": following})


@login_required(login_url='login')
@require_POST
def like_post_json(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
    return JsonResponse({"likes_count": post.likes.count()})

@login_required(login_url='login')
@require_POST
def add_comment_json(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
        return JsonResponse({
            "author": comment.author.username,
            "content": comment.content,
            "created_at": comment.created_at.strftime("%H:%M")
        })
    return JsonResponse({"error": "Invalid"}, status=400)

@login_required(login_url='login')
def chat_view(request, username=None):
    messages = []
    other_user = None
    message_form = MessageForm()

    if username:
        other_user = get_object_or_404(User, username=username)
        messages = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver=other_user)) |
            (Q(sender=other_user) & Q(receiver=request.user))
        ).order_by("timestamp")

        if request.method == "POST":
            form = MessageForm(request.POST)
            if form.is_valid():
                msg = form.save(commit=False)
                msg.sender = request.user
                msg.receiver = other_user
                msg.save()
                return redirect("chat", username=other_user.username)

    users = User.objects.exclude(id=request.user.id)
    return render(request, "network/chat.html", {
        "messages": messages,
        "users": users,
        "other_user": other_user,
        "message_form": message_form
    })

@login_required(login_url='login')
@require_POST
def send_message_json(request, username):
    other_user = get_object_or_404(User, username=username)
    form = MessageForm(request.POST)
    if form.is_valid():
        msg = form.save(commit=False)
        msg.sender = request.user
        msg.receiver = other_user
        msg.save()
        return JsonResponse({
            "sender": msg.sender.username,
            "content": msg.content,
            "timestamp": msg.timestamp.strftime("%H:%M")
        })

@login_required(login_url='login')
def profile_json(request, username):
    user_profile = get_object_or_404(User, username=username)
    profile = get_object_or_404(Profile, user=user_profile)
    posts_data = []
    for post in Post.objects.filter(author=user_profile).order_by('-created_at'):
        posts_data.append({
            "id": post.id,
            "content": post.content,
            "likes_count": post.likes.count(),
            "liked": post.likes.filter(user=request.user).exists(),
            "comments": [{"author": c.author.username, "content": c.content} for c in post.comments.all()]
        })
    return JsonResponse({
        "username": user_profile.username,
        "followers_count": profile.followers.count(),
        "is_following": profile.followers.filter(id=request.user.id).exists(),
        "posts": posts_data
    })
