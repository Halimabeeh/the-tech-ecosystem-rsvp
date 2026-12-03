function doPost(e) {
  try {
    const payload = JSON.parse((e.postData && e.postData.contents) || "{}");
    const expected = PropertiesService.getScriptProperties().getProperty("BRIDGE_TOKEN");
    if (!expected || !payload.token || payload.token !== expected) {
      return json_({ ok: false, error: "unauthorized" });
    }

    const to = String(payload.to || "").trim();
    const subject = String(payload.subject || "").trim();
    const body = String(payload.body || "");
    if (!to || to.length > 254 || !subject || subject.length > 200 || body.length > 20000) {
      return json_({ ok: false, error: "invalid_message" });
    }

    GmailApp.sendEmail(to, subject, body, {
      name: "The Tech Ecosystem",
      replyTo: "tutabornoma@gmail.com"
    });
    return json_({ ok: true });
  } catch (err) {
    console.error(err);
    return json_({ ok: false, error: "send_failed" });
  }
}

function json_(value) {
  return ContentService.createTextOutput(JSON.stringify(value))
    .setMimeType(ContentService.MimeType.JSON);
}
