# Auth0 Client Request Template

Copy and customize this template to request Auth0 setup from your administrator:

---

**Subject:** Auth0 Client Request - Unsold Cargoes Dashboard

Hi [Admin Name],

I need an Auth0 client set up for the Unsold Cargoes Dashboard so I can share it with colleagues through our company network.

## Request Details

### 1. Auth0 Client Configuration

Please create an Auth0 client with the following settings:

```hcl
resource "auth0_client" "unsold_cargoes_dashboard_client" {
  name = "Unsold Cargoes Dashboard"
  
  callbacks = [
    "http://localhost:8501",                    # For local testing
    "https://unsold-dashboard.dev.galil.io"     # For dev deployment (if applicable)
  ]
  
  allowed_origins = [
    "http://localhost:8501",
    "https://unsold-dashboard.dev.galil.io"     # For dev deployment (if applicable)
  ]
  
  grant_types = [
    "authorization_code",
    "refresh_token"
  ]
  
  oidc_conformant = true
}
```

### 2. Resource Server

```hcl
resource "auth0_resource_server" "unsold_cargoes_dashboard" {
  identifier = "https://unsold-cargoes-dashboard.com"
}
```

### 3. Scope

```hcl
resource "auth0_resource_server_scope" "unsold_cargoes_access" {
  resource_server_identifier = auth0_resource_server.unsold_cargoes_dashboard.id
  scope                      = "unsold:access"
  description                = "Access to Unsold Cargoes Dashboard"
}
```

### 4. User Permissions

Please assign the `unsold:access` permission to the following users:

- [Your Email]
- [Colleague 1 Email]
- [Colleague 2 Email]
- [Add more as needed]

### 5. Credentials Needed

After setup, I'll need:
- `OAUTH_CLIENT_ID`
- `OAUTH_CLIENT_SECRET`
- `OAUTH_BASE_URL` (usually `https://auth-tenant.dev.galil.io` for dev)
- Confirmation that the scope and permissions are configured

## Context

This dashboard tracks unsold crude cargoes and needs to be accessible to team members. The OAuth integration will ensure only authorized users can access it.

Thanks for your help!

[Your Name]

---

## After Receiving Credentials

Once you receive the credentials, add them to your `.env` file:

```env
OAUTH_BASE_URL=https://auth-tenant.dev.galil.io
OAUTH_REDIRECT_URL=http://localhost:8501
OAUTH_CLIENT_ID=your_client_id_here
OAUTH_CLIENT_SECRET=your_client_secret_here
```






