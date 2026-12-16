
import streamlit as st

from tools.google_auth import (
    get_authorization_url,
    complete_google_authorization,
    get_google_credentials,
    disconnect_google,
)


def handle_google_callback():
    """Handle Google OAuth redirect through Streamlit query parameters."""

    error = st.query_params.get("error")

    if error:
        st.error(f"Google authorization failed: {error}")
        st.query_params.clear()
        return

    code = st.query_params.get("code")
    state = st.query_params.get("state")

    if code and state:
        try:
            complete_google_authorization(code, state)

            st.session_state.pop("google_auth_url", None)
            st.query_params.clear()

            st.session_state.google_connected_message = True
            st.rerun()

        except Exception as error:
            st.error(f"Google connection failed: {error}")


def show_google_integration_page():
    """Display Google Calendar and Gmail connection settings."""

    st.title("🔗 Google Integrations")

    st.caption(
        "Connect your Google account to use Calendar and Gmail "
        "features inside TaskPilot AI."
    )

    try:
        credentials = get_google_credentials()
    except Exception as error:
        credentials = None
        st.warning(f"Could not verify Google connection: {error}")

    if st.session_state.pop("google_connected_message", False):
        st.success("Google account connected successfully!")

    if credentials:

        st.success("Google account is connected.")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📅 Google Calendar")
            st.write("Create and view upcoming calendar events.")

        with col2:
            st.markdown("### 📧 Gmail")
            st.write("Search messages and create email drafts.")

        st.divider()

        if st.button(
            "Disconnect Google Account",
            type="secondary",
            use_container_width=True
        ):
            disconnect_google()
            st.session_state.pop("google_auth_url", None)
            st.success("Google account disconnected.")
            st.rerun()

    else:

        st.warning("Google account is not connected.")

        st.markdown("### Connect your Google Account")

        st.write(
            "Authorize TaskPilot AI to access the Calendar and Gmail "
            "permissions configured for this project."
        )

        if st.button(
            "Generate Google Authorization Link",
            use_container_width=True
        ):
            try:
                st.session_state.google_auth_url = (
                    get_authorization_url()
                )
            except Exception as error:
                st.error(f"Could not generate authorization link: {error}")

        authorization_url = st.session_state.get("google_auth_url")

        if authorization_url:
            st.link_button(
                "Continue with Google",
                authorization_url,
                use_container_width=True
            )

        st.caption(
            "After authorization, Google will redirect back to TaskPilot AI."
        )
