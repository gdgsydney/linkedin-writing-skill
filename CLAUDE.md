# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A single Claude skill, `linkedin-post-writer`, that drafts LinkedIn posts (event promos, recaps, thank-yous) for GDG Sydney. There is no code, build, lint or test step: the product is the markdown in `linkedin-post-writer/SKILL.md`.

## Structure

- `linkedin-post-writer/SKILL.md` is the whole skill. Its YAML frontmatter (`name`, `description`) is what Claude uses to decide when to trigger the skill, so changes to `description` change when it fires. The body holds voice, format rules, post-type structures, process and a pre-send checklist.
- `README.md` documents install and customisation for end users. Keep it in step if install steps or the skill's scope change.

## Packaging

```bash
# claude.ai / desktop: upload the resulting file under Settings > Capabilities > Skills
zip -r linkedin-post-writer.skill linkedin-post-writer

# Claude Code: install locally to try changes
cp -r linkedin-post-writer ~/.claude/skills/
```

`*.skill` build outputs are gitignored; don't commit them.

## Editing the skill

- The rules in `SKILL.md` apply to the skill's own prose too: Australian spelling, plain words, no em dashes, no emojis.
- Keep rules consistent across sections. The format rules, post-type structures and the closing checklist overlap on purpose (e.g. hashtag limit, link on its own line); a change to one usually needs the others updated.
- The README suggests adding real example posts under an "Examples" heading in `SKILL.md` to sharpen the voice. Only use posts the user supplies; never invent examples presented as real.
