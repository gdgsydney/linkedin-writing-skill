# AGENTS.md

Guidance for coding agents working in this repository.

## What this repo is

A single agent skill, `gdg-linkedin-post-writer`, that drafts LinkedIn posts (event promos, recaps, thank-yous) for GDG Sydney. There is no code or build step: the product is the markdown in `gdg-linkedin-post-writer/SKILL.md`.

The skill must stay portable across agents, not just Claude. It follows the open Agent Skills format (agentskills.io): `name` and `description` frontmatter, with `name` matching the folder. Keep the body free of Claude-specific tools or wording, and don't assume the agent can browse. The README also tells people with no skills support to paste the body in as custom instructions, so it has to read well on its own.

## Structure

- `gdg-linkedin-post-writer/SKILL.md` is the whole skill. Its YAML frontmatter (`name`, `description`) is what agents use to decide when to trigger the skill, so changes to `description` change when it fires. Keep `description` quoted: it contains a colon, and strict YAML parsers reject that unquoted. The body holds voice, format rules, post-type structures, process and a pre-send checklist.
- `README.md` documents install and customisation for end users. Keep it in step if install steps or the skill's scope change.

## Packaging

Only claude.ai needs a build step. Other tools take the folder as is.

```bash
# claude.ai / desktop: upload the resulting file under Settings > Capabilities > Skills
zip -r gdg-linkedin-post-writer.skill gdg-linkedin-post-writer

# Claude Code (or any tool's skills directory): install locally to try changes
cp -r gdg-linkedin-post-writer ~/.claude/skills/
```

`*.skill` build outputs are gitignored; don't commit them.

## Editing the skill

- The rules in `SKILL.md` apply to the skill's own prose too: Australian spelling, plain words, no em dashes, no emojis.
- Keep rules consistent across sections. The format rules, post-type structures and the closing checklist overlap on purpose (e.g. hashtag limit, link on its own line); a change to one usually needs the others updated.
- Users keep their own example posts in `gdg-linkedin-post-writer/examples.md`, which the skill reads if it exists. That file belongs to the user, so it's gitignored and must never be committed or shipped: a release that included one would overwrite theirs on update. Don't put examples in `SKILL.md` either. Never invent examples presented as real.

## Testing

One-time setup: `python3 -m venv .venv && .venv/bin/pip install -r tests/requirements.txt`

- **Structure checks:** `.venv/bin/python tests/check_structure.py`. These are free and take seconds. They strictly parse the frontmatter and check it against the Agent Skills spec. They also check that `metadata.version` matches the top `CHANGELOG.md` entry, that the skill body has no Claude-specific wording or em dashes, that the repo URLs are right, and that no `examples.md` is tracked. Run them after every change to `SKILL.md`.
- **Behaviour tests:** `.venv/bin/python tests/run_behaviour.py`. These run the skill headless through `claude -p` on sample requests and check each reply against the skill's rules. They cover asking for the post type, emojis, `@mentions`, hashtags, length, the hook, AI-sounding words and phrases (while keeping verbatim talk titles), note lines, the link on its own line, required facts, loading from the description alone (and staying unloaded for non-GDG LinkedIn posts), reading an `examples.md` without copying its facts, and not taking facts from the voice examples in `SKILL.md` into a post about a different event. The runner leaves out any `examples.md` of your own, so results don't depend on it. Each run costs model usage (about US$0.15 per case) and replies vary, so use `--runs 3` before trusting a result. Use `--case <text>` to run one case. Replies are saved in `tests/results/` (gitignored), so read them as well as the pass/fail. These test Claude only.
- To test a new rule in `SKILL.md`, add a case or a check to `CASES` / `check_reply` in `tests/run_behaviour.py`.

## Versioning

Any change to `SKILL.md` gets a version bump in `metadata.version` and a matching entry at the top of `CHANGELOG.md`, in the same commit. The CHANGELOG header explains which changes count as major, minor or patch. Installed copies are snapshots that don't update themselves, so the version number is how people tell whether theirs is out of date.

## Releasing

The skill's update check (Process step 6 in `SKILL.md`) reads the latest GitHub Release from `https://api.github.com/repos/gdgsydney/linkedin-writing-skill/releases/latest`. A tag or a push to `main` alone doesn't notify anyone. A version is released only when its GitHub Release exists. Pushing and releasing are outward-facing, so ask before doing them.

1. Commit the change with its `metadata.version` bump and `CHANGELOG.md` entry. The structure checks must pass. Run the behaviour tests too if the skill's instructions changed.
2. Tag it: `git tag -a vX.Y.Z -m "gdg-linkedin-post-writer X.Y.Z"`. The tag must match `metadata.version`.
3. Push the commit and tag: `git push --follow-tags origin main`.
4. Create the Release from the changelog entry: `gh release create vX.Y.Z --verify-tag --title "gdg-linkedin-post-writer X.Y.Z" --notes-file <file with that entry's bullets> --latest`.
5. Confirm the API URL above returns the new `tag_name`.

If the repo is renamed or moved, update the URLs in `SKILL.md` step 6 and in the README in the same release.
