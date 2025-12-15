from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.db.models import Count
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.views.decorators.http import require_http_methods

from anime.models import AnimePost, Comment, Like


# ===== ADMIN CHECK =====
def admin_required(view_func):
    return user_passes_test(lambda u: u.is_authenticated and u.is_superuser)(view_func)


# ===== ADMIN LOGIN =====
# Hardcoded manual admin credentials for quick testing/development
MANUAL_ADMIN_USERNAME = "admin"
MANUAL_ADMIN_PASSWORD = "aniruddh.29"


@require_http_methods(["GET", "POST"])
def admin_login(request):
    # If already logged in as superuser, redirect to dashboard
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('cpanel_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # Check if credentials match the hardcoded manual admin
        if username == MANUAL_ADMIN_USERNAME and password == MANUAL_ADMIN_PASSWORD:
            # Get or create the superuser account
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'is_active': True,
                    'is_staff': True,
                    'is_superuser': True,
                }
            )
            # Ensure the user is marked as superuser/staff
            if not user.is_superuser:
                user.is_superuser = True
                user.is_staff = True
                user.is_active = True
                user.save()
            
            # Log in the user (success message will show on dashboard, not here)
            user.backend = 'django.contrib.auth.backends.ModelBackend'
            login(request, user)
            return redirect('cpanel_dashboard')
        else:
            # Try Django auth as fallback (for real user accounts)
            user = authenticate(request, username=username, password=password)
            if user is not None and user.is_superuser:
                user.backend = 'django.contrib.auth.backends.ModelBackend'
                login(request, user)
                return redirect('cpanel_dashboard')
            else:
                messages.error(request, "Invalid admin credentials.")
    
    # Clear any leftover messages when showing the login page
    list(messages.get_messages(request))
    
    return render(request, 'cpanel/admin_login.html')


# ===== DASHBOARD =====
@login_required
@admin_required
def dashboard(request):
    total_users = User.objects.count()
    total_posts = AnimePost.objects.count()
    total_comments = Comment.objects.count()
    total_likes = Like.objects.count()

    users = (
        User.objects
        .annotate(
            post_count=Count('posts', distinct=True),
            comment_count=Count('comments', distinct=True),
            like_count=Count('likes', distinct=True),
        )
        .order_by('-post_count')[:200]
    )

    posts = (
        AnimePost.objects
        .select_related('author')
        .annotate(
            comment_count=Count('comments', distinct=True),
            like_count=Count('likes', distinct=True),
        )
        .order_by('-created_at')[:200]
    )

    comments = (
        Comment.objects
        .select_related('author', 'post')
        .order_by('-created_at')[:200]
    )

    recent_posts = AnimePost.objects.select_related('author').order_by('-created_at')[:8]
    recent_comments = Comment.objects.select_related('author', 'post').order_by('-created_at')[:8]

    return render(request, "cpanel/dashboard.html", {
        "total_users": total_users,
        "total_posts": total_posts,
        "total_comments": total_comments,
        "total_likes": total_likes,
        "users": users,
        "posts": posts,
        "comments": comments,
        "recent_posts": recent_posts,
        "recent_comments": recent_comments,
    })


# ===== USERS MANAGEMENT =====
@login_required
@admin_required
def manage_users(request):
    users = User.objects.annotate(
        post_count=Count('posts', distinct=True)
    )
    return render(request, "cpanel/users.html", {"users": users})


@login_required
@admin_required
def view_user(request, user_id):
    user = get_object_or_404(User, id=user_id)

    posts = AnimePost.objects.filter(author=user).order_by('-created_at')
    comments = Comment.objects.filter(author=user).order_by('-created_at')
    likes = Like.objects.filter(user=user).select_related('post')

    return render(request, "cpanel/user_detail.html", {
        "user_obj": user,
        "posts": posts,
        "comments": comments,
        "likes": likes
    })


@login_required
@admin_required
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_superuser:
        messages.error(request, "Cannot delete superuser.")
        return redirect("cpanel_users")
    user.delete()
    messages.success(request, "User deleted successfully.")
    return redirect("cpanel_users")


@login_required
@admin_required
def toggle_user_active(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_superuser:
        messages.error(request, "Cannot modify superuser.")
        return redirect("cpanel_users")

    user.is_active = not user.is_active
    user.save()
    messages.success(request, "User status updated.")
    return redirect("cpanel_users")


@login_required
@admin_required
def toggle_user_admin(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user == request.user:
        messages.error(request, "You cannot modify yourself.")
        return redirect("cpanel_users")

    user.is_staff = not user.is_staff
    user.is_superuser = user.is_staff
    user.save()
    messages.success(request, "Admin status updated.")
    return redirect("cpanel_users")


# ===== POSTS MANAGEMENT =====
@login_required
@admin_required
def manage_posts(request):
    posts = AnimePost.objects.select_related('author').order_by("-created_at")
    return render(request, "cpanel/posts.html", {"posts": posts})


@login_required
@admin_required
def approve_post(request, post_id):
    post = get_object_or_404(AnimePost, id=post_id)
    post.is_approved = True
    post.save()
    messages.success(request, "Post approved.")
    return redirect("cpanel_posts")


@login_required
@admin_required
def unapprove_post(request, post_id):
    post = get_object_or_404(AnimePost, id=post_id)
    post.is_approved = False
    post.save()
    messages.success(request, "Post unapproved.")
    return redirect("cpanel_posts")


@login_required
@admin_required
def toggle_feature_post(request, post_id):
    post = get_object_or_404(AnimePost, id=post_id)
    post.recommended = not post.recommended
    post.save()
    messages.success(request, "Post feature toggled.")
    return redirect("cpanel_posts")


@login_required
@admin_required
def view_post_admin(request, post_id):
    post = get_object_or_404(
        AnimePost.objects.select_related('author'),
        id=post_id
    )
    comments = post.comments.select_related('author').order_by('-created_at')
    likes = post.likes.select_related('user')

    return render(request, "cpanel/post_detail.html", {
        "post": post,
        "comments": comments,
        "likes": likes
    })


@login_required
@admin_required
def delete_post(request, post_id):
    post = get_object_or_404(AnimePost, id=post_id)
    post.delete()
    messages.success(request, "Post deleted.")
    return redirect("cpanel_posts")


# ===== COMMENTS MANAGEMENT =====
@login_required
@admin_required
def manage_comments(request):
    comments = Comment.objects.select_related('author', 'post').order_by("-created_at")
    return render(request, "cpanel/comments.html", {"comments": comments})


@login_required
@admin_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    comment.delete()
    messages.success(request, "Comment deleted.")
    return redirect("cpanel_comments")


@login_required
@admin_required
def ban_comment_author(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    user = comment.author

    if user.is_superuser:
        messages.error(request, "Cannot ban superuser.")
        return redirect("cpanel_comments")

    user.is_active = False
    user.save()
    messages.success(request, "User has been deactivated.")
    return redirect("cpanel_comments")

