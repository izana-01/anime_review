from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q , Count
from .models import AnimePost, Comment, Like, Follow, UserProfile
from .forms import RegisterForm, AnimePostForm, CommentForm, UserProfileForm
from django.contrib.auth.models import User

# Create your views here.

# ====== USER AUTH ======

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)  # Create UserProfile when registering
            return redirect('login')
    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})


def login_view(request):
    error = None
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST['username'],
            password=request.POST['password']
        )
        if user:
            login(request, user)
            return redirect('home')
        else:
            error = "Invalid username or password"

    return render(request, "login.html", {"error": error})


def logout_view(request):
    logout(request)
    return redirect("login")

# ====== HOME / TIMELINE / EXPLORE ======

def home(request):
    posts = AnimePost.objects.filter(is_approved=True).order_by('-created_at')
    if not request.user.is_authenticated:
        return render(request, 'home.html', {'posts': posts})
    return render(request, 'home.html', {'posts': posts})

@login_required(login_url='login')
def timeline(request):
    following_users = [f.following for f in request.user.following.all()]
    posts = AnimePost.objects.filter(author__in=following_users).order_by("-created_at")
    return render(request,"timeline.html",{"posts":posts})

@login_required(login_url='login')
def explore(request):
    trending = AnimePost.objects.annotate(num_likes=Count('likes')).order_by('-num_likes')[:12]
    return render(request, "explore.html", {"trending": trending})

# ====== POST CRUD ======
@login_required(login_url='login')
def post_detail(request,post_id):
    post = get_object_or_404(AnimePost,id=post_id)
    comments = post.comments.filter(parent__isnull=True).order_by("-created_at")
    if request.method=="POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment=form.save(commit=False)
            comment.author=request.user
            comment.post=post
            comment.save()
            return redirect(f"/post/{post.id}/")
    else:
        form = CommentForm()
    return render(request,"post_detail.html",{"post":post,"comments":comments,"form":form})


@login_required(login_url='login')
def create_post(request):
    if request.method == "POST":
        form = AnimePostForm(request.POST, request.FILES)

        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()

            return redirect('home')
        else:
            print(form.errors)

    else:
        form = AnimePostForm()

    return render(request, 'create_post.html', {'form': form})



@login_required(login_url='login')
def edit_post(request,post_id):
    post = get_object_or_404(AnimePost,id=post_id,author=request.user)
    if request.method=="POST":
        form = AnimePostForm(request.POST,request.FILES,instance=post)
        if form.is_valid():
            form.save()
            return redirect(f"/post/{post.id}/")
    else:
        form = AnimePostForm(instance=post)
    return render(request,"edit_post.html",{"form":form})

@login_required(login_url='login')
def delete_post(request,post_id):
    post = get_object_or_404(AnimePost,id=post_id,author=request.user)
    post.delete()
    return redirect("home")

# ====== LIKE ======
@login_required(login_url='login')
def like_post(request,post_id):
    post = get_object_or_404(AnimePost,id=post_id)
    like, created = Like.objects.get_or_create(user=request.user,post=post)
    if not created:
        like.delete()
    return redirect(f"/post/{post.id}/")

# ====== FOLLOW ======
@login_required(login_url='login')
def follow_user(request,user_id):
    target = get_object_or_404(User,id=user_id)
    follow, created = Follow.objects.get_or_create(follower=request.user,following=target)
    if not created:
        follow.delete()
    return redirect(f"/profile/{target.id}/")

# ====== PROFILE ======
@login_required(login_url='login')
def profile_view(request,user_id):
    user = get_object_or_404(User, id=user_id)
    user_profile, created = UserProfile.objects.get_or_create(user=user)  # Auto-create if doesn't exist
    posts = AnimePost.objects.filter(author=user)
    is_following = Follow.objects.filter(follower=request.user, following=user).exists()
    return render(request, "profile.html", {"user_profile": user_profile, "posts": posts, "is_following": is_following})

@login_required(login_url='login')
def edit_profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)  # Auto-create if doesn't exist
    if request.method=="POST":
        form = UserProfileForm(request.POST,request.FILES,instance=profile)
        if form.is_valid():
            form.save()
            return redirect(f"/profile/{request.user.id}/")
    else:
        form = UserProfileForm(instance=profile)
    return render(request,"edit_profile.html",{"form":form})

# ====== SEARCH ======
@login_required(login_url='login')
def search_posts(request):
    query = request.GET.get("q")
    results = AnimePost.objects.filter(Q(title__icontains=query)|Q(description__icontains=query)|Q(genre__icontains=query))
    return render(request,"search_results.html",{"results":results,"query":query})
