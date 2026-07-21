# HELP Developer Guide

**App #12** | Mutual Aid Tracking Core | **Blue Accent #2563eb**

## 📋 Architectural Mandates & System Overview

The HELP (Mutual Aid Tracking) system implements a **zero-custody**, **geographically-isolated** coordination platform for community mutual aid networks. It operates as a **transient indexer** with cryptographic export capabilities to user-controlled enclaves.

### Core Vectors
- **COMS (Coordination Management System)**: Tracks aid requests and peer commitments
- **POMS (Peer Operations Management System)**: Manages decentralized fulfillment workflows
- **Zero Financial Custody**: No payment processing, escrow, or asset tracking
- **Geographic Isolation**: Strict subdomain-based query filtering

### System Boundaries
- **No persistent financial state**
- **No user asset custody**
- **No transaction processing**
- **Ephemeral coordination only**

## 🛠️ Technology Stack & Cookie Isolation

### Backend Stack
- **Python 3.12+** with Django 5.0+
- **PostgreSQL 15+** (transient indexer, no financial data)
- **Nostr Protocol** (Kind 30024 events for export)
- **XMPP/OMEMO** (encrypted real-time coordination)

### Frontend Stack
- **Tailwind CSS** for styling
- **Converse.js** for XMPP MUC chat
- **WebSocket** for enclave bridge (port 9001)

### Cookie Configuration
```env
HELP_SESSION_COOKIE_NAME="helper_sessionid"
HELP_CSRF_COOKIE_NAME="helper_csrftoken"
```

### Authentication
- **OIDC** (OpenID Connect) via Mozilla Django OIDC
- **DID-based usernames** (Decentralized Identifiers)
- **Session isolation** per geographic scope

## 🗃️ Data Architecture & Zero-Custody Specification

### Database Schema

#### AidRequest Model
```python
class AidRequest(models.Model):
    id = UUIDField(primary_key=True)  # Secure UUID4
    creator_did = CharField()         # OIDC public claim
    context_type = Choices(           # LABOR, EQUIPMENT, COORDINATION, REUSE_POOL
        LABOR="LABOR",
        EQUIPMENT="EQUIPMENT",
        COORDINATION="COORDINATION",
        REUSE_POOL="REUSE_POOL"
    )
    title = CharField()
    description = TextField()
    geohash_anchor = CharField(max_length=12)  # Geographic precision
    geographic_scope = CharField()           # Parsed subdomain (e.g., "dkc.il.us")
    status = Choices(                        # OPEN, CLAIMED, RESOLVED
        OPEN="OPEN",
        CLAIMED="CLAIMED",
        RESOLVED="RESOLVED"
    )
    created_at = DateTimeField()
```

#### AidCommitment Model
```python
class AidCommitment(models.Model):
    commitment_id = UUIDField(primary_key=True)
    request = ForeignKey(AidRequest)
    fulfillment_did = CharField()      # Peer's DID
    activated_at = DateTimeField()
    chat_room_jid = CharField()        # XMPP MUC room identifier
```

### Zero-Custody Compliance
✅ **No payment IDs**
✅ **No currency tokens**
✅ **No account credits**
✅ **No platform cuts**
✅ **No transaction values**
✅ **No escrow mechanisms**

### Nostr Export (Kind 30024)
```json
{
  "kind": 30024,
  "tags": [
    ["d", "<request-uuid>"],
    ["title", "<request-title>"],
    ["context_type", "<LABOR|EQUIPMENT|COORDINATION|REUSE_POOL>"],
    ["geohash", "<geohash-anchor>"],
    ["geographic_scope", "<scope-string>"],
    ["status", "<OPEN|CLAIMED|RESOLVED>"],
    ["creator_did", "<creator-did>"],
    ["created_at", "<unix-timestamp>"]
  ],
  "content": "<description>",
  "created_at": <unix-timestamp>
}
```

## 🔗 Real-time Mesh & XMPP/OMEMO Coordination

### XMPP Nodeprep Handling
- **DID Conversion**: `did_to_hex_pubkey()` strips prefixes and non-alphanumeric chars
- **Room JID Format**: `help_<uuid4_hex[:12]>@conference.iyou.me`
- **OMEMO Encryption**: End-to-end encrypted group chats

### Converse.js Integration
```javascript
converse.initialize({
  bosh_service_url: 'https://conversejs.org/http-bind/',
  auto_join_rooms: [roomJid],
  omemo_default: true,
  authentication: 'login'
});
```

### Enclave Bridge (Port 9001)
```javascript
// WebSocket connection to local enclave
const ws = new WebSocket('wss://home.iyou.me:9001/');
ws.send(JSON.stringify({
  action: 'sign_event',
  payload: nostrEvent
}));
```

## 🌍 Subdomain Geographic Routing Matrix

### Routing Rules
| Subdomain | Geographic Scope | Example |
|-----------|------------------|---------|
| `dkc.il.us.help.iyou.me` | DeKalb County, IL | Aid requests filtered to `dkc.il.us` |
| `cook.il.us.help.iyou.me` | Cook County, IL | Aid requests filtered to `cook.il.us` |
| `help.iyou.me` | Global | All aid requests (unified catalog) |

### Middleware Processing
```python
# GeographicRoutingMiddleware
request.geographic_scope = parse_subdomain(request.get_host())
```

### View Filtering
```python
# AidDashboardView.get_queryset()
if scope != "global":
    return AidRequest.objects.filter(geographic_scope=scope)
```

## 🧪 Test Suite Results & Commands

### Running Tests
```bash
# Run all tests
python manage.py test apps.aid

# Run specific test file
python manage.py test apps.aid.tests.test_models

# Run with verbose output
python manage.py test apps.aid -v 2
```

### Test Coverage
- ✅ **Geographic Filtering**: Subdomain-based query isolation
- ✅ **Zero-Custody Compliance**: No financial fields verification
- ✅ **Nostr Serialization**: Kind 30024 event structure validation
- ✅ **XMPP Utilities**: DID conversion and JID generation
- ✅ **Claim Workflow**: OPEN → CLAIMED state transitions
- ✅ **Export Security**: Ownership verification for Nostr exports
- ✅ **View Rendering**: Template and routing validation

### Expected Output
```
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
........................................................................
----------------------------------------------------------------------
Ran 64 tests in 0.456s

OK
Destroying test database for alias 'default'...
```

## 🚀 Deployment & Containerization

### Docker Configuration
```dockerfile
# Multi-stage build using uv
FROM python:3.12-slim as builder
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN pip install uv && uv pip install --system

FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /usr/local /usr/local
COPY . .
RUN uv pip install --system --no-deps -e .

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### Environment Variables
```env
# OIDC Configuration
OIDC_RP_CLIENT_ID=iyou-help-satellite-client
OIDC_RP_SCOPES="openid profile email"

# Cookie Configuration
HELP_SESSION_COOKIE_NAME="helper_sessionid"
HELP_CSRF_COOKIE_NAME="helper_csrftoken"

# Enclave Bridge
IDP_HOME_WS_URL="wss://home.iyou.me:9001/"

# Database
DATABASE_URL="postgres://help_user:help_pass@postgres:5432/help_db"

# Django
DEBUG=False
SECRET_KEY="<secure-random-key>"
ALLOWED_HOSTS=".iyou.me,localhost,127.0.0.1"
```

### K3s Deployment
```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: help-app
  labels:
    app: help
    tier: backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: help
  template:
    metadata:
      labels:
        app: help
    spec:
      containers:
      - name: help
        image: registry.iyou.me/help:latest
        ports:
        - containerPort: 8000
        envFrom:
        - secretRef:
            name: help-secrets
        resources:
          requests:
            cpu: "100m"
            memory: "256Mi"
          limits:
            cpu: "500m"
            memory: "512Mi"
```

## 📚 Development Workflow

### Local Development
```bash
# Install dependencies
uv pip install -e .

# Run development server
python manage.py runserver

# Run tests
python manage.py test

# Check system
python manage.py check
```

### Database Migrations
```bash
# Create migrations
python manage.py makemigrations aid

# Apply migrations
python manage.py migrate
```

### Static Files
```bash
# Collect static files
python manage.py collectstatic
```

## 🔒 Security Considerations

### Data Protection
- **No PII storage** beyond DIDs
- **Ephemeral session data** only
- **No financial data** at any layer

### Communication Security
- **OMEMO encryption** for XMPP chats
- **TLS 1.3** for all web traffic
- **WebSocket Secure** (WSS) for enclave bridge

### Authentication
- **OIDC with DIDs**
- **CSRF protection** enabled
- **Session isolation** per scope

## 📋 Troubleshooting

### Common Issues

**Issue: Geographic filtering not working**
- Verify `GeographicRoutingMiddleware` is in `MIDDLEWARE`
- Check subdomain parsing logic
- Ensure `request.geographic_scope` is set correctly

**Issue: XMPP chat not connecting**
- Verify Converse.js CDN is accessible
- Check BOSH service URL configuration
- Ensure room JID format is correct

**Issue: Enclave sync failing**
- Verify WebSocket endpoint is reachable
- Check CORS headers for port 9001
- Ensure Nostr payload structure is valid

## 🎯 Contact & Support

**Primary Maintainer**: Mutual Aid Tech Collective
**Issue Tracker**: GitHub Issues
**Support Channel**: #help-dev on Matrix

---
*Last Updated: 2026-07-20*  
*Version: 1.0.0*  
*Status: Active Development*