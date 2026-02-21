# PR #401 Review — JWT Token Service (by Rohan Mehra)

## Reviewer: Anil Sharma (Security Lead) — Feb 14, 2026

---

**Overall:** Needs critical security fixes.

### `tokenService.py`

> **Line 28** — `validate_token`:  
> Your expiry check is `exp > current_time` but it should be `exp < current_time` to detect expired tokens. Currently, valid tokens are rejected and expired ones are accepted.

> **Line 52** — `rotate_refresh_token`:  
> You create a new refresh token but never invalidate the old one. Both old and new tokens remain valid, defeating the purpose of rotation.

### `tokenStore.py`

> **Line 19** — `revoke_family`:  
> This is supposed to revoke all tokens in a family, but you're only revoking the specific token ID, not the entire family group.

---

**Rohan Mehra** — Feb 15, 2026

> The expiry comparison is embarrassing — classic off-by-one in logic. The rotation fix should be straightforward.
