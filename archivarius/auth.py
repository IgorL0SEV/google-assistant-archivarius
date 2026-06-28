#!/usr/bin/env python3
"""Google OAuth authorization flow. Run once to get data/token.json."""
import sys
import logging
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from .config import CREDS_FILE, TOKEN_FILE, SCOPES, BASE_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def get_credentials(force_new=False):
    creds = None
    if not force_new and TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
        log.info("Loaded existing token.")

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            log.info("Refreshing expired token...")
            creds.refresh(Request())
        else:
            if not CREDS_FILE.exists():
                log.error(f"Missing Google credentials file: {CREDS_FILE}")
                log.error("Download credentials.json from Google Cloud Console and place it in data/.")
                sys.exit(1)
            log.info("Starting OAuth flow. A browser window will open.")
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDS_FILE), SCOPES)
            creds = flow.run_local_server(port=0)

        TOKEN_FILE.write_text(creds.to_json())
        log.info(f"Token saved to {TOKEN_FILE}")

    return creds


def main():
    try:
        credentials = get_credentials()
        log.info("Authorization successful!")
    except Exception as e:
        log.error(f"Authorization failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
