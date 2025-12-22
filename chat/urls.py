from django.urls import path
 
 
from . import api
 
 
urlpatterns = [
    path('', api.conversations_list, name='api_conversations_list'),
    path('start/', api.conversation_start, name='api_conversation_start'),
    path('<uuid:conversation_id>/', api.conversation_detail, name='api_conversation_detail'),
    path('<uuid:conversation_id>/send/', api.conversation_send, name='api_conversation_send'),
]
