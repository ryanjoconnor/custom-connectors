"""Tests for mail.py. Written for this excerpt; the production connector has none (see the README)."""
import base64
import unittest
from email import policy
from email.parser import BytesParser
from types import SimpleNamespace

from mail import build_raw_message, reply_in_thread, resolve_label_ids, split_addresses

ME = "me@company.example"


def decode(raw: str) -> bytes:
    return base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4))


def headers(**h):
    return [{"name": k.replace("_", "-"), "value": v} for k, v in h.items()]


class BuildRawMessage(unittest.TestCase):
    def test_round_trips_through_a_mail_parser(self):
        # GUARDS: a message Gmail accepts but a mail client reads wrongly: both parts and
        # every header must survive a real RFC 2822 parser, accents included.
        raw = build_raw_message("ana@client.example", "Café, 5 €", "Plain café", "<p>Rich café</p>",
                                in_reply_to="<m2@client.example>", references="<m1@client.example> <m2@client.example>",
                                cc="lee@client.example", boundary="=_Part_test")
        msg = BytesParser(policy=policy.default).parsebytes(decode(raw))
        self.assertEqual(msg["To"], "ana@client.example")
        self.assertEqual(msg["Cc"], "lee@client.example")
        self.assertEqual(msg["In-Reply-To"], "<m2@client.example>")
        self.assertEqual(msg["References"], "<m1@client.example> <m2@client.example>")
        self.assertEqual(msg.get_content_type(), "multipart/alternative")
        parts = list(msg.iter_parts())
        self.assertEqual([p.get_content_type() for p in parts], ["text/plain", "text/html"])
        self.assertEqual(parts[0].get_content(), "Plain café")
        self.assertEqual(parts[1].get_content(), "<p>Rich café</p>")

    def test_output_is_base64url_without_padding(self):
        # GUARDS: Gmail's raw field rejects standard base64 and trailing '=' padding.
        for body in ("a", "ab", "abc", "subjects?>>" * 7):
            raw = build_raw_message("ana@client.example", body, body, body, boundary="=_Part_test")
            self.assertNotRegex(raw, r"[+/=]")

    def test_body_lines_wrap_at_76_with_crlf(self):
        # GUARDS: base64 body lines over 76 characters, which some servers truncate or reject.
        raw = decode(build_raw_message("ana@client.example", "s", "x" * 500, "y" * 500, boundary="=_Part_test"))
        body_lines = [l for l in raw.split(b"\r\n") if l and not l.startswith((b"--", b"Content-", b"To:", b"Subject:", b"MIME"))]
        self.assertTrue(body_lines)
        self.assertTrue(all(len(l) <= 76 for l in body_lines))

    def test_bcc_only_when_given(self):
        # GUARDS: an empty Bcc header, or a Bcc dropped when one was asked for.
        with_bcc = decode(build_raw_message("a@client.example", "s", "t", "h", bcc="b@client.example", boundary="x"))
        without = decode(build_raw_message("a@client.example", "s", "t", "h", boundary="x"))
        self.assertIn(b"Bcc: b@client.example\r\n", with_bcc)
        self.assertNotIn(b"Bcc:", without)


class ReplyInThread(unittest.TestCase):
    def test_references_chain_grows_by_one(self):
        # GUARDS: a reply that starts a new thread in the other person's mail client.
        h = headers(Message_ID="<c@x>", References="<a@x> <b@x>", Subject="Plans")
        irt, refs, *_ = reply_in_thread(h, None, "", "", ME, SimpleNamespace(reply_all=False))
        self.assertEqual(irt, "<c@x>")
        self.assertEqual(refs, "<a@x> <b@x> <c@x>")
        irt, refs, *_ = reply_in_thread(headers(Message_ID="<c@x>"), None, "", "", ME, SimpleNamespace(reply_all=False))
        self.assertEqual(refs, "<c@x>")

    def test_subject_inherited_and_prefixed_once(self):
        # GUARDS: "Re: Re: Re:" chains, or a reply with no subject at all.
        self.assertEqual(reply_in_thread(headers(Subject="Plans"), None, "", "", ME, SimpleNamespace(reply_all=False))[2], "Re: Plans")
        self.assertEqual(reply_in_thread(headers(Subject="RE: Plans"), None, "", "", ME, SimpleNamespace(reply_all=False))[2], "RE: Plans")
        self.assertEqual(reply_in_thread(headers(Subject="Plans"), "New topic", "", "", ME, SimpleNamespace(reply_all=False))[2], "Re: New topic")

    def test_reply_all_recipients(self):
        # GUARDS: replying to the wrong person, copying myself, or listing someone twice.
        h = headers(From="Ana <ana@client.example>", Reply_To="desk@client.example",
                    To="me@company.example, Lee <LEE@client.example>", Cc="sam@client.example, lee@client.example")
        _, _, _, to, cc = reply_in_thread(h, None, "", "", ME, SimpleNamespace(reply_all=True))
        self.assertEqual(to, "desk@client.example")                    # Reply-To beats From
        self.assertEqual(cc, "lee@client.example, sam@client.example")  # me out, lower-cased, no repeats

    def test_reply_all_keeps_who_i_added(self):
        # GUARDS: the agent adding a colleague to a reply-all and the colleague being dropped.
        h = headers(From="ana@client.example", To=ME)
        _, _, _, to, cc = reply_in_thread(h, None, "boss@company.example", "kim@company.example", ME,
                                          SimpleNamespace(reply_all=True))
        self.assertEqual(to, "ana@client.example, boss@company.example")
        self.assertEqual(cc, "kim@company.example")

    def test_reply_all_to_my_own_message(self):
        # GUARDS: an empty To line when the newest message in the thread is one I sent.
        h = headers(From=ME, To=ME)
        _, _, _, to, cc = reply_in_thread(h, None, "", "", ME, SimpleNamespace(reply_all=True))
        self.assertEqual((to, cc), (ME, ""))

    def test_plain_reply_leaves_recipients_alone(self):
        # GUARDS: a plain reply quietly turning into a reply-all.
        h = headers(From="ana@client.example", Cc="sam@client.example")
        _, _, _, to, cc = reply_in_thread(h, None, "ana@client.example", "", ME, SimpleNamespace(reply_all=False))
        self.assertEqual((to, cc), ("ana@client.example", ""))


class Addresses(unittest.TestCase):
    def test_split_addresses(self):
        # GUARDS: display names or capitals leaking into recipient lists and defeating de-duplication.
        self.assertEqual(split_addresses('"Ana, Ops" <Ana@Client.example>, lee@mail.client.co.uk'),
                         ["ana@client.example", "lee@mail.client.co.uk"])
        self.assertEqual(split_addresses(None), [])


class Labels(unittest.TestCase):
    LABELS = [{"id": "Label_7", "name": "Waiting on them"}, {"id": "INBOX", "name": "INBOX"}]

    def test_names_ids_and_system_labels(self):
        # GUARDS: an agent saying "starred" or a label's display name and the call failing.
        ids, missing = resolve_label_ids(self.LABELS, ["starred", "waiting ON them", "Label_7", "Nope"])
        self.assertEqual(ids, ["STARRED", "Label_7", "Label_7"])
        self.assertEqual(missing, ["Nope"])

    def test_nothing_asked(self):
        # GUARDS: an empty request coming back with labels, or with names reported missing.
        self.assertEqual(resolve_label_ids([], []), ([], []))


if __name__ == "__main__":
    unittest.main()
