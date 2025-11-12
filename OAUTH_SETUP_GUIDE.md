# OAuth Setup Guide for Unsold Cargoes Dashboard

This guide will help you set up OAuth authentication so you can share your dashboard with colleagues through your company's network.

## Prerequisites

1. **Install Required Packages**
   ```powershell
   pip install streamlit-oauth PyJWT
   ```

   Or install all requirements:
   ```powershell
   pip install -r requirements.txt
   ```

## Step 1: Request Auth0 Client Setup

You need to ask your Auth0 administrator (or the team that manages `auth-terraform`) to set up an Auth0 client for your dashboard.

### What to Request:

Send this request to your Auth0 admin or the team managing `auth-terraform`:

```
Subject: Auth0 Client Request - Unsold Cargoes Dashboard

Hi [Admin Name],

I need an Auth0 client set up for the Unsold Cargoes Dashboard.

Please create:

1. Auth0 Client:
   - Name: "Unsold Cargoes Dashboard"
   - Callbacks: 
     - http://localhost:8501 (for local testing)
     - https://[YOUR_DEPLOYMENT_URL] (if deploying)
   - Allowed Origins: Same as callbacks
   - Grant Types: authorization_code, refresh_token
   - OIDC Conformant: true

2. Resource Server:
   - Identifier: "https://unsold-cargoes-dashboard.com"

3. Scope:
   - Scope: "unsold:access"
   - Description: "Access to Unsold Cargoes Dashboard"

4. Permissions:
   - Please assign "unsold:access" permission to:
     - [Your Email]
     - [Colleague 1 Email]
     - [Colleague 2 Email]
     - (Add more as needed)

Thanks!
```

## Step 2: Get OAuth Credentials

After the Auth0 client is created, you'll receive:
- `OAUTH_CLIENT_ID`
- `OAUTH_CLIENT_SECRET`
- `OAUTH_BASE_URL` (usually `https://auth-tenant.dev.galil.io` for dev or `https://auth.kpler.com` for prod)
- `OAUTH_REDIRECT_URL` (your dashboard URL)

## Step 3: Configure Environment Variables

Add these to your `.env` file:

```env
# Database (existing)
DATABASE_URL=your_database_url

# OAuth Configuration (new)
OAUTH_BASE_URL=https://auth-tenant.dev.galil.io
OAUTH_REDIRECT_URL=http://localhost:8501
OAUTH_CLIENT_ID=your_client_id_here
OAUTH_CLIENT_SECRET=your_client_secret_here
```

**For Local Development:**
- `OAUTH_REDIRECT_URL` should be `http://localhost:8501`

**For Deployment:**
- `OAUTH_REDIRECT_URL` should be your deployment URL (e.g., `https://unsold-dashboard.dev.galil.io`)

## Step 4: Test Locally

1. **Start Streamlit:**
   ```powershell
   streamlit run unsold_dashboard.py --server.address 0.0.0.0 --server.port 8501
   ```

2. **Open in Browser:**
   - Go to `http://localhost:8501`
   - You should see a "Login" button
   - Click it to authenticate with your Kpler account

3. **Verify Access:**
   - After login, you should see the dashboard
   - Check that your email appears (if displayed)

## Step 5: Share with Colleagues

Once set up, your colleagues can:

1. **Access the dashboard URL** (e.g., `http://192.168.1.115:8501` or your deployment URL)
2. **Click "Login"** to authenticate
3. **Access the dashboard** (if they have the `unsold:access` permission)

## Troubleshooting

### "You don't have permission to access this application"
- **Solution:** Ask your Auth0 admin to assign the `unsold:access` permission to your account

### "Login button doesn't appear" or "Authentication fails"
- **Check:** Verify all OAuth environment variables are set correctly in `.env`
- **Check:** Ensure `OAUTH_REDIRECT_URL` matches exactly where you're accessing the dashboard
- **Check:** Verify the Auth0 client callbacks include your URL

### "ModuleNotFoundError: No module named 'streamlit_oauth'"
- **Solution:** Run `pip install streamlit-oauth PyJWT`

### "Can't access from colleague's machine"
- **Check:** Ensure Streamlit is running with `--server.address 0.0.0.0`
- **Check:** Windows Firewall allows port 8501
- **Check:** Both you and colleague are on the same network or using Twingate

## Disabling Authentication (Development Only)

If you want to temporarily disable authentication for local testing:

1. **Comment out the auth check** in `unsold_dashboard.py`:
   ```python
   # --- AUTHENTICATION ---
   # if not is_authentated():
   #     login()
   #     st.stop()
   # elif not has_permission("unsold:access"):
   #     st.error("You don't have permission to access this application.")
   #     st.info("Please contact your administrator to request access.")
   #     st.stop()
   ```

2. **Or leave OAuth variables empty** in `.env`:
   ```env
   OAUTH_CLIENT_ID=
   OAUTH_CLIENT_SECRET=
   ```

   The `auth_disabled` flag will automatically disable authentication.

## Next Steps

1. ✅ Request Auth0 client setup from admin
2. ✅ Add OAuth credentials to `.env`
3. ✅ Test locally
4. ✅ Share URL with colleagues
5. ✅ Request permissions for colleagues from admin

## Security Notes

- ⚠️ **Never commit `.env` file** to version control
- ⚠️ **Never share `OAUTH_CLIENT_SECRET`** publicly
- ⚠️ **Use HTTPS** for production deployments
- ⚠️ **Keep OAuth credentials secure** and rotate if compromised






