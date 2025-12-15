from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import AnimePost, Comment, UserProfile

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ("username","email","password1","password2")

class AnimePostForm(forms.ModelForm):
    class Meta:
        model = AnimePost
        fields = [
            'title',
            'cover_image',
            'description',
            'genre',
            'release_year',
            'rating',
            'review',
            'recommended'
        ]
        widgets = {
            'genre': forms.Select(attrs={'class': 'w-full px-4 py-2 rounded bg-gray-800 border border-gray-700 focus:outline-none focus:ring-2 focus:ring-pink-500'}),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("content",)
        widgets = {"content":forms.Textarea(attrs={"rows":2,"placeholder":"Add a comment..."})}

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ("avatar","bio")
