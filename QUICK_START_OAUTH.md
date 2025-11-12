# Quick Start: OAuth Authentication Setup

## ✅ What's Been Done

I've added OAuth authentication to your dashboard:

1. **Created `auth.py`** - Authentication module with OAuth integration
2. **Updated `unsold_dashboard.py`** - Added authentication check at the start
3. **Updated `requirements.txt`** - Added `streamlit-oauth` and `PyJWT`
4. **Created setup guides** - `OAUTH_SETUP_GUIDE.md` and `AUTH_REQUEST_TEMPLATE.md`

## 🚀 Next Steps

### Step 1: Install Dependencies

```powershell
pip install streamlit-oauth PyJWT
```

Or install all requirements:
```powershell
pip install -r requirements.txt
```

### Step 2: Request Auth0 Setup

Send the request from `AUTH_REQUEST_TEMPLATE.md` to your Auth0 administrator or the team managing `auth-terraform`.

**Key details to request:**
- Auth0 client with callbacks for your URLs
- Resource server: `https://unsold-cargoes-dashboard.com`
- Scope: `unsold:access`
- Permissions for you and your colleagues

### Step 3: Add OAuth Credentials to `.env`

Once you receive the credentials, add to your `.env` file:

```env
# Existing database config
DATABASE_URL=your_database_url

# New OAuth config
OAUTH_BASE_URL=https://auth-tenant.dev.galil.io
OAUTH_REDIRECT_URL=http://localhost:8501
OAUTH_CLIENT_ID=your_client_id_here
OAUTH_CLIENT_SECRET=your_client_secret_here
```

### Step 4: Test Locally

```powershell
streamlit run unsold_dashboard.py --server.address 0.0.0.0 --server.port 8501
```

1. Open `http://localhost:8501`
2. You should see a "Login" button
3. Click to authenticate with your Kpler account
4. Dashboard should appear after successful login

### Step 5: Share with Colleagues

Once OAuth is set up:
1. Share your dashboard URL (e.g., `http://192.168.1.115:8501`)
2. Colleagues click "Login" to authenticate
3. They can access if they have `unsold:access` permission

## 🔧 Temporary: Disable Auth (Testing Only)

If you want to test without OAuth while waiting for setup:

**Option 1:** Leave OAuth variables empty in `.env`:
```env
OAUTH_CLIENT_ID=
OAUTH_CLIENT_SECRET=
```

**Option 2:** Comment out auth check in `unsold_dashboard.py` (lines 63-70)

## 📚 Full Documentation

- **`OAUTH_SETUP_GUIDE.md`** - Complete setup instructions
- **`AUTH_REQUEST_TEMPLATE.md`** - Email template for admin request

## ⚠️ Important Notes

- **Never commit `.env`** to version control
- **Keep `OAUTH_CLIENT_SECRET` secure**
- **Use HTTPS** for production deployments
- **Request permissions** for all colleagues who need access

## 🆘 Troubleshooting

**"ModuleNotFoundError: No module named 'streamlit_oauth'"**
→ Run: `pip install streamlit-oauth PyJWT`

**"You don't have permission"**
→ Ask admin to assign `unsold:access` permission to your account

**"OAuth is not configured"**
→ Check that all OAuth variables are set in `.env`

**"Can't access from colleague's machine"**
→ Ensure Streamlit is running with `--server.address 0.0.0.0` and firewall allows port 8501






