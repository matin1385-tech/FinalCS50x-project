from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('follow-json/<str:username>/', views.follow_json, name='follow_post_json'),
    path('like-json/<int:post_id>/', views.like_post_json, name='like_post_json'),
    path('comment-json/<int:post_id>/', views.add_comment_json, name='add_comment_json'),
    path('chat/<str:username>/', views.chat_view, name='chat'),
    path('chat/', views.chat_view, name='chat'),
    path('send-message-json/<str:username>/', views.send_message_json, name='send_message_json'),
    path('profile-json/<str:username>/', views.profile_json, name='profile_json'),
]
