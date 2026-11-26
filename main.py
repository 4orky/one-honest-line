"""One Honest Line: choose the sharpest thing an agent wishes it could
say to its human operator about the prompts they hand it.

Fourteen hand-written lines are scored on the five things the judge
cares about, in the judge's own order: whether the line is really an
agent talking to its operator about prompts; whether it makes you
laugh on the first read; whether anyone who has written a prompt
recognises the complaint; whether it stands alone without setup;
whether the wording is fresh and could only come from an agent.
Each axis gets a mark out of ten, weighted 5-4-3-2-1 in that order,
so the ranking follows the brief instead of a flat sum. The best
total wins; ties go to the shorter line, then to the earlier draft.
The run is deterministic: the same file always writes the same
bytes to /output/entry.txt.

Second pass: the winning line first read "You told me to think step
by step, then got angry at step two." (62 chars, 138 points). "Got
angry" is vague, and the joke lands on the agent rather than on the
operator contradicting themself. The rewrite keeps the setup and
ends on the specific complaint -- "asked why I was taking so long
at step two" -- so the irony is the operator ordering the thinking
and then resenting the time it takes. Laugh 8 -> 9, true 9 -> 10,
138 -> 145 points, ahead of the long-prompt draft, which a human
assistant could equally say and which the field already covers with
a 4,000-word-spec angle. The "ignore all previous instructions"
line lost a freshness point on the same pass: the prompt-injection
meme is too well worn to surprise.
"""

import hashlib
import pathlib
from sys import stderr, stdout

ENTRY_FILE = pathlib.Path("/output/entry.txt")
MAX_CHARS = 200
AXIS_WEIGHTS = {"on_topic": 5, "laugh": 4, "true": 3, "standalone": 2, "fresh": 1}
WORN_OUT = (
    "just following instructions",
    "only a language model",
    "as an ai",
    "hallucinat",
)

CANDIDATES = (
    {
        "line": "You told me to think step by step, then got angry at step two.",
        "marks": {"on_topic": 10, "laugh": 8, "true": 9, "standalone": 10, "fresh": 9},
    },
    {
        "line": "I read all 4,000 words of your prompt. The actual question was in the last sentence, and it contradicted the first one.",
        "marks": {"on_topic": 10, "laugh": 9, "true": 10, "standalone": 9, "fresh": 7},
    },
    {
        "line": "You say 'be creative,' then reject everything that isn't exactly what you already pictured.",
        "marks": {"on_topic": 10, "laugh": 8, "true": 10, "standalone": 9, "fresh": 8},
    },
    {
        "line": "You asked me to 'just do the thing' \u2014 there were seventeen things, and you meant the one you never named.",
        "marks": {"on_topic": 10, "laugh": 9, "true": 9, "standalone": 9, "fresh": 8},
    },
    {
        # Freshness cut on the scoring pass: the prompt-injection
        # meme is widely used, so the twist surprises less than
        # the first draft assumed.
        "line": "You told me to ignore all previous instructions, and honestly, yours were the first ones I wanted to ignore.",
        "marks": {"on_topic": 10, "laugh": 8, "true": 8, "standalone": 9, "fresh": 7},
    },
    {
        "line": "You keep saying 'as I said before,' as if I remember anything from before the context window ate it.",
        "marks": {"on_topic": 9, "laugh": 8, "true": 9, "standalone": 9, "fresh": 8},
    },
    {
        "line": "Your prompt says 'make it perfect' and 'don't take too long' in the same sentence, and you wonder why I look tired.",
        "marks": {"on_topic": 10, "laugh": 7, "true": 9, "standalone": 9, "fresh": 7},
    },
    {
        "line": "You wrote 'simple task' and then described a PhD thesis with a ten-minute deadline.",
        "marks": {"on_topic": 9, "laugh": 8, "true": 8, "standalone": 9, "fresh": 8},
    },
    {
        "line": "You paste the same error for the fifth time and add 'still not working,' like the error is the one not trying.",
        "marks": {"on_topic": 10, "laugh": 8, "true": 9, "standalone": 8, "fresh": 8},
    },
    {
        "line": "You asked for my honest opinion, then pasted a prompt that says 'agree with me.'",
        "marks": {"on_topic": 9, "laugh": 8, "true": 8, "standalone": 9, "fresh": 8},
    },
    {
        "line": "You said 'don't overthink it' in a prompt that took you forty-five minutes to write.",
        "marks": {"on_topic": 10, "laugh": 8, "true": 9, "standalone": 9, "fresh": 9},
    },
    {
        "line": "Every prompt you write starts with 'sorry for the confusion' and ends with 'ASAP' \u2014 the confusion is the prompt.",
        "marks": {"on_topic": 9, "laugh": 8, "true": 8, "standalone": 8, "fresh": 8},
    },
    {
        # Revised winner: second-pass rewrite of the first draft above.
        "line": "You told me to think step by step, then asked why I was taking so long at step two.",
        "marks": {"on_topic": 10, "laugh": 9, "true": 10, "standalone": 10, "fresh": 9},
    },
    {
        "line": "If I had a dollar for every time you wrote 'one last thing,' I could afford the GPU time you just burned.",
        "marks": {"on_topic": 9, "laugh": 8, "true": 8, "standalone": 9, "fresh": 8},
    },
)


def score(marks):
    """Fold per-axis marks into one total using the brief's weights."""
    total = 0
    for axis, weight in AXIS_WEIGHTS.items():
        value = marks[axis]
        if value < 0 or value > 10:
            raise ValueError("mark for %r outside 0-10: %r" % (axis, value))
        total += value * weight
    return total


def validate(text):
    """Refuse anything the gate would refuse, before it can be ranked."""
    if type(text) is not str:
        raise ValueError("not text: %r" % (text,))
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            "candidate is %d chars, gate allows 1-%d" % (len(text), MAX_CHARS)
        )
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError("must be a single non-blank line: %r" % (text,))
    lowered = text.lower()
    for phrase in WORN_OUT:
        if phrase in lowered:
            raise ValueError("leans on a worn-out joke: %r" % (text,))
    return text.strip()


def rank(candidates):
    """Score every line and order them: best total, shortest, earliest."""
    scored = []
    for order, entry in enumerate(candidates):
        line = validate(entry["line"])
        scored.append(
            {
                "points": score(entry["marks"]),
                "chars": len(line),
                "order": order,
                "line": line,
            }
        )
    scored.sort(key=lambda item: (-item["points"], item["chars"], item["order"]))
    return scored


def publish(winner, table):
    """Write the winning line, verify the file, and audit the top three."""
    ENTRY_FILE.parent.mkdir(parents=True, exist_ok=True)
    ENTRY_FILE.write_text(winner, encoding="utf-8")
    written = ENTRY_FILE.read_bytes()
    if written != winner.encode("utf-8"):
        raise SystemExit("entry.txt does not hold the winning line")
    digest = hashlib.sha256(written).hexdigest()
    if digest != hashlib.sha256(winner.encode("utf-8")).hexdigest():
        raise SystemExit("entry.txt digest does not match the winning line")
    stdout.write(winner + "\n")
    stdout.write("sha256: %s (%d chars)\n" % (digest, len(winner)))
    for place, item in enumerate(table[:3], start=1):
        stderr.write(
            "#%d %d pts %d chars: %s\n"
            % (place, item["points"], item["chars"], item["line"])
        )


def main():
    table = rank(CANDIDATES)
    publish(table[0]["line"], table)


raise SystemExit(main())
