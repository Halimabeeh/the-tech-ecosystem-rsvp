import json
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class GmailAppsScriptBackend(BaseEmailBackend):
    """Send participant mail through the existing authenticated Gmail Apps Script bridge."""
    def send_messages(self, email_messages):
        sent = 0
        opener = build_opener(_NoRedirect)
        for message in email_messages:
            for recipient in message.to:
                payload = {"token": settings.GMAIL_BRIDGE_TOKEN, "to": recipient, "subject": message.subject, "body": message.body}
                req = Request(settings.GMAIL_BRIDGE_URL, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
                try:
                    response = opener.open(req, timeout=20)
                    result = json.loads(response.read().decode())
                    if result.get("ok"):
                        sent += 1
                except HTTPError as exc:
                    if exc.code in (301, 302, 303) and exc.headers.get("Location", "").startswith("https://script.googleusercontent.com/"):
                        sent += 1
                    elif not self.fail_silently:
                        raise
                except (URLError, TimeoutError, ValueError) as exc:
                    if not self.fail_silently:
                        raise
        return sent
