# linkedin-post-writer

An agent skill for writing LinkedIn posts for GDG Sydney: event promos, recaps and thank-yous. Warm, short, no emojis, minimal hashtags.

It uses the open [Agent Skills](https://agentskills.io) format (a folder with a `SKILL.md`), so it works in any tool that supports skills, and the instructions are plain markdown for tools that don't.

## Install

**Agents that can run commands** (Claude Code, Codex, Cursor's agent and similar): paste this prompt and the agent installs the skill in its own skills directory.

```text
Install the agent skill from https://github.com/gdgsydney/linkedin-writing-skill: copy the linkedin-post-writer folder (not the whole repo) into your skills directory for all my projects, then tell me the path you installed it to.
```

**Tools with skills support (manual install):** copy the `linkedin-post-writer` folder into the tool's skills directory. Check your tool's docs for the path. For example, Claude Code:

```bash
cp -r linkedin-post-writer ~/.claude/skills/
```

**Claude (claude.ai / desktop):** zip the skill folder and upload it under Settings > Capabilities > Skills.

```bash
zip -r linkedin-post-writer.skill linkedin-post-writer
```

**Tools without skills support** (custom GPTs, Gemini Gems, project instructions, a system prompt): paste the body of `SKILL.md` (everything below the `---` frontmatter) into the custom instructions.

## Use

Ask your assistant to "write a LinkedIn post for [event]" and link the event page (Luma, Meetup, Bevy). If the assistant can browse, it fetches the details and drafts a post. If it can't, paste the event details in.

## Update

Installed copies don't update themselves. Compare `metadata.version` at the top of your installed `SKILL.md` with the latest in [CHANGELOG.md](CHANGELOG.md), and reinstall if yours is older.

## Customise

Edit `linkedin-post-writer/SKILL.md`. The voice, format rules and post structures are plain markdown. Add one or two real posts you like under an "Examples" heading to sharpen the voice.
