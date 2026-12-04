"""Keys: tidying a pasted key, and making sure no output can show one.

Two versions of the same idea, kept different on purpose:

- `tidy_secret` is from the second-computer setup (google-mcp/new_computer.py). Keys and
  client secrets never contain spaces, so it removes every one.
- `clean` and `looks_like_token` are from the LinkedIn connector (save_capi_token.py).
  They remove only line breaks, so that a sentence pasted by mistake stays a sentence
  and is refused, instead of being squeezed into something that looks like a token.

`remember` and `hide` are also from the second-computer setup. Every key the setup
reads or is given is remembered, and every line it prints passes through `hide`.
All copied as they run.
"""
import re

# ---------------------------------------------------------------- output, never a key

SECRETS = set()


def remember(*values):
    for v in values:
        if isinstance(v, str) and len(v) >= 8:
            SECRETS.add(v)


def hide(text):
    text = str(text)
    for s in sorted(SECRETS, key=len, reverse=True):
        text = text.replace(s, "[hidden]")
    return text


def tidy_secret(value):
    """What a paste can add: line breaks, spaces, quotes, a 'Bearer ' prefix, the value twice."""
    v = re.sub(r"\s+", "", value or "").strip("'\"")
    if v.lower().startswith("bearer"):
        v = v[6:]
    half = len(v) // 2
    if len(v) % 2 == 0 and half >= 8 and v[:half] == v[half:]:
        v = v[:half]
    return v


def clean(raw: str) -> str:
    """The token without what a paste can add: line breaks, surrounding quotes, a 'Bearer ' prefix,
    or the same token pasted twice (easy to do when nothing shows on screen)."""
    t = raw.strip().strip("\"'")
    if t.lower().startswith("bearer "):
        t = t[7:].strip()
    t = re.sub(r"[\r\n]+", "", t)  # a token shown wrapped over lines; spaces are NOT removed (prose stays prose)
    half = len(t) // 2
    if len(t) % 2 == 0 and half >= 40 and t[:half] == t[half:]:
        t = t[:half]
    return t


def looks_like_token(t: str) -> bool:
    return len(t) >= 40 and not re.search(r"\s", t) and not t.lower().startswith(("http", "linkedin_"))
