"""
Handles the OAuth 2.0 / OpenID Connect flow against Azure AD using MSAL,
so the app can call Microsoft Graph on behalf of the signed-in student.
"""

import msal
import config


def build_msal_app(token_cache: msal.SerializableTokenCache = None):
    return msal.ConfidentialClientApplication(
        config.CLIENT_ID,
        authority=config.AUTHORITY,
        client_credential=config.CLIENT_SECRET or None,
        token_cache=token_cache,
    ) if config.CLIENT_SECRET else msal.PublicClientApplication(
        config.CLIENT_ID,
        authority=config.AUTHORITY,
        token_cache=token_cache,
    )


def get_auth_url(state: str) -> str:
    app = build_msal_app()
    return app.get_authorization_request_url(
        config.SCOPES,
        state=state,
        redirect_uri=config.REDIRECT_URI,
    )


def acquire_token_by_auth_code(code: str, token_cache: msal.SerializableTokenCache):
    app = build_msal_app(token_cache)
    result = app.acquire_token_by_authorization_code(
        code,
        scopes=config.SCOPES,
        redirect_uri=config.REDIRECT_URI,
    )
    return result


def acquire_token_silent(token_cache: msal.SerializableTokenCache):
    """Used by the scheduler to refresh an access token for a stored user
    without requiring them to log in again."""
    app = build_msal_app(token_cache)
    accounts = app.get_accounts()
    if not accounts:
        return None
    result = app.acquire_token_silent(config.SCOPES, account=accounts[0])
    return result
