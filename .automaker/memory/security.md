---
tags: [security]
summary: security implementation decisions and patterns
relevantTo: [security]
importance: 0.7
relatedFiles: []
usageStats:
  loaded: 0
  referenced: 0
  successfulFeatures: 0
---
# security

### Password hashing using bcrypt via Passlib instead of plain hashing or other algorithms (2026-01-15)
- **Context:** Storing user passwords securely in database
- **Why:** bcrypt is industry standard, includes salt automatically, and is computationally expensive to prevent brute force. Passlib provides Python bindings with security updates
- **Rejected:** MD5/SHA256 was rejected - too fast, vulnerable to rainbow tables. PBKDF2 was rejected - bcrypt is more widely adopted and reviewed
- **Trade-offs:** bcrypt is slower than fast hashes but this is intentional for security. Trade-off is worth it for password storage
- **Breaking if changed:** Switching to fast hash algorithms would make password database breaches catastrophic