from django.urls import path
from . import views

urlpatterns = [

    # Admin login page (shows first when accessing /cpanel/)
    path("", views.admin_login, name="cpanel_login"),

    # ===== DASHBOARD =====
    path("dashboard/", views.dashboard, name="cpanel_dashboard"),

    # ===== USERS =====
    path("users/", views.manage_users, name="cpanel_users"),
    path("users/<int:user_id>/", views.view_user, name="cpanel_user_detail"),
    path("users/<int:user_id>/delete/", views.delete_user, name="cpanel_user_delete"),
    path("users/<int:user_id>/toggle-active/", views.toggle_user_active, name="cpanel_user_toggle_active"),
    path("users/<int:user_id>/toggle-admin/", views.toggle_user_admin, name="cpanel_user_toggle_admin"),

    # ===== POSTS =====
    path("posts/", views.manage_posts, name="cpanel_posts"),
    path("posts/<int:post_id>/", views.view_post_admin, name="cpanel_post_detail"),
    path("posts/<int:post_id>/approve/", views.approve_post, name="cpanel_post_approve"),
    path("posts/<int:post_id>/unapprove/", views.unapprove_post, name="cpanel_post_unapprove"),
    path("posts/<int:post_id>/toggle-feature/", views.toggle_feature_post, name="cpanel_post_toggle_feature"),
    path("posts/<int:post_id>/delete/", views.delete_post, name="cpanel_post_delete"),

    # ===== COMMENTS =====
    path("comments/", views.manage_comments, name="cpanel_comments"),
    path("comments/<int:comment_id>/delete/", views.delete_comment, name="cpanel_comment_delete"),
    path("comments/<int:comment_id>/ban-author/", views.ban_comment_author, name="cpanel_comment_ban_author"),
]
