# ADR-019: Token Refresh Strategy â€” Rotation vs Sliding Expiry

**Date:**  
**Status:** Accepted  
**Authors:** Anil Sharma, Rohan Mehra

## Decision

Use **refresh token rotation** where each refresh generates a new refresh token and invalidates the old one.

## Context

Access tokens expire in 15 minutes. We need a way to maintain sessions without forcing re-login. Must balance UX with security (stolen refresh tokens).

## Options Considered

| Strategy | Security | UX | Complexity |
|---|---|---|---|
| Long-lived access tokens | Poor | Good | Low |
| Sliding window refresh | Medium | Good | Low |
| Refresh token rotation | High | Good | Medium |
| Short session + re-auth | High | Poor | Low |

## Rationale

- Rotation ensures each refresh token is single-use
- If a rotated token is reused, it signals theft and the entire family can be revoked
- Standard practice recommended by OAuth 2.0 security best practices

## Consequences

- Server must store refresh token state (not stateless)
- Token family tracking adds complexity
- Must handle race conditions in concurrent refresh requests
