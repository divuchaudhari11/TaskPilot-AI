
import secrets
import hmac
import hashlib
import streamlit as st

from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request


GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
]


def get_oauth_config():
    config = st.secrets["google_oauth"]

    client_config = {
        "web": {
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [config["redirect_uri"]],
        }
    }

    return client_config, config["redirect_uri"], config["state_secret"]


def create_signed_state():
    _, _, state_secret = get_oauth_config()

    nonce = secrets.token_urlsafe(32)

    signature = hmac.new(
        state_secret.encode("utf-8"),
        nonce.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    return f"{nonce}.{signature}"


def verify_signed_state(received_state):
    if not received_state or "." not in received_state:
        return False

    nonce, received_signature = received_state.rsplit(".", 1)

    _, _, state_secret = get_oauth_config()

    expected_signature = hmac.new(
        state_secret.encode("utf-8"),
        nonce.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(
        received_signature,
        expected_signature,
    )


def create_google_flow(state=None):
    client_config, redirect_uri, _ = get_oauth_config()

    flow = Flow.from_client_config(
        client_config=client_config,
        scopes=GOOGLE_SCOPES,
        state=state,
        autogenerate_code_verifier=False,
    )

    flow.redirect_uri = redirect_uri

    return flow


def get_authorization_url():
    state = create_signed_state()

    flow = create_google_flow(state=state)

    authorization_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )

    return authorization_url


def complete_google_authorization(code, received_state):
    if not verify_signed_state(received_state):
        raise ValueError(
            "Invalid OAuth state. Generate a new authorization link."
        )

    flow = create_google_flow(state=received_state)

    flow.fetch_token(code=code)

    credentials = flow.credentials

    st.session_state.google_credentials = credentials_to_dict(
        credentials
    )

    return True


def credentials_to_dict(credentials):
    return {
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": credentials.scopes,
    }


def get_google_credentials():
    stored_credentials = st.session_state.get("google_credentials")

    if not stored_credentials:
        return None

    credentials = Credentials.from_authorized_user_info(
        stored_credentials,
        scopes=GOOGLE_SCOPES,
    )

    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

        st.session_state.google_credentials = credentials_to_dict(
            credentials
        )

    if not credentials.valid:
        return None

    return credentials


def disconnect_google():
    st.session_state.pop("google_credentials", None)
    st.session_state.pop("google_auth_url", None)

    return "Google account disconnected."
