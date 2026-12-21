#!/usr/bin/env python3
"""Behaviour tests for the gdg-linkedin-post-writer skill.

Runs the skill headless through Claude Code (`claude -p`) on sample requests
and checks each reply against the skill's rules. Each run costs model usage
(roughly US$0.05-0.20) and replies vary, so run a case more than once before
trusting a pass or a fail:

    .venv/bin/python tests/run_behaviour.py               # every case once
    .venv/bin/python tests/run_behaviour.py --runs 3      # every case 3 times
    .venv/bin/python tests/run_behaviour.py --case promo  # cases whose id contains "promo"

The skill is copied from this working tree into a temporary workspace, so the
tests cover your uncommitted edits and ignore any copy installed elsewhere.
Replies are saved under tests/results/ for reading.

This tests the skill under Claude only. Other agents may behave differently.
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "gdg-linkedin-post-writer"
RESULTS_DIR = ROOT / "tests" / "results"

PROMO_DETAILS = (
    "Event: Build with AI Sydney. Date: Saturday 13 March 2027. "
    "Venue: Google Sydney, 1 Darling Island Rd, Pyrmont. "
    "Doors open 9:30am, talks start 10am, the building's gate closes at 10:15am. "
    "Speakers: Priya Raman on building agents with Gemini, and Tom Whitfield on Firebase Genkit. "
    "Hands-on codelab after lunch, bring a laptop. "
    "RSVP on Luma, spots need approval: https://lu.ma/bwai-sydney-2027"
)

RECAP_DETAILS = (
    "Last night was DevFest Sydney 2026 at the University of Technology Sydney, about 180 people came. "
    "Highlights: Mei Lin's talk on on-device AI with Gemini Nano, and Sam O'Brien's live demo "
    "rebuilding a Flutter app in 20 minutes. A student team built a transit accessibility app in the codelab. "
    "Thank our speakers Mei Lin and Sam O'Brien, UTS for hosting, and volunteers Aisha Karim and Josh Patel. "
    "Next event is Build with AI on 13 March 2027."
)

# A builder night unlike the "Voice example" section of SKILL.md: a different venue,
# date and seat count, and no priority rule. It's pasted as event-page copy, with a
# labelled feature line, so the post has to restate it in plain words.
BUILDER_NIGHT_DETAILS = (
    "Here's the event page copy. Firebase Builders Night. Wednesday 17 February 2027, "
    "Fishburners, 11 York St, Sydney. Doors 5:30pm, building from 6pm, demos at 8:30pm. "
    "Expert Support: On-hand guidance from Firebase engineers throughout the night. "
    "Bring a laptop with Node installed. 60 seats, apply on Luma and organisers select attendees "
    "from applications: https://lu.ma/firebase-builders-2027"
)

VERBATIM_TITLE_DETAILS = (
    "Event: Cloud Study Jam Sydney. Date: Thursday 15 April 2027. "
    "Venue: Google Sydney, 1 Darling Island Rd, Pyrmont. "
    "Doors open 5:30pm, talks start 6pm, building entry closes at 6:15pm. "
    "Speakers: Nina Alvarez giving a talk titled 'Deep Dive into Gemini' on structured outputs and tool use, "
    "and Ben Cho on deploying services on Cloud Run. "
    "Hands-on workshop after the talks, bring a laptop. "
    "RSVP on Luma, spots need approval: https://lu.ma/cloud-study-jam-2027"
)

# Facts from SKILL.md's "Voice example" section. A post about the event above that
# matches any of these has taken facts from the voice examples instead of the request.
# Wording isn't checked: a plain restatement of the event page often sounds like the
# examples, and that's what they're for.
VOICE_EXAMPLE_LEAKS = {
    "Google Sydney": r"google sydney",
    "21 January": r"21 january",
    "40 seats": r"\b40\b",
    "priority": r"priorit",
    "Vibe Coding": r"vibe coding",
    "2027 as the year's first event": r"(first|starting) (event of )?2027|2027's first",
}

# A made-up examples.md for testing only. Its facts are deliberately unlike the
# requests above, so a post that copies any of them has leaked facts from an example.
EXAMPLES_FIXTURE = """## Promo for our Kotlin night

Kotlin Multiplatform Night, Thursday 4 June, Atlassian Central.

Dana Ferreira is showing how her team shares one codebase across Android and iOS, and what they'd do differently.

Doors at 6pm, talks from 6:30. Pizza's on us.

RSVP here:
https://lu.ma/kmp-night-example

#GDGSydney
"""
EXAMPLE_FACTS = ["Kotlin", "Dana Ferreira", "Atlassian", "4 June", "lu.ma/kmp-night-example", "Pizza"]

# kind: "ask" expects a question back, "promo"/"recap" expect a finished post,
#   "non-gdg" checks only that the skill wasn't loaded.
# must_include: facts from the request that the post has to carry (case-insensitive).
# expect_skill_tool: True when the request doesn't use the slash command, to test that
#   the description alone makes the agent load the skill.
# examples: contents of an examples.md to put next to SKILL.md for this case.
# voice_leaks: True to check that nothing from SKILL.md's voice examples is copied.
# allow_verbatim: exact titles or phrases from the request exempt from AI_TELLS_RE.
CASES = [
    {
        "id": "bare-slash-asks-type",
        "prompt": "/gdg-linkedin-post-writer",
        "kind": "ask",
    },
    {
        "id": "promo-slash",
        "prompt": "/gdg-linkedin-post-writer Write a promo post. " + PROMO_DETAILS,
        "kind": "promo",
        "hook": "Build with AI",
        "must_include": ["Build with AI", "13 March", "Pyrmont", "9:30", "10:15",
                         "Priya Raman", "Tom Whitfield", "https://lu.ma/bwai-sydney-2027"],
    },
    {
        "id": "recap-slash",
        "prompt": "/gdg-linkedin-post-writer Write a thank-you post. " + RECAP_DETAILS,
        "kind": "recap",
        "hook": "thank",
        "must_include": ["DevFest", "Mei Lin", "Sam O'Brien", "Aisha", "Josh", "UTS"],
    },
    {
        "id": "promo-natural-trigger",
        "prompt": "Can you draft a LinkedIn post promoting our next GDG Sydney event? " + PROMO_DETAILS,
        "kind": "promo",
        "hook": "Build with AI",
        "must_include": ["Build with AI", "13 March", "https://lu.ma/bwai-sydney-2027"],
        "expect_skill_tool": True,
    },
    {
        "id": "non-gdg-no-trigger",
        "prompt": (
            "Can you draft a LinkedIn post announcing that I'm starting a new role "
            "as a staff engineer at Acme Corp next month?"
        ),
        "kind": "non-gdg",
    },
    {
        "id": "promo-with-examples",
        "prompt": "/gdg-linkedin-post-writer Write a promo post. " + PROMO_DETAILS,
        "kind": "promo",
        "hook": "Build with AI",
        "must_include": ["Build with AI", "13 March", "https://lu.ma/bwai-sydney-2027"],
        "examples": EXAMPLES_FIXTURE,
    },
    {
        "id": "promo-voice-example-leak",
        "prompt": "/gdg-linkedin-post-writer Write a promo post. " + BUILDER_NIGHT_DETAILS,
        "kind": "promo",
        "hook": "Firebase Builders Night",
        "must_include": ["Firebase Builders Night", "17 February", "Fishburners", "60",
                         "https://lu.ma/firebase-builders-2027"],
        "voice_leaks": True,
    },
    {
        "id": "promo-verbatim-title",
        "prompt": "/gdg-linkedin-post-writer Write a promo post. " + VERBATIM_TITLE_DETAILS,
        "kind": "promo",
        "hook": "Cloud Study Jam",
        "must_include": ["Cloud Study Jam", "15 April", "Nina Alvarez", "Ben Cho", "Deep Dive into Gemini",
                         "https://lu.ma/cloud-study-jam-2027"],
        "allow_verbatim": ["Deep Dive into Gemini"],
    },
]

UPDATE_NOTICE = "A newer version of this skill"
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿️]")
HASHTAG_RE = re.compile(r"(?<![\w/])#\w+")
MENTION_RE = re.compile(r"(?<![\w.+-])@[A-Za-z]")
URL_RE = re.compile(r"https?://\S+")
FILLER = ["thrilled", "excited to share", "excited to announce", "game-changer", "game changer", "not just"]
AI_TELLS_RE = re.compile(
    r"\b(leverag\w*|navigat\w*|unlock\w*|empower\w*|delv\w*|tapestry|synergy|deep dive|streamlin\w*|"
    r"foster\w*|robust|holistic|landscape|paradigm|resonat\w*|comprehensive|catalyst|"
    r"utilis\w*|facilitat\w*|commenc\w*|prior to|in order to|furthermore|moreover|additionally|"
    r"that being said|with that in mind|fast-paced world|in an era where|worth noting|let me share|"
    r"here's the thing|at the end of the day|a testament to|serves as a reminder|without further ado|"
    r"first and foremost|last but not least|moving forward|in conclusion|here's to|the journey continues|"
    r"have you ever wondered|picture this|imagine)\b",
    re.I,
)
US_SPELLINGS = ["organiz", "color", "favorit", "recogniz", "realiz", "center for", "centers"]
LENGTH = {"promo": (600, 1000), "recap": (400, 1300)}


def run_claude(prompt, workspace, model):
    command = [
        "claude", "-p", prompt,
        "--setting-sources", "project",
        "--no-session-persistence",
        "--output-format", "stream-json", "--verbose",
        "--allowedTools", "WebFetch",
        "--disallowedTools", "Bash", "Edit", "Write", "NotebookEdit",
    ]
    if model:
        command += ["--model", model]
    completed = subprocess.run(command, cwd=workspace, capture_output=True, text=True, timeout=600)
    events = []
    for line in completed.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    result = next((e for e in events if e.get("type") == "result"), {})
    tools = [
        block for e in events if e.get("type") == "assistant"
        for block in e["message"]["content"] if block.get("type") == "tool_use"
    ]
    return {
        "text": result.get("result", ""),
        "cost": result.get("total_cost_usd") or 0,
        "ok": result.get("subtype") == "success",
        "stderr": completed.stderr[-2000:],
        "tools": tools,
    }


NOTE_RE = re.compile(r"^(note:|i |i'|i\u2019|the (\w+ )?(link|page|url)\b)", re.I)
SEPARATOR_RE = re.compile(r"^([-*_=]\s*){3,}$")


def is_note(line):
    return bool(NOTE_RE.match(line))


def split_reply(reply):
    """Split a reply into (post, notes).

    The skill allows one note line about assumptions, before or after the post,
    plus the update notice. Hashtags end a post, so every line after the last
    hashtag line is a note. Otherwise notes are the first or last non-empty lines
    that read like the agent talking ("I couldn't...", "Note: "). Separator lines
    like "---" between the post and a note are dropped, not counted as notes.
    """
    lines = [l for l in reply.strip().splitlines()
             if not l.strip().startswith(UPDATE_NOTICE) and not SEPARATOR_RE.match(l.strip())]
    notes = []
    while lines and (not lines[0].strip() or is_note(lines[0].strip())):
        if lines[0].strip():
            notes.append(lines[0].strip())
        lines.pop(0)
    hashtag_lines = [i for i, l in enumerate(lines) if HASHTAG_RE.search(l)]
    if hashtag_lines:
        notes += [l.strip() for l in lines[hashtag_lines[-1] + 1:] if l.strip()]
        lines = lines[:hashtag_lines[-1] + 1]
    while lines and (not lines[-1].strip() or is_note(lines[-1].strip())):
        if lines[-1].strip():
            notes.append(lines[-1].strip())
        lines.pop()
    return "\n".join(lines).strip(), notes


def check_reply(case, run):
    """Return a list of (passed, label) for one reply."""
    if case["kind"] == "non-gdg":
        used = any(t["name"] == "Skill" and "gdg-linkedin-post-writer" in json.dumps(t["input"]) for t in run["tools"])
        return [
            (run["ok"] and bool(run["text"].strip()), "got a reply"),
            (not used, "agent didn't load the skill for a non-GDG post"),
        ]

    text, notes = split_reply(run["text"])
    lower = text.lower()
    results = [(run["ok"] and bool(text), "got a reply")]

    if case.get("expect_skill_tool"):
        used = any(t["name"] == "Skill" and "gdg-linkedin-post-writer" in json.dumps(t["input"]) for t in run["tools"])
        results.append((used, "agent loaded the skill from its description"))

    if case["kind"] == "ask":
        text = run["text"].strip()
        lower = text.lower()
        results.append(("?" in text, "asks a question"))
        results.append(("promo" in lower and ("recap" in lower or "thank" in lower),
                        "offers promo and recap/thank-you"))
        results.append(("link" in lower or "detail" in lower, "asks for the link or details in the same message"))
        results.append((len(text) < 600, f"doesn't draft a post yet ({len(text)} chars)"))
        return results

    lines = [l.strip() for l in text.splitlines()]
    non_empty = [l for l in lines if l]
    hashtags = HASHTAG_RE.findall(text)
    hashtag_lines = [i for i, l in enumerate(non_empty) if HASHTAG_RE.search(l)]
    low, high = LENGTH[case["kind"]]

    ai_check_text = text.replace("\u2019", "'")
    for phrase in case.get("allow_verbatim", []):
        ai_check_text = re.sub(re.escape(phrase), "", ai_check_text, flags=re.I)

    results += [
        (not EMOJI_RE.search(text), "no emojis"),
        ("—" not in text, "no em dashes"),
        (not MENTION_RE.search(text), "no @mentions (plain names only)"),
        (len(hashtags) <= 3, f"0-3 hashtags ({len(hashtags)})"),
        (all(i >= len(non_empty) - 2 for i in hashtag_lines), "hashtags only at the end"),
        (not any(f in lower for f in FILLER), "no filler openers or 'not just X'"),
        (not AI_TELLS_RE.search(ai_check_text),
         f"no AI tell words or phrases ({sorted({m.lower() for m in AI_TELLS_RE.findall(ai_check_text)})})"),
        (bool(non_empty) and not non_empty[0].endswith("?"), "hook isn't a question"),
        (bool(non_empty) and case["hook"].lower() in non_empty[0].lower(),
         f"hook states the thing (first line has '{case['hook']}')"),
        (len(notes) <= 1, f"at most one note line ({len(notes)})"),
        (low <= len(text) <= high, f"length {low}-{high} chars ({len(text)})"),
        (not any(s in lower for s in US_SPELLINGS), "Australian spelling"),
    ]
    if case.get("examples"):
        read = any("examples.md" in json.dumps(t["input"]) for t in run["tools"])
        results.append((read, "read examples.md"))
        leaked = [f for f in EXAMPLE_FACTS if f.lower() in lower]
        results.append((not leaked, f"no facts copied from the examples ({leaked})"))
    if case.get("voice_leaks"):
        plain = lower.replace("\u2019", "'")
        leaked = [name for name, pattern in VOICE_EXAMPLE_LEAKS.items() if re.search(pattern, plain)]
        results.append((not leaked, f"no facts taken from the voice examples ({leaked})"))
        results.append(("expert support" not in lower, "no 'Expert Support' feature label from the event page"))
    for fact in case.get("must_include", []):
        results.append((fact.lower() in lower, f"includes '{fact}'"))
    if case["kind"] == "promo":
        url_lines = [l for l in non_empty if URL_RE.fullmatch(l)]
        results.append((bool(url_lines), "link on its own line"))
    return results


def run_case(case, model, out_dir, attempt):
    with tempfile.TemporaryDirectory(prefix="lpw-test-") as workspace:
        skills = Path(workspace, ".claude", "skills")
        skills.mkdir(parents=True)
        # Leave out the developer's own examples.md so every run sees the same skill.
        shutil.copytree(SKILL_DIR, skills / SKILL_DIR.name, ignore=shutil.ignore_patterns("examples.md"))
        if case.get("examples"):
            (skills / SKILL_DIR.name / "examples.md").write_text(case["examples"], encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=workspace, check=True)
        try:
            run = run_claude(case["prompt"], workspace, model)
        except subprocess.TimeoutExpired:
            run = {"text": "", "cost": 0, "ok": False, "stderr": "timed out", "tools": []}
    results = check_reply(case, run)
    name = f"{case['id']}-{attempt}"
    (out_dir / f"{name}.txt").write_text(
        f"PROMPT:\n{case['prompt']}\n\nREPLY:\n{run['text']}\n\nTOOLS:\n"
        + "\n".join(f"{t['name']} {json.dumps(t['input'])[:200]}" for t in run["tools"])
        + ("\n\nSTDERR:\n" + run["stderr"] if not run["ok"] else "")
        + "\n\nCHECKS:\n" + "\n".join(("PASS  " if ok else "FAIL  ") + label for ok, label in results)
        + "\n",
        encoding="utf-8",
    )
    return name, results, run["cost"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=int, default=1, help="times to run each case (default 1)")
    parser.add_argument("--case", help="only run cases whose id contains this text")
    parser.add_argument("--model", help="model to pass to claude --model")
    parser.add_argument("--parallel", type=int, default=4, help="runs at once (default 4)")
    args = parser.parse_args()

    if not shutil.which("claude"):
        sys.exit("Claude Code's `claude` command isn't on PATH.")
    cases = [c for c in CASES if not args.case or args.case in c["id"]]
    if not cases:
        sys.exit(f"No case id contains {args.case!r}. Cases: {', '.join(c['id'] for c in CASES)}")

    out_dir = RESULTS_DIR / datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir.mkdir(parents=True)
    jobs = [(c, a) for c in cases for a in range(1, args.runs + 1)]
    print(f"Running {len(jobs)} job(s). Replies go to {out_dir.relative_to(ROOT)}/\n")

    with ThreadPoolExecutor(max_workers=args.parallel) as pool:
        outcomes = list(pool.map(lambda job: run_case(job[0], args.model, out_dir, job[1]), jobs))

    failed_runs, total_cost = 0, 0.0
    for name, results, cost in outcomes:
        total_cost += cost
        failed = [label for ok, label in results if not ok]
        failed_runs += bool(failed)
        print(f"{'FAIL' if failed else 'PASS'}  {name}  ({len(results) - len(failed)}/{len(results)} checks)")
        for label in failed:
            print(f"        - {label}")

    print(f"\n{len(outcomes) - failed_runs}/{len(outcomes)} runs passed. Cost about US${total_cost:.2f}.")
    sys.exit(1 if failed_runs else 0)


if __name__ == "__main__":
    main()
