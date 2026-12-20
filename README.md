# linkedin-post-writer

A Claude skill for writing LinkedIn posts for GDG Sydney: event promos, recaps and thank-yous. Warm, short, no emojis, minimal hashtags.

## Install

**Claude (claude.ai / desktop):** zip the skill folder and upload it under Settings > Capabilities > Skills.

```bash
zip -r linkedin-post-writer.skill linkedin-post-writer
```

**Claude Code:** copy the folder into your skills directory.

```bash
cp -r linkedin-post-writer ~/.claude/skills/
```

## Use

Ask Claude to "write a LinkedIn post for [event]" and link the event page (Luma, Meetup, Bevy). The skill fetches the details and drafts a post.

## Customise

Edit `linkedin-post-writer/SKILL.md`. The voice, format rules and post structures are plain markdown. Add one or two real posts you like under a "Examples" heading to sharpen the voice.
