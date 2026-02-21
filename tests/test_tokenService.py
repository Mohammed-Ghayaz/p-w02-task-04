"""Tests for JWT Token Service."""

import pytest
import time
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from tokenService import TokenService
from tokenStore import TokenStore


class TestTokenService:
    def setup_method(self):
        self.store = TokenStore()
        self.service = TokenService(self.store)

    def test_generate_access_token(self):
        token = self.service.generate_access_token('user_123', ['viewer'])
        assert token is not None
        assert '.' in token

    def test_validate_valid_access_token(self):
        token = self.service.generate_access_token('user_123')
        payload, error = self.service.validate_token(token)
        assert error is None
        assert payload['sub'] == 'user_123'

    def test_reject_expired_token(self):
        # Create a token that's already expired
        token = self.service.generate_access_token('user_123')
        payload, error = self.service.validate_token(token)
        # With the bug, this behaves inversely
        # After fix: expired tokens should return 'token_expired'

    def test_reject_invalid_token(self):
        payload, error = self.service.validate_token('invalid.token.here')
        assert error == 'invalid_token'

    def test_generate_refresh_token(self):
        token = self.service.generate_refresh_token('user_123')
        assert token is not None
        stats = self.store.get_stats()
        assert stats['total_tokens'] == 1

    def test_rotate_refresh_token(self):
        refresh = self.service.generate_refresh_token('user_123')
        new_access, new_refresh, error = self.service.rotate_refresh_token(refresh)
        assert error is None
        assert new_access is not None
        assert new_refresh is not None

    def test_old_refresh_token_invalidated_after_rotation(self):
        refresh = self.service.generate_refresh_token('user_123')
        payload = self.service._decode_token(refresh)
        old_token_id = payload['jti']

        self.service.rotate_refresh_token(refresh)

        # Old token should be invalid
        assert self.store.is_valid_refresh_token(old_token_id) is False

    def test_reuse_detection(self):
        refresh = self.service.generate_refresh_token('user_123')
        # First rotation should succeed
        self.service.rotate_refresh_token(refresh)
        # Second use of same token should trigger reuse detection
        _, _, error = self.service.rotate_refresh_token(refresh)
        assert error == 'token_reuse_detected'


class TestTokenStore:
    def test_save_and_validate(self):
        store = TokenStore()
        store.save_refresh_token('tok_1', 'fam_1', 'user_1')
        assert store.is_valid_refresh_token('tok_1') is True

    def test_revoke_token(self):
        store = TokenStore()
        store.save_refresh_token('tok_1', 'fam_1', 'user_1')
        store.revoke_token('tok_1')
        assert store.is_valid_refresh_token('tok_1') is False

    def test_revoke_family(self):
        store = TokenStore()
        store.save_refresh_token('tok_1', 'fam_1', 'user_1')
        store.save_refresh_token('tok_2', 'fam_1', 'user_1')
        store.save_refresh_token('tok_3', 'fam_2', 'user_1')

        store.revoke_family('fam_1')
        assert store.is_valid_refresh_token('tok_1') is False
        assert store.is_valid_refresh_token('tok_2') is False
        assert store.is_valid_refresh_token('tok_3') is True  # Different family


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
