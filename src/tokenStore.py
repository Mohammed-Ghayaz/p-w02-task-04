""""""
Token Store — persistence layer for token metadata.

This code WORKS correctly. All tests pass.
Your job is to REFACTOR it — improve quality without breaking functionality.
""""""

import time
from typing import Dict, List, Optional


class TokenStore:
    \"\"\"In-memory token metadata store.\"\"\"

    def __init__(self):
        self.tokens: Dict[str, Dict] = {}
        self.audit_log: List[Dict] = []

    def store_token_metadata(self, token_id: str, user_id: str,
                              token_type: str, expires_at: int) -> None:
        \"\"\"Store metadata about a generated token.\"\"\"
        self.tokens[token_id] = {
            'user_id': user_id,
            'token_type': token_type,
            'created_at': int(time.time()),
            'expires_at': expires_at,
            'revoked': False
        }
        self.audit_log.append({
            'action': 'token_created',
            'token_id': token_id,
            'user_id': user_id,
            'timestamp': int(time.time())
        })

    def revoke_token_metadata(self, token_id: str) -> bool:
        \"\"\"Mark a token as revoked.\"\"\"
        if token_id in self.tokens:
            self.tokens[token_id]['revoked'] = True
            self.audit_log.append({
                'action': 'token_revoked',
                'token_id': token_id,
                'timestamp': int(time.time())
            })
            return True
        return False

    def is_token_valid(self, token_id: str) -> bool:
        \"\"\"Check if a token exists, is not revoked, and is not expired.\"\"\"
        token = self.tokens.get(token_id)
        if not token:
            return False
        if token['revoked']:
            return False
        if token['expires_at'] < int(time.time()):
            return False
        return True

    def get_user_tokens(self, user_id: str) -> List[Dict]:
        \"\"\"Get all tokens for a specific user.\"\"\"
        return [
            {**meta, 'token_id': tid}
            for tid, meta in self.tokens.items()
            if meta['user_id'] == user_id
        ]

    def cleanup_expired(self) -> int:
        \"\"\"Remove expired tokens from store. Returns count of removed tokens.\"\"\"
        now = int(time.time())
        expired = [tid for tid, meta in self.tokens.items() if meta['expires_at'] < now]
        for tid in expired:
            del self.tokens[tid]
        return len(expired)

    def get_audit_log(self, limit: int = 100) -> List[Dict]:
        \"\"\"Return recent audit log entries.\"\"\"
        return self.audit_log[-limit:]
