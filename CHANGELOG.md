# Changelog

Versions of the `gdg-linkedin-post-writer` skill. The version lives in `metadata.version` in `gdg-linkedin-post-writer/SKILL.md`.

- **Major:** changes that alter posts people already rely on, like a new length limit, a different structure or a removed rule.
- **Minor:** new post types, rules or options that leave existing output alone.
- **Patch:** wording fixes and clarifications that don't change output.

## 2.4.0 - 2026-12-22

- Dropped the 600-character floor on promos: promos are now up to ~1,000 characters, and shorter is fine for a simple event instead of padding to hit a length.
- Narrowed the skill description so it triggers only for GDG Sydney (Google Developer Group Sydney) LinkedIn posts and not personal or other organisations' posts.
- Write people's and organisations' names as plain text instead of `@mentions`, so drafts paste cleanly into LinkedIn's composer.
- Keep verbatim event names, talk titles and quotes as given even when they contain a word from the banned list.

## 2.3.1 - 2026-12-21

- The voice examples no longer show facts being added. Each Before line now holds every fact its After line uses, and a note says so, so the examples don't teach drafts to add details the event page doesn't give.
- The hook template no longer starts "We're starting [year] with", which could lead drafts to call an event the year's first without being told.
- The first voice example's After line is shorter.

## 2.3.0 - 2026-12-21

- Drafts sound more like an organiser talking at the event and less like event-page copy. Event pages are used for facts only, labelled feature lists become plain sentences, and logistics go in short sentences without a lead-in line.
- The hook can be a "we" sentence as well as a name-date-venue line. Promos say what people will do on the night before the rules.
- New rules on contractions and varied sentence length, before/after voice examples, and a read-aloud check on the first paragraph.

## 2.2.0 - 2026-12-21

- Keep your own example posts in `gdg-linkedin-post-writer/examples.md` and the skill matches their voice. The file isn't part of the skill, so updating the skill doesn't touch it. Examples set the style only: the skill never copies facts from them, and its rules win where an example breaks one.
- If you added examples to `SKILL.md` itself, move them into `examples.md` before you update, or the update will replace them.

## 2.1.0 - 2026-12-21

- New "Don't sound like AI" rules: words and stock phrases to avoid, no linking words between paragraphs, no summary endings, specific details instead of general praise, and lists that don't have to come in threes. The pre-send checklist covers them too.

## 2.0.1 - 2026-12-21

- The newer-version notice now links to the update instructions in the README, which include a prompt you can paste to have your agent update the skill.

## 2.0.0 - 2026-12-21

- Renamed from `linkedin-post-writer` to `gdg-linkedin-post-writer`, so it's clear the skill is for GDG. The folder and slash command change too: use `/gdg-linkedin-post-writer`.
- To upgrade, delete your old `linkedin-post-writer` folder from your skills directory and install the new one. If you keep both, both will try to handle LinkedIn requests.
- If you installed with git, pull, delete the old link in your skills directory and link `gdg-linkedin-post-writer` instead.

## 1.2.0 - 2026-12-21

- Checks for a newer release once per conversation, after the first draft, and mentions it in one line under the post. It reads only the latest release's version number and never updates itself. Agents that can't browse skip the check.

## 1.1.0 - 2026-12-21

- If the request doesn't say what kind of post it wants, for example a bare slash command, the skill asks: event promo, recap/thank-you or something else. It asks for the event link or details in the same message. Requests that already name the type go straight to drafting.

## 1.0.0 - 2026-12-21

First release.

- Event promo and recap/thank-you post types.
- Voice, format rules and pre-send checklist for GDG Sydney.
- Works in any tool that supports Agent Skills, or as pasted custom instructions.
- If the agent can't open an event link, it asks the organiser to paste the details.
