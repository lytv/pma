---
tags: [auth]
summary: auth implementation decisions and patterns
relevantTo: [auth]
importance: 0.7
relatedFiles: []
usageStats:
  loaded: 0
  referenced: 0
  successfulFeatures: 0
---
# auth

### Implemented dual-token JWT strategy (access + refresh tokens) with different expiration times (2026-01-15)
- **Context:** Needed secure session management without requiring re-login on every page refresh
- **Why:** Access tokens have short expiry (15-30 min) for security, refresh tokens have longer expiry (7-30 days) for convenience. Refresh endpoint generates new access tokens without password re-entry
- **Rejected:** Single long-lived JWT was rejected - high security risk if compromised. Session storage on server was rejected - doesn't scale across multiple servers
- **Trade-offs:** More complex token management but better security/UX balance. Requires refresh endpoint implementation
- **Breaking if changed:** Changing to single-token approach would require either reduced security or poor UX

#### [Pattern] OAuth 2.0 implementation with separate /authorize and /callback endpoints using state parameter (2026-01-15)
- **Problem solved:** Implementing social login (Google, GitHub, Microsoft) alongside email/password auth
- **Why this works:** Standard OAuth 2.0 flow separates initiation from callback. State parameter prevents CSRF attacks by validating the request originated from our app
- **Trade-offs:** Requires storing state in session/DB between authorize and callback, but provides standard-compliant secure OAuth

#### [Gotcha] Rate limiting must be applied to auth endpoints specifically to prevent brute force attacks (2026-01-15)
- **Situation:** Login and registration endpoints are prime targets for password cracking and enumeration
- **Root cause:** Generic rate limiting on all endpoints isn't sufficient. Auth endpoints need stricter limits (e.g., 5 attempts/minute for login, 3 for register) to slow down attacks while not blocking legitimate users
- **How to avoid:** Adds complexity but essential for security. Requires careful tuning to balance security vs usability