""""""
JWT Token Service — handles token generation, validation, and refresh.

This code WORKS correctly. All tests pass.
Your job is to REFACTOR it — improve quality without breaking functionality.
""""""

import hashlib
import time
import json
import base64
import hmac

SECRET_KEY = 'your-secret-key-change-in-production'

class TokenService:
    def __init__(self):
        self.blacklist = []  # TODO (code review): This is a list — checking membership
        # is O(n). For a production service handling millions of tokens,
        # this should be a set or use Redis for O(1) lookup.
        self.refresh_tokens = {}
        self.token_count = 0

    # TODO (code review): No type hints on any method. Add parameter types
    # and return types (e.g., def generate_token(self, user_id: str, role: str) -> str)
    def generate_token(self, user_id, role, extra_claims=None):
        # TODO (code review): Magic number 3600. What does it mean?
        # Extract to a named constant like ACCESS_TOKEN_EXPIRY_SECONDS = 3600
        now = int(time.time())
        payload = {
            'sub': user_id,
            'role': role,
            'iat': now,
            'exp': now + 3600
        }
        if extra_claims:
            payload.update(extra_claims)

        header = base64.urlsafe_b64encode(json.dumps({'alg': 'HS256', 'typ': 'JWT'}).encode()).decode().rstrip('=')
        body = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip('=')
        sig = hmac.new(SECRET_KEY.encode(), f'{header}.{body}'.encode(), hashlib.sha256).hexdigest()[:16]

        self.token_count += 1
        return f'{header}.{body}.{sig}'

    def validate_token(self, token):
        # TODO (code review): Returns None for invalid tokens with no indication
        # of WHY validation failed (expired? malformed? blacklisted? bad signature?).
        # Raise specific exceptions or return an error object with reason.
        if not token or not isinstance(token, str):
            return None
        if token in self.blacklist:
            return None

        parts = token.split('.')
        if len(parts) != 3:
            return None

        try:
            padding = '=' * (4 - len(parts[1]) % 4)
            payload = json.loads(base64.urlsafe_b64decode(parts[1] + padding))
        except Exception:
            return None

        if payload.get('exp', 0) < int(time.time()):
            return None

        return payload

    # TODO (code review): This method does THREE things: validates the old token,
    # revokes it, and generates a new one. Split into smaller methods:
    # _validate_refresh_request(), _revoke_old_token(), _issue_new_tokens()
    def refresh_token(self, refresh_token_str):
        if refresh_token_str not in self.refresh_tokens:
            return None

        user_data = self.refresh_tokens[refresh_token_str]

        if user_data.get('expires_at', 0) < int(time.time()):
            del self.refresh_tokens[refresh_token_str]
            return None

        # Revoke old refresh token
        del self.refresh_tokens[refresh_token_str]

        # Generate new tokens
        access_token = self.generate_token(user_data['user_id'], user_data['role'])
        new_refresh = self._create_refresh_token(user_data['user_id'], user_data['role'])

        # Blacklist old access token if provided
        if user_data.get('access_token'):
            self.blacklist.append(user_data['access_token'])

        return {
            'access_token': access_token,
            'refresh_token': new_refresh,
            'expires_in': 3600  # TODO (code review): Same magic number as in generate_token
        }

    def _create_refresh_token(self, user_id, role):
        token_str = hashlib.sha256(f'{user_id}{time.time()}'.encode()).hexdigest()
        # TODO (code review): Magic number 86400. Is this 24 hours? 
        # Use a named constant like REFRESH_TOKEN_EXPIRY_SECONDS = 86400
        self.refresh_tokens[token_str] = {
            'user_id': user_id,
            'role': role,
            'expires_at': int(time.time()) + 86400
        }
        return token_str

    def revoke_token(self, token):
        self.blacklist.append(token)

    def get_stats(self):
        return {
            'tokens_generated': self.token_count,
            'active_refresh_tokens': len(self.refresh_tokens),
            'blacklisted_tokens': len(self.blacklist)
        }
