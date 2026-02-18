# 🦊 GitLab Bug Bounty - Quick Reference

## ✅ CONFIRMED SCOPE

Based on HackerOne program (https://hackerone.com/gitlab):

**IN SCOPE:**
- `gitlab.com` - Main application
- `*.gitlab.com` - All subdomains
- Self-hosted GitLab instances (your own)
- GitLab Runner
- GitLab Pages

**OUT OF SCOPE:**
- `about.gitlab.com` - Marketing site
- Customer instances (without permission)
- DoS/DDoS attacks
- Physical attacks
- Social engineering
- Spam/automated abuse

## 🎯 HIGH-VALUE TARGETS

1. **Authentication & Authorization**
   - OAuth flows (`/oauth/`)
   - API tokens
   - Session management
   - 2FA bypass

2. **API Endpoints**
   - REST API (`/api/v4/`)
   - GraphQL (`/api/graphql`)
   - Webhooks
   - CI/CD integrations

3. **File Handling**
   - File uploads
   - Git import
   - Repository operations
   - Artifacts

4. **Integrations**
   - SSRF in webhooks
   - External service integrations
   - Import/Export features

## 🔍 RECONNAISSANCE COMPLETED

✅ Subdomain enumeration: `gitlab_subdomain_hunter.py`
✅ API discovery: `gitlab_api_discovery.py`
⏳ Pending: Network scanning with EvasionIPS

## 🛠️ ATTACK VECTORS TO TEST

### 1. IDOR (Insecure Direct Object References)
```bash
# Test project access
GET /api/v4/projects/1
GET /api/v4/projects/2
# Try accessing projects you shouldn't have access to
```

### 2. GraphQL Introspection
```graphql
{
  __schema {
    types {
      name
      fields {
        name
      }
    }
  }
}
```

### 3. SSRF in Webhooks
```
POST /api/v4/projects/{id}/hooks
{
  "url": "http://169.254.169.254/latest/meta-data/",
  "push_events": true
}
```

### 4. File Upload Bypass
- SVG with XSS payload
- Path traversal in filename
- Content-Type mismatch

## 📊 BOUNTY RANGES

- **Critical**: $3,000 - $12,000
- **High**: $1,000 - $5,000  
- **Medium**: $500 - $2,000
- **Low**: $100 - $500

## 🚨 TESTING RULES

**ALWAYS:**
- Test on your own account/projects
- Respect rate limits
- Document everything
- Report responsibly

**NEVER:**
- Access other users' data without permission
- DoS/spam
- Modify production data you don't own
- Social engineer GitLab employees

## 📝 CURRENT STATUS

- [x] Scope confirmed
- [x] Subdomain enumeration running
- [x] API discovery tool ready
- [ ] Network scanning (next)
- [ ] Vulnerability testing (after confirmation)

## 💡 NEXT ACTIONS

1. Wait for subdomain results
2. Run API discovery
3. Use EvasionIPS for network scan
4. Begin targeted testing on confirmed in-scope targets

**Remember**: We break small walls to find doors, then ASK before breaking the door! 🚪
