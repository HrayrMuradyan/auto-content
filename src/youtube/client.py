import pickle
import os
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pprint


def get_authenticated_client(SCOPES, CLIENT_SECRETS_FILE, TOKEN_PICKLE_FILE, verbose=False):
    creds = None

    # Try to load existing credentials
    if os.path.exists(TOKEN_PICKLE_FILE):
        try:
            with open(TOKEN_PICKLE_FILE, "rb") as token_file:
                creds = pickle.load(token_file)
        except Exception as e:
            print(f"Warning: Could not load credentials from {TOKEN_PICKLE_FILE}. Error: {e}")
            creds = None

    # If no valid credentials, run flow
    if not creds or not creds.valid:
        try:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
                creds = flow.run_local_server(port=8080)

            # Save credentials
            with open(TOKEN_PICKLE_FILE, "wb") as token_file:
                pickle.dump(creds, token_file)

        except RefreshError as e:
            print("Token refresh failed. It may be revoked or expired.")
            print(f"Details: {e}")
            # Delete corrupted token file so we get a new one next time
            if os.path.exists(TOKEN_PICKLE_FILE):
                os.remove(TOKEN_PICKLE_FILE)
            print("Deleted saved token. Please re-authenticate.")
            return get_authenticated_client(SCOPES, CLIENT_SECRETS_FILE, TOKEN_PICKLE_FILE, verbose)

    # Print debug info
    if verbose and creds:
        pprint.pprint({
            "token": creds.token,
            "refresh_token": creds.refresh_token,
            "token_uri": creds.token_uri,
            "client_id": creds.client_id,
            "client_secret": creds.client_secret,
            "scopes": creds.scopes,
            "expiry": creds.expiry.isoformat() if creds.expiry else None
        })

    return creds



def get_authenticated_service(creds):
    youtube = build("youtube", "v3", credentials=creds)
    return youtube




def configure_youtube(config):
    SCOPES = config["youtube"]["SCOPES"]
    CLIENT_SECRETS_FILE = config["youtube"]["CLIENT_SECRETS_FILE"]
    TOKEN_PICKLE_FILE = config["youtube"]["TOKEN_PICKLE_FILE"]

    creds = get_authenticated_client(SCOPES=SCOPES,
                                 CLIENT_SECRETS_FILE=CLIENT_SECRETS_FILE,
                                 TOKEN_PICKLE_FILE=TOKEN_PICKLE_FILE,
                                 verbose=True)

    youtube = get_authenticated_service(creds)

    return youtube







