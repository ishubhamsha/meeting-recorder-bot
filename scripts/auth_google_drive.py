import os
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/drive.file"]
flow = InstalledAppFlow.from_client_secrets_file(os.getenv("GOOGLE_CREDENTIALS", "/app/secrets/credentials.json"), SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
with open(os.getenv("GOOGLE_TOKEN", "/data/google-token.json"), "w", encoding="utf-8") as f: f.write(creds.to_json())
print("Google Drive connected")
