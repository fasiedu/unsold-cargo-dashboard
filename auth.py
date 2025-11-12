import logging
import os
from dotenv import load_dotenv
import jwt
import streamlit as st
from streamlit_oauth import OAuth2Component

logger = logging.getLogger(__name__)
load_dotenv()

OAUTH_BASE_URL = os.getenv("OAUTH_BASE_URL")
REDIRECT_URI = os.getenv("OAUTH_REDIRECT_URL")
CLIENT_ID = os.getenv("OAUTH_CLIENT_ID")
CLIENT_SECRET = os.getenv("OAUTH_CLIENT_SECRET")

auth_disabled = CLIENT_ID is None or CLIENT_SECRET is None or OAUTH_BASE_URL is None

# Create OAuth2Component instance (only if credentials are available)
if not auth_disabled:
    oauth2 = OAuth2Component(
        CLIENT_ID, CLIENT_SECRET, f"{OAUTH_BASE_URL}/authorize", f"{OAUTH_BASE_URL}/oauth/token"
    )
else:
    oauth2 = None

def is_authentated() -> bool:
    return auth_disabled or "token" in st.session_state

def has_permission(permission: str) -> bool:
    if auth_disabled:
        return True
    if "permissions" not in st.session_state:
        return False
    return permission in st.session_state.permissions

def get_user_email() -> str | None:
    """Get the authenticated user's email from the JWT token.
    
    This function extracts the email from the JWT token WITHOUT signature verification.
    This is acceptable because:
    1. The email is only used for display purposes and proposal attribution
    2. The token itself was already verified during the OAuth flow
    3. No sensitive operations are performed based on this email
    
    Security Note:
        The email obtained from this function should NEVER be used for:
        - Authentication decisions
        - Authorization checks
        - Access control
        - Any security-sensitive operations
    
    Returns:
        str | None: The user's email if available, None otherwise.
    """
    if auth_disabled:
        return None
    if "token" not in st.session_state:
        return None
    try:
        token = st.session_state.token["access_token"]
        # SECURITY: We intentionally skip signature verification here as we only need the email
        # for display and proposal attribution. The token itself was already verified during
        # the OAuth flow, and we don't use this email for any sensitive operations.
        decoded = jwt.decode(token, options={"verify_signature": False})
        return decoded.get("https://kpler.com/email")
    except (jwt.InvalidTokenError, KeyError) as e:
        logger.error(f"Error decoding token: {str(e)}")
        return None

def login() -> None:
    if auth_disabled or oauth2 is None:
        st.warning("⚠️ OAuth is not configured. Please set OAUTH_CLIENT_ID, OAUTH_CLIENT_SECRET, and OAUTH_BASE_URL in your .env file.")
        return
    
    result = oauth2.authorize_button(
        "Login",
        REDIRECT_URI,
        "unsold:access",
        extras_params={"audience": "https://unsold-cargoes-dashboard.com"},
        use_container_width=True,
    )
    if result and "token" in result:
        token = result.get("token")
        st.session_state.token = token
        st.session_state.permissions = []
        if scope := token.get("scope"):
            st.session_state.permissions = scope.split(" ")
        st.rerun()

