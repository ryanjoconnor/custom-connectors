"""Tests for keys.py. Written for this excerpt; the production code has none (see the README)."""
import unittest

import keys
from keys import clean, hide, looks_like_token, remember, tidy_secret

TOKEN = "AQV" + "x7Kp2" * 12  # invented, 63 characters


class TidySecret(unittest.TestCase):
    def test_what_a_paste_adds(self):
        # GUARDS: a key saved with a line break, quotes or a "Bearer" prefix, which then fails at 2am.
        self.assertEqual(tidy_secret("abcd1234\nefgh5678"), "abcd1234efgh5678")
        self.assertEqual(tidy_secret("'abcd1234efgh5678'"), "abcd1234efgh5678")
        self.assertEqual(tidy_secret("Bearer abcd1234efgh5678"), "abcd1234efgh5678")

    def test_pasted_twice(self):
        # GUARDS: the same key pasted twice into a hidden prompt, where nothing shows on screen.
        self.assertEqual(tidy_secret("abcd1234efgh5678" * 2), "abcd1234efgh5678")
        self.assertEqual(tidy_secret("abcdabcd"), "abcdabcd")  # too short to be a doubled key


class CleanToken(unittest.TestCase):
    def test_wrapped_quoted_prefixed_doubled(self):
        # GUARDS: the same paste mistakes, for the LinkedIn token.
        self.assertEqual(clean(f'"Bearer {TOKEN[:30]}\n{TOKEN[30:]}"'), TOKEN)
        self.assertEqual(clean(TOKEN * 2), TOKEN)

    def test_prose_stays_prose_and_is_refused(self):
        # GUARDS: a copied sentence squeezed into something that looks like a token and saved.
        pasted = "Your access token will be shown once. Copy it now and keep it safe."
        self.assertEqual(clean(pasted), pasted)
        self.assertFalse(looks_like_token(clean(pasted)))
        self.assertTrue(looks_like_token(TOKEN))

    def test_links_and_names_are_not_tokens(self):
        # GUARDS: the page URL or the setting's own name pasted instead of the token.
        self.assertFalse(looks_like_token("https://www.linkedin.com/developers/apps/verification"))
        self.assertFalse(looks_like_token("LINKEDIN_CAPI_TOKEN_" + "x" * 40))


class Redaction(unittest.TestCase):
    def setUp(self):
        keys.SECRETS.clear()

    def test_every_known_key_is_hidden(self):
        # GUARDS: a key printed in a setup log or a status line.
        remember(TOKEN, "client-secret-1234")
        self.assertEqual(hide(f"token={TOKEN} secret=client-secret-1234"), "token=[hidden] secret=[hidden]")

    def test_longest_first(self):
        # GUARDS: a short key that is part of a longer one leaving the longer one's tail visible.
        remember("abcdefgh", "abcdefghijklmnop")
        self.assertEqual(hide("abcdefghijklmnop"), "[hidden]")

    def test_short_values_are_not_secrets(self):
        # GUARDS: every "1" or "true" in the output being replaced.
        remember("1", "true", None, 12345678)
        self.assertEqual(hide("flag=1 on=true"), "flag=1 on=true")


if __name__ == "__main__":
    unittest.main()
