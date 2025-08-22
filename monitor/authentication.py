from rest_framework import authentication, exceptions
from django.conf import settings

class ApiKeyAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        api_key = request.headers.get('Authorization')
        if not api_key:
            raise exceptions.AuthenticationFailed('API key required')

        # Expected header format: "Api-Key your-key"
        try:
            prefix, key = api_key.split(' ', 1)
        except ValueError:
            raise exceptions.AuthenticationFailed('Invalid API key header format')

        if prefix != 'Api-Key' or key != getattr(settings, 'API_KEY', ''):
            raise exceptions.AuthenticationFailed('Invalid API key')

        return (None, None)
