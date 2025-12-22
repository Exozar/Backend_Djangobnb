from django.contrib.auth.models import AnonymousUser
from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware
from urllib.parse import parse_qs

from rest_framework_simplejwt.tokens import AccessToken

from useraccount.models import User




@database_sync_to_async
def get_user(token_key):
    try:
        if not token_key:
            return AnonymousUser()
        token = AccessToken(token_key)
        user_id = token.payload['user_id']
        return User.objects.get(pk=user_id)
    except Exception as e:
        return AnonymousUser()




class TokenAuthMiddleware(BaseMiddleware):
    def __init__(self, inner):
        self.inner = inner
   
    async def __call__(self, scope, receive, send):
        raw_qs = scope.get('query_string', b'').decode('utf-8')
        query = parse_qs(raw_qs)
        token_key = (query.get('token') or [None])[0]
        scope['user'] = await get_user(token_key)
        return await super().__call__(scope, receive, send)
