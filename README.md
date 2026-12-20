# gdg-linkedin-post-writer

An agent skill for writing LinkedIn posts for GDG Sydney: event promos, recaps and thank-yous. Warm, short, no emojis, minimal hashtags.

It uses the open [Agent Skills](https://agentskills.io) format (a folder with a `SKILL.md`), so it works in any tool that supports skills, and the instructions are plain markdown for tools that don't.

## Install

**Agents that can run commands** (Claude Code, Codex, Cursor's agent and similar): paste this prompt and the agent installs the skill in its own skills directory.

```text
Install the agent skill from https://github.com/gdgsydney/linkedin-writing-skill: copy the gdg-linkedin-post-writer folder (not the whole repo) into your skills directory for all my projects, then tell me the path you installed it to.
```

**Tools with skills support (manual install):** copy the `gdg-linkedin-post-writer` folder into the tool's skills directory. Check your tool's docs for the path. For example, Claude Code:

```bash
cp -r gdg-linkedin-post-writer ~/.claude/skills/
```

**Claude (claude.ai / desktop):** zip the skill folder and upload it under Settings > Capabilities > Skills. If you have an `examples.md` (see [Customise](#customise)), put it in the folder before you zip it.

```bash
zip -r gdg-linkedin-post-writer.skill gdg-linkedin-post-writer
```

**Tools without skills support** (custom GPTs, Gemini Gems, project instructions, a system prompt): paste the body of `SKILL.md` (everything below the `---` frontmatter) into the custom instructions. Paste any example posts of your own after it.

## Use

Ask your assistant to "write a LinkedIn post for [event]" and link the event page (Luma, Meetup, Bevy). If the assistant can browse, it fetches the details and drafts a post. If it can't, paste the event details in.

## Update

Installed copies don't update themselves. If your assistant can browse, the skill checks for a newer release once per conversation and adds a line under the post when there is one. It only reads the version number from GitHub and never changes your copy. You can also compare `metadata.version` at the top of your installed `SKILL.md` with [CHANGELOG.md](CHANGELOG.md).

**Upgrading from 1.x:** in 2.0.0 the skill was renamed from `linkedin-post-writer` to `gdg-linkedin-post-writer`. Delete the old `linkedin-post-writer` folder (or link) from your skills directory, then install the new one. If you keep both, both will try to handle LinkedIn requests.

**Agents that can run commands:** paste this prompt to update a copied or git install.

```text
Update the gdg-linkedin-post-writer agent skill from https://github.com/gdgsydney/linkedin-writing-skill. Find it in your skills directory. If it's a link into a git clone, run git pull in that clone. Otherwise replace the folder with the gdg-linkedin-post-writer folder from the latest release, but first compare my copy with the release tag matching its metadata.version. If I made edits, show them and ask before replacing. Keep my examples.md if there is one: it's mine and isn't part of the release. Also remove any old linkedin-post-writer folder or link. Then tell me the old and new version.
```

To update a copied install by hand, copy the new folder over the old one with the `cp -r` command above. Your `examples.md` stays, because the release doesn't include one. If you delete the folder before copying, save `examples.md` first. Any edits you made to `SKILL.md` itself are replaced, so redo them.

**Install with git for easier updates:** clone the repo once and link the skill folder into your skills directory. Updating is then one `git pull`. Example for Claude Code (use your tool's skills directory):

```bash
git clone https://github.com/gdgsydney/linkedin-writing-skill.git ~/linkedin-writing-skill
ln -s ~/linkedin-writing-skill/gdg-linkedin-post-writer ~/.claude/skills/gdg-linkedin-post-writer

# later, to update
git -C ~/linkedin-writing-skill pull
```

If you edit your copy, commit the edits in the clone so `git pull` can merge them. If your tool doesn't pick up linked folders, use the copy install instead.

## Customise

**Example posts:** create `gdg-linkedin-post-writer/examples.md` in your installed copy and paste in one or two real posts you like. The skill reads it before drafting and matches its voice. It uses the examples for style only, never their facts. The file is yours: releases never include it, so updating the skill leaves it alone (git installs ignore it too). Put each post under its own heading, for example:

```markdown
## Promo for our March meetup

(the post, exactly as it went out)
```

**Rules:** edit `gdg-linkedin-post-writer/SKILL.md`. The voice, format rules and post structures are plain markdown. Updates replace this file, so keep a note of your changes or use the git install and commit them.
