"""Gmail: building a message, replying in the thread, reply-all, and labels.

From the Google connector (google_mcp_server.py). The functions are copied as they run;
the two marked "Lifted" were inline in the reply and label tools and are moved into
functions here so they can be tested, with their lines unchanged.
"""
import base64
import random
import re
import textwrap
import time


def b64url_encode(text: str) -> str:
    """Encode a string to base64url (no padding) for Gmail API."""
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii").rstrip("=")


def build_raw_message(
    to: str,
    subject: str,
    text_body: str,
    html_body: str,
    in_reply_to: str | None = None,
    references: str | None = None,
    cc: str | None = None,
    bcc: str | None = None,
    boundary: str | None = None,  # Added for this excerpt, so a test can pin the boundary.
) -> str:
    """Build RFC 2822 multipart/alternative message and return base64url."""
    boundary = boundary or f"=_Part_{random.randint(100000, 999999)}_{int(time.time())}"

    headers = [f"To: {to}"]
    if cc:
        headers.append(f"Cc: {cc}")
    if bcc:
        headers.append(f"Bcc: {bcc}")
    headers += [
        f"Subject: {subject}",
        "MIME-Version: 1.0",
        f'Content-Type: multipart/alternative; boundary="{boundary}"',
    ]
    if in_reply_to:
        headers.append(f"In-Reply-To: {in_reply_to}")
    if references:
        headers.append(f"References: {references}")

    text_b64 = "\r\n".join(
        textwrap.wrap(
            base64.b64encode(text_body.encode("utf-8")).decode("ascii"),
            width=76,
        )
    )
    html_b64 = "\r\n".join(
        textwrap.wrap(
            base64.b64encode(html_body.encode("utf-8")).decode("ascii"),
            width=76,
        )
    )

    mime_body = (
        f"--{boundary}\r\n"
        f'Content-Type: text/plain; charset="UTF-8"\r\n'
        f"Content-Transfer-Encoding: base64\r\n\r\n"
        f"{text_b64}\r\n"
        f"--{boundary}\r\n"
        f'Content-Type: text/html; charset="UTF-8"\r\n'
        f"Content-Transfer-Encoding: base64\r\n\r\n"
        f"{html_b64}\r\n"
        f"--{boundary}--\r\n"
    )

    raw = "\r\n".join(headers) + "\r\n\r\n" + mime_body
    return b64url_encode(raw)


def get_header(headers: list[dict], name: str) -> str:
    """Get a header value by name from a Gmail message headers list."""
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value", "")
    return ""


_ADDR_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def split_addresses(header_value: str) -> list[str]:
    """Return the bare email addresses found in a To/Cc/From header value."""
    return [a.lower() for a in _ADDR_RE.findall(header_value or "")]


def dedupe_keep_order(items: list[str]) -> list[str]:
    seen, out = set(), []
    for i in items:
        if i and i not in seen:
            seen.add(i)
            out.append(i)
    return out


def reply_in_thread(msg_headers, subject, to_addr, cc_addr, me, input):
    """Lifted from the send and draft tools: the reply's threading headers, subject and,
    for reply-all, its recipients, worked out from the newest message in the thread.

    `me` is the account's own address (the tool looks it up first) and `input` is the
    tool's input (only `input.reply_all` is read). Returns
    (in_reply_to, references, subject, to_addr, cc_addr).
    """
    in_reply_to = get_header(msg_headers, "Message-ID")
    prior_refs = get_header(msg_headers, "References")
    references = f"{prior_refs} {in_reply_to}".strip() if prior_refs else in_reply_to
    original_subject = get_header(msg_headers, "Subject")
    if original_subject and not subject:
        subject = original_subject
    if input.reply_all:
        sender = split_addresses(get_header(msg_headers, "Reply-To")) or \
            split_addresses(get_header(msg_headers, "From"))
        others = split_addresses(get_header(msg_headers, "To"))
        ccs = split_addresses(get_header(msg_headers, "Cc"))
        to_list = dedupe_keep_order(
            [a for a in sender + split_addresses(to_addr) if a != me]
        )
        cc_list = dedupe_keep_order(
            [a for a in others + ccs + split_addresses(cc_addr)
             if a != me and a not in to_list]
        )
        if not to_list and me:
            to_list = [me]  # replying to my own sent message
        to_addr = ", ".join(to_list)
        cc_addr = ", ".join(cc_list)

    if subject and not subject.lower().startswith("re:"):
        subject = f"Re: {subject}"
    return in_reply_to, references, subject, to_addr, cc_addr


SYSTEM_LABELS = {
    "INBOX", "UNREAD", "STARRED", "IMPORTANT", "SENT", "DRAFT", "SPAM", "TRASH",
    "CHAT", "CATEGORY_PERSONAL", "CATEGORY_SOCIAL", "CATEGORY_PROMOTIONS",
    "CATEGORY_UPDATES", "CATEGORY_FORUMS",
}


def resolve_label_ids(labels: list[dict], names: list[str]) -> tuple[list[str], list[str]]:
    """Lifted: in production this is async and fetches `labels` from Gmail first.

    Map label names (or IDs) to IDs. Returns (ids, unresolved_names)."""
    if not names:
        return [], []
    by_name = {l["name"].lower(): l["id"] for l in labels}
    ids_set = {l["id"] for l in labels}
    out, missing = [], []
    for n in names:
        if n in ids_set or n.upper() in SYSTEM_LABELS:
            out.append(n if n in ids_set else n.upper())
        elif n.lower() in by_name:
            out.append(by_name[n.lower()])
        else:
            missing.append(n)
    return out, missing
