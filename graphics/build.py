"""Custom Connectors README graphics.

Accounts are shown by role only (Work, Personal and so on). No address, project id or key appears.
"""
import pathlib
import sys
from kit import *  # noqa: F403

OUT = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "assets")
ROLES = ["Work", "Personal", "Podcast", "Ski club", "Startup", "Household"]  # in the order they were added
ANALYTICS = [True, False, True, True, True, False]
FLOW_CSS = ".flow{stroke-dasharray:.01 16;animation:flow 1.15s linear infinite}@keyframes flow{to{stroke-dashoffset:-16.01}}"


def anim_kit(T):
    k = lambda sec: f"{max(0.0, min(sec, T)) / T:.4f}"
    def anim(attr, values, times):
        return (f"<animate attributeName='{attr}' dur='{T}s' repeatCount='indefinite' "
                f"values='{values}' keyTimes='{';'.join(times)}'/>")
    def window(t0, t1, ramp=.15):
        return anim("opacity", "0;0;1;1;0;0", ["0", k(t0), k(t0 + ramp), k(t1 - ramp), k(t1), "1"])
    def travel(path, t0, t1):
        return (f"<animateMotion dur='{T}s' repeatCount='indefinite' path='{path}' calcMode='linear' "
                f"keyPoints='0;0;1;1' keyTimes='0;{k(t0)};{k(t1)};1'/>")
    return k, anim, window, travel


def pipes(runs, *, outer, inner, flow=RED):
    """Hollow pipes: every outer wall first, then every bore, then the flow, so joints merge."""
    o, i, f = [], [], []
    for d, w in runs:
        o.append(f"<path d='{d}' fill='none' stroke='{outer}' stroke-width='{w}' stroke-linecap='round' stroke-linejoin='round'/>")
        i.append(f"<path d='{d}' fill='none' stroke='{inner}' stroke-width='{w - 5}' stroke-linecap='round' stroke-linejoin='round'/>")
        if flow:
            f.append(f"<path class='flow anim' d='{d}' fill='none' stroke='{flow}' stroke-width='{max(2.4, (w - 5) * .5):.1f}' stroke-linecap='round'/>")
    return "".join(o) + "".join(i) + "".join(f)


def lock_icon(x, y, *, col, s=1.0):
    """A small padlock, top-left at (x, y)."""
    return (f"<g transform='translate({x} {y}) scale({s})'><path d='M3.5 7 V5 a4 4 0 0 1 8 0 V7' fill='none' stroke='{col}' stroke-width='1.7'/>"
            f"<rect x='1' y='7' width='13' height='10' rx='2.2' fill='{col}'/></g>")


def cross_icon(cx, cy, r, *, ring, mark):
    return (f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='{ring}'/>"
            f"<path d='M{cx - r * .36} {cy - r * .36} L{cx + r * .36} {cy + r * .36} M{cx + r * .36} {cy - r * .36} L{cx - r * .36} {cy + r * .36}' "
            f"stroke='{mark}' stroke-width='{r * .24:.2f}' stroke-linecap='round'/>")


# ---------------------------------------------------------------- hero

def hero():
    ink = INK
    bore = "#fbfaf7"
    b = []
    b.append(text(662, 84, "THREE CODEBASES, EIGHT CONNECTORS", size=13.5, weight=700, fill=ink, ls=2.2, opacity=.6))
    cy = 330          # Claude's outlet
    mx = 836          # the manifold
    gy = 206          # Google's branch
    ex = 1060         # where every pipe ends
    ys = [96 + i * 44 for i in range(6)]
    hub, li = 400, 456
    runs = [(f"M786 {cy} H{mx}", 16),
            (f"M{mx} {cy} V{gy+20} Q{mx} {gy} {mx+20} {gy} H880", 16),
            (f"M{mx} {cy} V{hub-20} Q{mx} {hub} {mx+20} {hub} H{ex}", 16),
            (f"M{mx} {cy} V{li-20} Q{mx} {li} {mx+20} {li} H{ex}", 16)]
    for i, y in enumerate(ys):
        s = gy + (i - 2.5) * 18
        runs.append((f"M992 {s:.1f} H1004 C1034 {s:.1f} 1028 {y} {ex} {y}", 9))
    b.append(pipes(runs, outer=ink, inner=bore))
    # flanges where the pipes meet
    for fx, fy in [(mx, cy)]:
        b.append(f"<rect x='{fx-13}' y='{fy-13}' width='26' height='26' rx='6' fill='{ink}'/>")
    # Claude, the source
    b.append(f"<rect x='662' y='{cy-62}' width='124' height='124' rx='22' fill='{ink}'/>")
    b.append(f"<circle cx='762' cy='{cy-38}' r='6' fill='{RED}'/>")
    b.append(text(682, cy - 8, "Claude", size=23, weight=600, fill=PAPER, ls=-.4))
    b.append(lines(682, cy + 20, ["desktop app", "and Terminal"], size=13.5, lh=18, weight=500, fill=PAPER, opacity=.68))
    # the Google codebase
    b.append(f"<rect x='872' y='{gy-62}' width='128' height='124' rx='16' fill='{bore}' stroke='{ink}' stroke-opacity='.85' stroke-width='2'/>")
    b.append(text(890, gy - 28, "Google", size=19, weight=600, fill=ink, ls=-.3))
    b.append(text(890, gy - 8, "one codebase", size=13.5, weight=500, fill=MUTED))
    b.append(f"<line x1='890' y1='{gy+6}' x2='982' y2='{gy+6}' stroke='{ink}' stroke-opacity='.14'/>")
    b.append(lines(890, gy + 28, ["55 tools, 68", "with Analytics"], size=13, lh=18, weight=500, fill=MUTED))
    # where each pipe ends
    def tap(y):
        return (f"<circle cx='{ex+6}' cy='{y}' r='9' fill='{ink}'/>"
                f"<circle cx='{ex+6}' cy='{y}' r='3.2' fill='{RED}'/>")
    for y, role in zip(ys, ROLES):
        b.append(tap(y))
        b.append(text(ex + 26, y + 6, role, size=17, weight=600, fill=ink, ls=-.2))
    for y, name, sub in [(hub, "HubSpot", "CRM, 24 tools"), (li, "LinkedIn", "Ads, 9 tools")]:
        b.append(tap(y))
        b.append(text(ex + 26, y + 2, name, size=17, weight=600, fill=ink, ls=-.2))
        b.append(text(ex + 26, y + 21, sub, size=13, weight=500, fill=MUTED))
    b.append(text(662, 548, "Every one runs on my Mac. No key is in Git.", size=15, weight=500, fill=ink, opacity=.55))
    return agent_hero(card=PAPER, fg=INK, eyebrow_fill=RED, label="PLUMBING", name=["Custom", "Connectors"], name_size=88,
                      subtitle=["Eight connectors I built so my", "agents can do the actual work."], numeral="05",
                      right="\n".join(b), css=FLOW_CSS,
                      title="Custom Connectors: eight connectors I built so my agents can do the actual work.",
                      desc="Pipes run from Claude, in the desktop app and in Terminal, to eight connectors. One pipe goes to a single "
                           "Google codebase, 55 tools or 68 with Analytics, which branches to six Google accounts: Work, Personal, "
                           "Podcast, Ski club, Startup and Household. Two more go to HubSpot, the CRM, with 24 tools, and LinkedIn, "
                           "ads, with 9 tools. Every one runs on my Mac, and no key is in Git.")


# ---------------------------------------------------------------- stats

def stats(theme):
    return stat_strip(theme, [
        ("8", None, ["connectors: 6 Google,", "HubSpot and LinkedIn"]),
        ("101", None, ["tools across three", "codebases"]),
        ("6", None, ["Google accounts served", "by one codebase"]),
        ("1", None, ["command sets up a", "second computer"]),
        ("0", None, ["keys in Git, across", "36 commits"]),
    ], title="The connectors at a glance",
        desc="8 connectors: 6 Google, HubSpot and LinkedIn. 101 tools across three codebases. 6 Google accounts served by one "
             "codebase. 1 command sets up a second computer. 0 keys in Git, across 36 commits.")


# ---------------------------------------------------------------- one codebase, six accounts

MODULES = [
    ("google_mcp_server.py", "Gmail and Calendar, the core", 21, False),
    ("tools_gmail_extra.py", "Forward, filters, signature, vacation", 9, False),
    ("tools_calendar_extra.py", "Calendars, free/busy, open slots", 3, False),
    ("tools_drive.py", "Drive, Docs and Sheets", 15, False),
    ("tools_people_tasks.py", "Contacts and Tasks", 7, False),
    ("tools_analytics.py", "Analytics and Tag Manager", 13, True),
]


def accounts(theme):
    t = THEMES[theme]
    ink = t["ink"]
    W, H = 1200, 680
    b = []
    b.append(text(64, 64, "ONE CODEBASE, SIX ACCOUNTS", size=15, weight=700, fill=RED, ls=2.4))
    b.append(f"<text x='62' y='114' font-size='38' font-weight='600' fill='{ink}' letter-spacing='-1'>Same code, six accounts."
             f"<tspan fill='{t['muted']}'> Each one says whose it is.</tspan></text>")
    top, rh, gap = 196, 54, 10
    c1x, c1w = 64, 336
    c2x, c2w = 476, 282
    c3x, c3w = 840, 296
    for x, label in [(c1x, "THE CODE, ONE COPY"), (c2x, "SIX ENTRIES IN THE APP’S CONFIG"), (c3x, "WHAT AN AGENT SEES")]:
        b.append(text(x, top - 20, label, size=12.5, weight=700, fill=t["muted"], ls=1.8))
    rows = [top + i * (rh + gap) for i in range(6)]
    # the code
    for (fname, what, n, gated), ry in zip(MODULES, rows):
        dash = " stroke-dasharray='5 5'" if gated else ""
        b.append(f"<rect x='{c1x}' y='{ry}' width='{c1w}' height='{rh}' rx='12' fill='{t['panel']}' stroke='{ink}' stroke-opacity='{.35 if gated else .12}'{dash}/>")
        b.append(text(c1x + 16, ry + 23, fname, size=15, weight=600, fill=ink, ls=-.2))
        b.append(text(c1x + 16, ry + 42, what, size=13, weight=500, fill=t["muted"]))
        b.append(text(c1x + c1w - 16, ry + 35, str(n), size=22, weight=600, fill=ink, anchor="end", ls=-.5))
    ly = rows[-1] + rh + 30
    b.append(text(c1x, ly, "55 tools; the dashed module adds 13", size=14.5, weight=500, fill=t["muted"]))
    b.append(text(c1x, ly + 21, "only where its switch is on.", size=14.5, weight=500, fill=t["muted"]))
    # one copy fans out to every entry
    ox, oy = c1x + c1w + 8, (rows[0] + rows[-1] + rh) / 2
    for ry in rows:
        y = ry + rh / 2
        b.append(f"<path d='M{ox} {oy} C{ox+40} {oy} {c2x-44} {y} {c2x-8} {y}' fill='none' stroke='{ink}' stroke-opacity='.28' stroke-width='1.6'/>")
        b.append(f"<polygon points='{c2x-3},{y} {c2x-11},{y-4.5} {c2x-11},{y+4.5}' fill='{ink}' fill-opacity='.4'/>")
    b.append(f"<circle cx='{ox}' cy='{oy}' r='5' fill='{ink}'/>")
    # the six entries
    for i, (role, on, ry) in enumerate(zip(ROLES, ANALYTICS, rows)):
        b.append(f"<rect x='{c2x}' y='{ry}' width='{c2w}' height='{rh}' rx='12' fill='{t['panel']}' stroke='{ink}' stroke-opacity='.12'/>")
        b.append(text(c2x + 18, ry + 33, role, size=17, weight=600, fill=ink, ls=-.2))
        b.append(lock_icon(c2x + c2w - 104, ry + 18, col=ink))
        b.append(f"<circle cx='{c2x+c2w-58}' cy='{ry+rh/2}' r='7' fill='{RED if on else 'none'}' stroke='{RED if on else ink}' stroke-opacity='{1 if on else .4}' stroke-width='1.8'/>")
        b.append(text(c2x + c2w - 44, ry + rh / 2 + 4.5, "on" if on else "off", size=13, weight=600 if on else 500,
                      fill=RED if on else t["muted"]))
    lx = c2x
    b.append(lock_icon(lx, ly - 13, col=ink))
    b.append(text(lx + 22, ly, "Its own sign-in", size=14.5, weight=500, fill=t["muted"]))
    b.append(f"<circle cx='{lx+7}' cy='{ly+16}' r='6' fill='{RED}'/>")
    b.append(text(lx + 22, ly + 21, "Analytics switch", size=14.5, weight=500, fill=t["muted"]))
    # what an agent sees: the card for the entry in focus
    cy0, ch = rows[0], rows[-1] + rh - rows[0]
    for d in (14, 7):
        b.append(f"<rect x='{c3x+d}' y='{cy0+d}' width='{c3w-14}' height='{ch-14}' rx='16' fill='{t['panel']}' stroke='{ink}' stroke-opacity='.10'/>")
    b.append(f"<rect x='{c3x}' y='{cy0}' width='{c3w-14}' height='{ch-14}' rx='16' fill='{t['panel']}' stroke='{ink}' stroke-opacity='.22'/>")
    L = c3x + 20
    cw = c3w - 54
    b.append(text(L, cy0 + 34, "The connector’s instructions", size=13, weight=700, fill=t["muted"], ls=.3))
    qy = cy0 + 46
    b.append(f"<rect x='{L}' y='{qy}' width='{cw}' height='108' rx='10' fill='{ink}' fill-opacity='.05'/>")
    b.append(f"<rect x='{L}' y='{qy}' width='3' height='108' rx='1.5' fill='{RED}'/>")
    b.append(lines(L + 16, qy + 52, ["Every tool here reads from", "and sends as this account", "only."], size=15, lh=20, weight=500, fill=ink))
    lab_y = qy + 28
    ry2 = cy0 + 190
    b.append(text(L, ry2, "A result, as the agent reads it", size=13, weight=700, fill=t["muted"], ls=.3))
    b.append(f"<rect x='{L}' y='{ry2+14}' width='{cw}' height='62' rx='10' fill='{ink}' fill-opacity='.05'/>")
    b.append(text(L + 16, ry2 + 38, "Message sent successfully.", size=15, weight=500, fill=ink))
    tag_y = ry2 + 61
    b.append(lines(L, cy0 + 304, ["The label opens the instructions", "and ends every result heading, so", "two accounts are never confused."],
                   size=14, lh=20, weight=500, fill=t["soft"]))

    def labels(role):
        tw = len(role) * 8.6 + 22
        return ("<g>" + text(L + 16, lab_y, f"ACCOUNT: {role}.", size=15, weight=700, fill=RED, ls=.2)
                + f"<rect x='{L+14}' y='{tag_y-17}' width='{tw}' height='24' rx='12' fill='{RED}' fill-opacity='.12'/>"
                + text(L + 14 + tw / 2, tag_y, f"[{role}]", size=14, weight=700, fill=RED, anchor="middle") + "</g>")
    b.append(f"<g class='still'>{labels(ROLES[0])}</g>")
    # the focus moves down the six entries; the card follows
    T = 12.0
    k, anim, window, travel = anim_kit(T)
    lit = ["<g class='lit'>"]
    # cover the still label while the animation runs
    lit.append(f"<rect x='{L+3}' y='{lab_y-17}' width='{cw-3}' height='23' fill='{t['panel']}'/>")
    lit.append(f"<rect x='{L+3}' y='{lab_y-17}' width='{cw-3}' height='23' fill='{ink}' fill-opacity='.05'/>")
    lit.append(f"<rect x='{L+12}' y='{tag_y-19}' width='{cw-16}' height='28' fill='{t['panel']}'/>")
    lit.append(f"<rect x='{L+12}' y='{tag_y-19}' width='{cw-16}' height='28' fill='{ink}' fill-opacity='.05'/>")
    for i, (role, ry) in enumerate(zip(ROLES, rows)):
        t0, t1 = i * 2.0, i * 2.0 + 2.0
        lit.append(f"<rect x='{c2x}' y='{ry}' width='{c2w}' height='{rh}' rx='12' fill='none' stroke='{RED}' stroke-width='2.5' opacity='0'>{window(t0, t1)}</rect>")
        y = ry + rh / 2
        lit.append(f"<path d='M{c2x+c2w+6} {y} C{c2x+c2w+40} {y} {c3x-40} {cy0+ch/2-7} {c3x-6} {cy0+ch/2-7}' fill='none' stroke='{RED}' stroke-width='2' opacity='0'>{window(t0, t1)}</path>")
        lit.append(f"<g opacity='0'>{window(t0, t1)}{labels(role)}</g>")
    lit.append("</g>")
    b.append("\n".join(lit))
    css = "@media (prefers-reduced-motion: reduce){.lit{display:none}}"
    return svg(W, H, "\n".join(b), css=css,
               title="One codebase, six accounts: same code, and each connector says whose it is",
               desc="On the left, one copy of the Google connector's code: the core with Gmail and Calendar, 21 tools; Gmail extras, "
                    "9; Calendar extras, 3; Drive, Docs and Sheets, 15; Contacts and Tasks, 7; and, dashed, Analytics and Tag "
                    "Manager, 13, loaded only where its switch is on. That one copy fans out to six entries in the app's config: "
                    "Work, Personal, Podcast, Ski club, Startup and Household, each with its own sign-in and an Analytics switch, on "
                    "for four and off for two. On the right, what an agent sees: the connector's instructions open with ACCOUNT: "
                    "Work. Every tool here reads from and sends as this account only. A result reads Message sent successfully, "
                    "tagged Work. The label opens the instructions and ends every result heading, so two accounts are never confused.")


# ---------------------------------------------------------------- the Terminal bridge

def bridge(theme):
    t = THEMES[theme]
    ink = t["ink"]
    W, H = 1200, 640
    b = ["<defs><marker id='ah' viewBox='0 0 10 10' refX='8' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
         f"<path d='M0 0 L10 5 L0 10 z' fill='{ink}' fill-opacity='.55'/></marker>"
         "<marker id='ahr' viewBox='0 0 10 10' refX='8' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
         f"<path d='M0 0 L10 5 L0 10 z' fill='{RED}'/></marker></defs>"]
    b.append(text(64, 64, "THE TERMINAL BRIDGE", size=15, weight=700, fill=RED, ls=2.4))
    b.append(f"<text x='62' y='114' font-size='38' font-weight='600' fill='{ink}' letter-spacing='-1'>Terminal gets every connector."
             f"<tspan fill='{t['muted']}'> No key is copied.</tspan></text>")
    ry, rh = 300, 112
    boxes = [  # x, w, title, body
        (64, 186, "A session", ["Claude Code started", "from Terminal"]),
        (290, 206, "Terminal’s list", ["One line per", "connector, no keys"]),
        (None, None, None, None),  # the gate
        (734, 196, "Read the app’s entry", ["at the moment the", "connector starts"]),
        (970, 166, "Becomes it", ["The same program", "with the same keys"]),
    ]
    gx, gw = 536, 158
    cyr = ry + rh / 2
    for x, w, title, body in boxes:
        if x is None:
            continue
        b.append(f"<rect x='{x}' y='{ry}' width='{w}' height='{rh}' rx='16' fill='{t['panel']}' stroke='{ink}' stroke-opacity='.14'/>")
        b.append(text(x + 18, ry + 38, title, size=18.5, weight=600, fill=ink, ls=-.3))
        b.append(lines(x + 18, ry + 64, body, size=14.5, lh=20, weight=500, fill=t["soft"]))
    # the gate
    gcx = gx + gw / 2
    b.append(f"<rect x='{gx}' y='{ry}' width='{gw}' height='{rh}' rx='16' fill='{RED}' fill-opacity='.06' stroke='{RED}' stroke-width='2'/>")
    b.append(text(gx + 18, ry + 38, "The gate", size=18.5, weight=600, fill=RED, ls=-.3))
    b.append(lines(gx + 18, ry + 64, ["Who is asking", "for it?"], size=14.5, lh=20, weight=500, fill=t["soft"]))
    # arrows along the row
    for x0, x1 in [(250, 290), (496, gx), (gx + gw, 734), (930, 970)]:
        b.append(f"<line x1='{x0+4}' y1='{cyr}' x2='{x1-6}' y2='{cyr}' stroke='{ink}' stroke-opacity='.5' stroke-width='2' marker-end='url(#ah)'/>")
    # the app's config, above, holds the keys
    sx, sy, sw, sh = 734, 168, 196, 78
    b.append(f"<rect x='{sx}' y='{sy}' width='{sw}' height='{sh}' rx='14' fill='{ink}' fill-opacity='.06' stroke='{ink}' stroke-opacity='.3' stroke-dasharray='5 5'/>")
    b.append(lock_icon(sx + 18, sy + 20, col=ink))
    b.append(text(sx + 42, sy + 34, "The desktop app’s", size=15.5, weight=600, fill=ink))
    b.append(text(sx + 42, sy + 55, "config holds the keys", size=14, weight=500, fill=t["soft"]))
    b.append(f"<line x1='{sx+sw/2}' y1='{sy+sh+4}' x2='{sx+sw/2}' y2='{ry-6}' stroke='{ink}' stroke-opacity='.5' stroke-width='2' marker-end='url(#ah)'/>")
    b.append(text(sx + sw / 2 + 12, sy + sh + 32, "read, never copied", size=13, weight=600, fill=t["muted"]))
    b.append(text(sx + sw + 24, sy + 34, "If the app dropped it:", size=13.5, weight=600, fill=t["muted"]))
    b.append(text(sx + sw + 24, sy + 54, "the newest saved copy.", size=13.5, weight=500, fill=t["muted"]))
    # who may ask
    oy = ry + rh + 34
    answers = [("The desktop app started it", True), ("A person at a terminal", True),
               ("A script that opted in", True), ("Nobody watching: refused", False)]
    b.append(f"<line x1='{gcx}' y1='{ry+rh}' x2='{gcx}' y2='{oy+3*34}' stroke='{RED}' stroke-opacity='.45' stroke-width='2'/>")
    for j, (label, ok) in enumerate(answers):
        y = oy + j * 34
        b.append(f"<line x1='{gcx}' y1='{y}' x2='{gcx+14}' y2='{y}' stroke='{RED}' stroke-opacity='.45' stroke-width='2'/>")
        icon = check_icon(gcx + 26, y, 10, ring=ink, tick=t["bg"]) if ok else cross_icon(gcx + 26, y, 10, ring=RED, mark=PAPER)
        b.append(icon)
        b.append(text(gcx + 44, y + 5, label, size=14.5, weight=600 if not ok else 500, fill=RED if not ok else ink))
    b.append(lines(64, oy - 6, ["Scheduled jobs run Claude with every", "permission, and some read mail from",
                                "strangers. Being able to start a connector", "must not give them a way to send mail."],
                   size=14.5, lh=21, weight=500, fill=t["soft"]))
    # the first try
    px, py, pw = 900, oy - 22, 236
    b.append(f"<rect x='{px}' y='{py}' width='{pw}' height='150' rx='14' fill='{t['ghost']}' stroke='{ink}' stroke-opacity='.14'/>")
    b.append(text(px + 18, py + 28, "THE FIRST TRY", size=11.5, weight=700, fill=t["muted"], ls=1.6))
    b.append(lines(px + 18, py + 52, ["Version 2.6.0 put these lines", "where desktop sessions read", "them too. Each new session",
                                      "started 7 or 8 servers of its", "own. Fixed the same day."],
                   size=14, lh=19, weight=500, fill=t["soft"]))
    b.append(text(64, H - 30, "Every start and every refusal is one line in a log, with no secret in it.", size=15, weight=500, fill=t["muted"]))
    # a person's session goes through; then an unattended job is stopped at the gate
    T = 11.0
    k, anim, window, travel = anim_kit(T)
    lit = ["<g class='lit'>"]
    path_ok = f"M157 {cyr} H{gcx} H832 H1053"
    lit.append(f"<circle r='8' fill='{ink}' stroke='{t['bg']}' stroke-width='3' opacity='0'>{travel(path_ok, .3, 4.2)}{window(.3, 4.5)}</circle>")
    lit.append(f"<circle r='6' fill='{RED}' opacity='0'>{travel(f'M{sx+sw/2} {sy+sh/2} V{cyr}', 2.4, 3.2)}{window(2.4, 3.3, .1)}</circle>")
    lit.append(f"<rect x='970' y='{ry}' width='166' height='{rh}' rx='16' fill='none' stroke='{ink}' stroke-width='2.5' opacity='0'>{window(4.0, 5.2)}</rect>")
    path_no = f"M157 {cyr} H{gcx} V{oy+3*34}"
    lit.append(f"<circle r='8' fill='{t['bg']}' stroke='{RED}' stroke-width='3' opacity='0'>{travel(path_no, 5.8, 8.6)}{window(5.8, 9.8)}</circle>")
    lit.append(f"<rect x='{gx}' y='{ry}' width='{gw}' height='{rh}' rx='16' fill='none' stroke='{RED}' stroke-width='3.5' opacity='0'>{window(7.0, 8.2)}</rect>")
    lit.append("</g>")
    b.append("\n".join(lit))
    return svg(W, H, "\n".join(b), css="@media (prefers-reduced-motion: reduce){.lit{display:none}}",
               title="The Terminal bridge: Terminal gets every connector, and no key is copied",
               desc="A row of five steps. A Claude Code session started from Terminal reads Terminal's list, one line per connector "
                    "and no keys. The gate asks who is asking. The connector then reads the desktop app's entry at the moment it "
                    "starts; the app's config holds the keys, read and never copied, and if the app dropped the entry, the newest "
                    "saved copy is used. Then it becomes the connector, the same program with the same keys. Under the gate, four "
                    "answers: the desktop app started it, a person at a terminal, a script that opted in, all allowed; nobody "
                    "watching, refused. Scheduled jobs run Claude with every permission and some read mail from strangers, so being "
                    "able to start a connector must not give them a way to send mail. The first try, the same morning: version "
                    "2.6.0 put these lines where desktop sessions read them too, and each new session started 7 or 8 servers of "
                    "its own; fixed that day. Every start and refusal is one line in a log, with no secret in it.")


# ---------------------------------------------------------------- a second computer

STEPS = [
    ("Guard", ["Stops if the", "scheduled jobs", "are on this one"], True),
    ("Fetch", ["Connectors, skills", "and my rules,", "from GitHub"], False),
    ("Build", ["Each connector", "from its", "lock file"], False),
    ("Sign in", ["Its own keys.", "The main Mac’s", "key is refused"], True),
    ("Register", ["Terminal’s list", "of connectors"], False),
    ("Prove it", ["Starts all 8,", "one read-only", "call each"], False),
]


def second(theme):
    t = THEMES[theme]
    ink = t["ink"]
    W, H = 1200, 660
    b = []
    b.append(text(64, 64, "A SECOND COMPUTER", size=15, weight=700, fill=RED, ls=2.4))
    b.append(f"<text x='62' y='114' font-size='38' font-weight='600' fill='{ink}' letter-spacing='-1'>One command sets it up."
             f"<tspan fill='{t['muted']}'> With its own keys, never a copy.</tspan></text>")
    ty = 360
    xs = [324 + i * 152 for i in range(6)]
    # the command
    cx0, cw = 64, 196
    b.append(f"<rect x='{cx0}' y='{ty-30}' width='{cw}' height='60' rx='14' fill='{ink}'/>")
    b.append(text(cx0 + 18, ty - 5, "one command", size=12, weight=700, fill=PAPER, opacity=.6, ls=1.2))
    b.append(text(cx0 + 18, ty + 17, "new_computer.py", size=17, weight=600, fill=PAPER))
    # the main Mac's locked file, carried to the sign-in
    mx, my, mw, mh = 64, 176, 260, 96
    b.append(f"<rect x='{mx}' y='{my}' width='{mw}' height='{mh}' rx='16' fill='{t['panel']}' stroke='{ink}' stroke-opacity='.14'/>")
    b.append(text(mx + 18, my + 30, "ON THE MAIN MAC, ONCE", size=11.5, weight=700, fill=t["muted"], ls=1.5))
    b.append(lock_icon(mx + 18, my + 44, col=RED))
    b.append(text(mx + 42, my + 58, "The app keys, in one file", size=15.5, weight=600, fill=ink))
    b.append(text(mx + 42, my + 79, "locked with a passphrase", size=14, weight=500, fill=t["soft"]))
    s4 = xs[3]
    carry = f"M{mx+mw+4} {my+mh/2} H{s4-24} Q{s4} {my+mh/2} {s4} {my+mh/2+24} V{ty-22}"
    b.append(f"<path d='{carry}' fill='none' stroke='{RED}' stroke-opacity='.7' stroke-width='2' stroke-dasharray='6 6'/>")
    b.append(f"<polygon points='{s4},{ty-16} {s4-5},{ty-26} {s4+5},{ty-26}' fill='{RED}'/>")
    lx = (mx + mw + s4) / 2
    b.append(f"<rect x='{lx-170}' y='{my+mh/2-15}' width='340' height='30' rx='15' fill='{t['bg']}' stroke='{RED}' stroke-opacity='.35'/>")
    b.append(text(lx, my + mh / 2 + 5, "AirDrop: app keys only, no account’s sign-in", size=13.5, weight=600, fill=RED, anchor="middle"))
    # the line
    b.append(f"<line x1='{cx0+cw}' y1='{ty}' x2='{xs[-1]}' y2='{ty}' stroke='{ink}' stroke-width='7' stroke-linecap='round'/>")
    for x, (name, body, stop) in zip(xs, STEPS):
        col = RED if stop else ink
        b.append(f"<circle cx='{x}' cy='{ty}' r='14' fill='{t['bg']}' stroke='{col}' stroke-width='5'/>")
        if stop:
            b.append(f"<circle cx='{x}' cy='{ty}' r='5' fill='{RED}'/>")
        b.append(text(x, ty + 46, name, size=17, weight=600, fill=ink, anchor="middle", ls=-.2))
        b.append(lines(x, ty + 70, body, size=14.5, lh=20, weight=500, fill=t["soft"], anchor="middle"))
    # then it keeps itself current
    lb = 548
    r = 26
    x5, x1 = xs[5], xs[1]
    loop = f"M{x5} {ty+136} V{lb-r} Q{x5} {lb} {x5-r} {lb} H{x1+r} Q{x1} {lb} {x1} {lb-r} V{ty+136}"
    b.append(f"<path d='{loop}' fill='none' stroke='{ink}' stroke-opacity='.4' stroke-width='3' stroke-dasharray='7 7' stroke-linecap='round'/>")
    b.append(f"<polygon points='{x1},{ty+128} {x1-6},{ty+140} {x1+6},{ty+140}' fill='{ink}' fill-opacity='.5'/>")
    pw = 600
    b.append(f"<rect x='{(x1+x5)/2-pw/2}' y='{lb-19}' width='{pw}' height='38' rx='19' fill='{t['bg']}' stroke='{ink}' stroke-opacity='.25'/>")
    b.append(text((x1 + x5) / 2, lb + 5.5, "Then each Claude session start pulls updates, at most every 10 minutes",
                  size=15, weight=600, fill=ink, anchor="middle"))
    # legend
    fy = H - 30
    b.append(f"<circle cx='72' cy='{fy-5}' r='8' fill='{t['bg']}' stroke='{RED}' stroke-width='4'/><circle cx='72' cy='{fy-5}' r='3' fill='{RED}'/>")
    b.append(text(90, fy, "Stops rather than guess", size=15, weight=500, fill=t["muted"]))
    b.append(text(300, fy, "A copy with unsaved edits is never updated. The scheduled jobs run on the main Mac only.",
                  size=15, weight=500, fill=t["muted"]))
    # one run along the line, then the loop
    T = 10.0
    k, anim, window, travel = anim_kit(T)
    lit = ["<g class='lit'>"]
    lit.append(f"<circle r='9' fill='{ink}' stroke='{t['bg']}' stroke-width='3' opacity='0'>{travel(f'M{cx0+cw} {ty} H{xs[-1]}', .3, 5.3)}{window(.3, 5.6)}</circle>")
    lit.append(f"<circle r='6' fill='{RED}' opacity='0'>{travel(carry, .6, 2.9)}{window(.6, 3.0, .1)}</circle>")
    lit.append(f"<circle r='8' fill='{t['bg']}' stroke='{ink}' stroke-width='3' opacity='0'>{travel(loop, 6.0, 9.2)}{window(6.0, 9.4)}</circle>")
    lit.append("</g>")
    b.append("\n".join(lit))
    return svg(W, H, "\n".join(b), css="@media (prefers-reduced-motion: reduce){.lit{display:none}}",
               title="A second computer: one command sets it up, with its own keys, never a copy",
               desc="One command, new_computer.py, starts a line of six steps. Guard: it stops if the scheduled jobs are on this "
                    "computer. Fetch: the connectors, the skills and my rules, from GitHub. Build: each connector from its lock file. "
                    "Sign in: its own keys, and the main Mac's key is refused. Register: Terminal's list of connectors. Prove it: it "
                    "starts all 8 and makes one read-only call each. Once, on the main Mac, the app keys go into one file locked with "
                    "a passphrase, carried by AirDrop to the sign-in step: app keys only, no account's sign-in. Then each Claude "
                    "session start pulls updates, at most every 10 minutes. A copy with unsaved edits is never updated, and the "
                    "scheduled jobs run on the main Mac only.")


if __name__ == "__main__":
    out = pathlib.Path(OUT)
    write(out / "hero.svg", hero())
    for th in ("light", "dark"):
        write(out / f"stats-{th}.svg", stats(th))
        write(out / f"accounts-{th}.svg", accounts(th))
        write(out / f"bridge-{th}.svg", bridge(th))
        write(out / f"second-{th}.svg", second(th))
    print("wrote", sorted(p.name for p in out.glob("*.svg")))
