#!/usr/bin/env python3
"""ハンドブック編集マニュアルHTMLをGoogleドライブにアップロード"""
import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = [
    "https://www.googleapis.com/auth/drive",
]
CRED_PATH = os.path.expanduser("~/子供達の栄養管理/credentials.json")
TOKEN_PATH = os.path.expanduser("~/合同会社あゆみ/sheets_token.json")
# かめい社労士共有フォルダ
FOLDER_ID = "1SNhQQpKDwpqootRyBj3XHjVNTlrdNs96"

PDF_PATH = Path(__file__).parent / "handbook_editor_manual.pdf"


def get_drive_service():
    creds = None
    if os.path.exists(TOKEN_PATH):
        import json as _json
        with open(TOKEN_PATH) as _f:
            token_data = _json.load(_f)
        # client_id/client_secret が無ければ credentials.json から補完
        if "client_id" not in token_data or "client_secret" not in token_data:
            with open(CRED_PATH) as _cf:
                cred_data = _json.load(_cf)
            installed = cred_data.get("installed", cred_data.get("web", {}))
            token_data["client_id"] = installed["client_id"]
            token_data["client_secret"] = installed["client_secret"]
            with open(TOKEN_PATH, "w") as _wf:
                _json.dump(token_data, _wf)
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CRED_PATH, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "w") as f:
            f.write(creds.to_json())
    return build("drive", "v3", credentials=creds)


def main():
    service = get_drive_service()

    # 旧HTML・旧PDFがあれば削除
    for old_name in ["handbook_editor_manual.html", "handbook_editor_manual.pdf"]:
        results = (
            service.files()
            .list(
                q=f"name='{old_name}' and '{FOLDER_ID}' in parents and trashed=false",
                fields="files(id,name)",
            )
            .execute()
        )
        for f in results.get("files", []):
            print(f"既存ファイル削除: {f['name']} ({f['id']})")
            service.files().delete(fileId=f["id"]).execute()

    # PDFアップロード
    fname = PDF_PATH.name
    metadata = {"name": fname, "parents": [FOLDER_ID]}
    media = MediaFileUpload(str(PDF_PATH), mimetype="application/pdf", resumable=True)
    uploaded = (
        service.files().create(body=metadata, media_body=media, fields="id,webViewLink").execute()
    )
    print(f"アップロード完了: {uploaded['webViewLink']}")


if __name__ == "__main__":
    main()
