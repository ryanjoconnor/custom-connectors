# The excerpts

Five pieces of the connectors' production code, with tests. They need nothing installed: Python 3.10 or later, then `python3 -m unittest discover -s excerpts -v` from the top of the repo.

| File | What it decides | Why it exists |
|---|---|---|
| [mail.py](mail.py) | How a Gmail message is built, how a reply stays in its thread, who a reply-all goes to, and which label an agent means | Gmail's API takes a whole raw message and does no threading for you. A reply that carries Gmail's own message id instead of the RFC 2822 one sends fine and still lands outside the thread |
| [calendar_slots.py](calendar_slots.py) | Which meeting times are open for everyone, on a 15-minute grid, inside working hours | Google's free/busy call returns only busy blocks. An agent offering times needs the gaps |
| [analytics_filter.py](analytics_filter.py) | How a one-line filter such as `pagePath=~/champions` becomes a Google Analytics report filter | An agent writes a short filter; the GA4 Data API wants nested JSON |
| [keys.py](keys.py) | How a pasted key is tidied, and how every known key is kept out of anything printed | A key pasted at a hidden prompt arrives with line breaks, quotes, a `Bearer ` prefix, or twice. A setup script that prints a key has leaked it |
| [session_gate.py](session_gate.py) | Who is asking for a connector: the desktop app, a person in Terminal, a script that opted in, or nobody | Scheduled jobs on my Mac run Claude with every permission and some read mail from strangers. Being able to start a connector must not give them a way to send mail |

## What is edited

These are copies of the production code, not rewrites. Where code was inline in a tool, it is moved into a function with its lines unchanged, and the file says so ("Lifted"). One parameter is added, marked "Added for this excerpt": a fixed MIME boundary for `build_raw_message`, so a test can pin it. Addresses in the tests are invented `client.example` and `company.example` ones. The logic is unchanged: a script compared each excerpt's syntax tree with the production file's, and it also caught three changes planted to test it.

The connectors themselves have no automated tests. Each change is checked by starting the connector and making a real call, and that is recorded in its changelog. These tests were written for this repo. Each says, in a `GUARDS:` comment, the failure it exists to catch.

## What is not here

Everything that touches a real account: the Google, HubSpot and LinkedIn calls, sign-in, the saved configuration and the setup script's prompts. The [design write-up](../docs/how-it-works.md) covers those, and [the failure log](../docs/rules-from-failures.md) covers why each rule exists.
