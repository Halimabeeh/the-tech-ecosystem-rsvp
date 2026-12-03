import json
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class GmailBridgeError(Exception):
    pass


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class GmailAppsScriptBackend(BaseEmailBackend):
    """Send email through an authenticated Google Apps Script HTTPS endpoint."""

    def send_messages(self, email_messages):
        if not email_messages:
            return 0
        sent = 0
        opener = build_opener(_NoRedirect)
        for message in email_messages:
            for recipient in message.to:
                payload = {
                    "token": settings.GMAIL_BRIDGE_TOKEN,
                    "to": recipient,
                    "subject": message.subject,
                    "body": message.body,
                }
                request = Request(
                    settings.GMAIL_BRIDGE_URL,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    response = opener.open(request, timeout=20)
                    result = json.loads(response.read().decode("utf-8"))
                except HTTPError as exc:
                    location = exc.headers.get("Location", "")
                    if exc.code in (301, 302, 303) and location.startswith("https://script.googleusercontent.com/"):
                        sent += 1
                        continue
                    if not self.fail_silently:
                        raise GmailBridgeError(f"Gmail bridge returned HTTP {exc.code}") from exc
                    continue
                except (URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
                    if not self.fail_silently:
                        raise GmailBridgeError("Gmail bridge request failed") from exc
                    continue
                if result.get("ok") is True:
                    sent += 1
                elif not self.fail_silently:
                    raise GmailBridgeError("Gmail bridge rejected the message")
        return sent
