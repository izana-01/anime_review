from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Create your models here.



GENRE_CHOICES = [
    ("Action","Action"),("Adventure","Adventure"),("Comedy","Comedy"),
    ("Drama","Drama"),("Fantasy","Fantasy"),("Horror","Horror"),
    ("Sci-Fi","Sci-Fi"),("Romance","Romance"),("Slice of Life","Slice of Life"),
    ("Mystery","Mystery"),
]

class UserProfile(models.Model):
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name="userprofile")
    avatar = models.ImageField(upload_to="avatars/",blank=True,null=True)
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    def follower_count(self):
        return self.user.followers.count()
    def following_count(self):
        return self.user.following.count()
    def __str__(self):
        return f"{self.user.username} Profile"

class AnimePost(models.Model):
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="posts"
    )

    title = models.CharField(max_length=255)
    cover_image = models.ImageField(upload_to="covers/", blank=True, null=True)
    description = models.TextField()
    genre = models.CharField(max_length=50, choices=GENRE_CHOICES)
    release_year = models.PositiveIntegerField()
    rating = models.DecimalField(max_digits=3, decimal_places=1)
    review = models.TextField(blank=True)
    recommended = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def like_count(self):
        return self.likes.count()

    @property
    def comment_count(self):
        return self.comments.filter(parent__isnull=True).count()

    def __str__(self):
        return f"{self.title} by {self.author.username}"


class Like(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name="likes")
    post = models.ForeignKey(AnimePost,on_delete=models.CASCADE,related_name="likes")
    created_at = models.DateTimeField(default=timezone.now)
    class Meta:
        unique_together = ("user","post")
    def __str__(self):
        return f"{self.user.username} likes {self.post.title}"

class Comment(models.Model):
    post = models.ForeignKey(AnimePost,on_delete=models.CASCADE,related_name="comments")
    author = models.ForeignKey(User,on_delete=models.CASCADE,related_name="comments")
    parent = models.ForeignKey("self",on_delete=models.CASCADE,null=True,blank=True,related_name="replies")
    content = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    def reply_count(self):
        return self.replies.count()
    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"

class Follow(models.Model):
    follower = models.ForeignKey(User,on_delete=models.CASCADE,related_name="following")
    following = models.ForeignKey(User,on_delete=models.CASCADE,related_name="followers")
    created_at = models.DateTimeField(default=timezone.now)
    class Meta:
        unique_together = ("follower","following")
    def __str__(self):
        return f"{self.follower.username} follows {self.following.username}"
