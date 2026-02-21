# PLATFORM-2858: Refactor JWT token lifecycle service
# Changing code (Ghayaz)
**Status:** In Progress · **Priority:** Medium
**Sprint:** Sprint 24 · **Story Points:** 5
**Reporter:** Priya Menon (Auth Team Lead) · **Assignee:** You (Intern)
**Due:** End of sprint (Friday)
**Labels:** `backend`, `security`, `python`, `refactor`
**Task Type:** Code Maintenance

---

## Description

The JWT token service **works correctly** — all tests pass. However, the code has quality issues that make it hard to maintain. Your task is to refactor it without breaking any existing tests.

## What Needs Improvement

Look for `# TODO (code review):` comments. Key issues:
- Token expiry uses magic numbers (3600, 86400) without explanation
- No type hints on any function parameters or return values
- `refresh_token()` method does too many things (validate + revoke + generate)
- Token blacklist stored in a plain list (O(n) lookup, should be a set)
- No docstrings on public methods
- Error messages are vague (`Invalid token` for 5 different failure modes)

## Acceptance Criteria

- [ ] All `# TODO (code review):` items addressed
- [ ] Magic numbers replaced with named constants
- [ ] Type hints added to all public methods
- [ ] `refresh_token()` split into focused helper methods
- [ ] Token blacklist uses O(1) lookup structure
- [ ] Specific error messages for each failure mode
- [ ] All existing tests still pass
