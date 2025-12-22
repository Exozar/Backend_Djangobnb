from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from .models import Conversation, ConversationMessage
from .serializers import ConversationDetailSerializer, ConversationListSerializer, ConversationMessageSerializer

from useraccount.models import User


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def conversations_list(request):
    conversations = request.user.conversations.all().order_by('-modified_at')
    serializer = ConversationListSerializer(conversations, many=True)

    return JsonResponse(serializer.data, safe=False)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def conversation_start(request):
    other_user_id = request.data.get('user_id') or request.data.get('userId')
    if not other_user_id:
        return JsonResponse({'detail': 'user_id is required'}, status=400)

    other_user = get_object_or_404(User, pk=other_user_id)
    if other_user == request.user:
        return JsonResponse({'detail': 'Cannot start a conversation with yourself'}, status=400)

    existing = (
        Conversation.objects.filter(users=request.user)
        .filter(users=other_user)
        .distinct()
        .first()
    )

    if existing:
        serializer = ConversationDetailSerializer(existing, many=False)
        return JsonResponse(serializer.data, safe=False)

    conversation = Conversation.objects.create()
    conversation.users.add(request.user, other_user)

    serializer = ConversationDetailSerializer(conversation, many=False)
    return JsonResponse(serializer.data, safe=False)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def conversation_detail(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id, users=request.user)
    serializer = ConversationDetailSerializer(conversation, many=False)
    return JsonResponse(serializer.data, safe=False)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def conversation_send(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id, users=request.user)

    body = (request.data.get('body') or '').strip()
    if not body:
        return JsonResponse({'detail': 'body is required'}, status=400)

    sent_to_id = request.data.get('sent_to') or request.data.get('sent_to_id')
    if sent_to_id:
        sent_to = get_object_or_404(User, pk=sent_to_id)
        if not conversation.users.filter(id=sent_to.id).exists():
            return JsonResponse({'detail': 'sent_to must be a user in this conversation'}, status=400)
    else:
        sent_to = conversation.users.exclude(id=request.user.id).first()
        if not sent_to:
            return JsonResponse({'detail': 'No recipient found for this conversation'}, status=400)

    message = ConversationMessage.objects.create(
        conversation=conversation,
        body=body,
        sent_to=sent_to,
        created_by=request.user,
    )

    conversation.save()

    serializer = ConversationMessageSerializer(message, many=False)
    return JsonResponse(serializer.data, safe=False)
