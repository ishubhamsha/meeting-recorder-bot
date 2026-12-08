import os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/drive.file"]

def service():
    token_path = os.getenv("GOOGLE_TOKEN", "/data/google-token.json")
    creds = Credentials.from_authorized_user_file(token_path, SCOPES) if os.path.exists(token_path) else None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            raise RuntimeError("Google Drive is not connected. Run scripts/auth_google_drive.py first.")
        with open(token_path, "w", encoding="utf-8") as f: f.write(creds.to_json())
    return build("drive", "v3", credentials=creds)

def upload(path, name):
    body = {"name": name}
    folder = os.getenv("GOOGLE_DRIVE_FOLDER_ID")
    if folder: body["parents"] = [folder]
    media = MediaFileUpload(path, mimetype="video/mp4", resumable=True)
    item = service().files().create(body=body, media_body=media, fields="id,webViewLink").execute()
    return item.get("webViewLink") or f"https://drive.google.com/file/d/{item['id']}/view"
