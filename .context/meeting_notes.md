# Meeting Notes — Sprint 24 Planning

**Date:** Feb 17, 2026  
**Attendees:** Anil (Security Lead), Rohan, Divya, Intern

---

## Token Refresh Service

- **Anil:** Users are complaining about being logged out every 15 minutes. We need refresh tokens ASAP. @Intern, Rohan's code is in the repo — PLATFORM-2858 is yours.

- **Rohan:** The JWT generation works but there's a bug in expiry validation — I'm comparing timestamps in the wrong order. Also the rotation logic doesn't remove the old token from the store, so old tokens still work.

- **Divya:** Reuse detection is important for security. If someone uses an already-rotated refresh token, we should revoke the whole token family.

## Action Items

- [ ] @Intern — Fix token refresh service (PLATFORM-2858)
- [ ] @Rohan — Code review when PR is ready
- [ ] @Anil — Security review before deployment
