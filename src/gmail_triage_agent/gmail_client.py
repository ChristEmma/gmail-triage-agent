from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


class GmailClient:
    def __init__(self, credentials_file: str, token_file: str, user: str = "me"):
        self.credentials_file = Path(credentials_file)
        self.token_file = Path(token_file)
        self.user = user
        self.service = build("gmail", "v1", credentials=self._credentials())

    def _credentials(self) -> Credentials:
        creds = Credentials.from_authorized_user_file(str(self.token_file), SCOPES) if self.token_file.exists() else None
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(str(self.credentials_file), SCOPES)
                creds = flow.run_local_server(port=0)
            self.token_file.write_text(creds.to_json(), encoding="utf-8")
        return creds

    def search_unread(self, query: str = "is:unread", limit: int = 50) -> list[dict]:
        response = self.service.users().messages().list(userId=self.user, q=query, maxResults=limit).execute()
        items = []
        for item in response.get("messages", []):
            msg = self.service.users().messages().get(
                userId=self.user, id=item["id"], format="metadata", metadataHeaders=["From", "Subject"]
            ).execute()
            headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}
            items.append({"id": msg["id"], "thread_id": msg.get("threadId"), "sender": headers.get("from", ""), "subject": headers.get("subject", ""), "snippet": msg.get("snippet", "")})
        return items

    def ensure_label(self, name: str) -> str:
        labels = self.service.users().labels().list(userId=self.user).execute().get("labels", [])
        found = next((x for x in labels if x.get("name") == name), None)
        if found:
            return found["id"]
        created = self.service.users().labels().create(userId=self.user, body={"name": name}).execute()
        return created["id"]

    def batch_add_label(self, message_ids: Iterable[str], label_id: str) -> None:
        ids = list(message_ids)
        if ids:
            self.service.users().messages().batchModify(userId=self.user, body={"ids": ids, "addLabelIds": [label_id]}).execute()

    def move_to_spam(self, message_ids: Iterable[str]) -> None:
        self.batch_add_label(message_ids, "SPAM")
