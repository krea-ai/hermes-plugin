# Krea for Hermes Agent

Generate, edit and enhance images, video, 3D and audio from [Hermes Agent](https://github.com/NousResearch/hermes-agent) with your [Krea](https://www.krea.ai) account.

This plugin connects Hermes to Krea's hosted MCP server and bundles Krea's own workflow skills, so the agent knows which model to pick, how to prompt it, and how to check the result before it hands it back.

## What you get

**The Krea MCP server** (`https://api.krea.ai/mcp`, Streamable HTTP, OAuth). Its tools cover:

- Image, video, 3D and audio generation across the models on your Krea plan
- Image editing, image and video enhancement, background removal
- Live model list, per-model schemas and prompting guides
- Styles, moodboards and trained LoRAs
- Files and uploads in your Krea workspace
- Job status, cancellation and your credit balance

The server decides which tools you see, based on your account and plan.

**Four skills**, loaded on demand:

| Skill | Use it for |
|---|---|
| `krea:krea` | Start here. Connecting and signing in, approvals, credits, and which skill to load next. |
| `krea:krea-generate` | Images, video, edits, enhancement, LoRA training and model choice. |
| `krea:krea-marketing` | Product photos, packaging, marketplace image sets, static and video ads, campaign key visuals. |
| `krea:krea-motion` | Product and brand motion: reveal films, logo stings, loops. |

## Install

```bash
hermes plugins install krea-ai/hermes-plugin
hermes plugins enable krea
hermes mcp login krea
```

`hermes mcp login krea` opens a browser window to sign in to Krea. In Hermes Desktop, install from **Capabilities → Plugins → Install from Git** and press **Authorize** on the Krea server.

Start a new session, or run `/reload-mcp`, and ask for something:

```text
Generate a cinematic golden-hour aerial shot of Venice.
Make a 5-second product teaser from this photo.
Upscale this image to 4K.
```

## Requirements

- A Krea account. Generations spend your Krea credits; see [pricing](https://www.krea.ai/pricing).
- Nothing to install locally for the connection: no Node.js, no API key, no local server.
- Some marketing and motion workflows assemble or inspect video with `ffmpeg` when it is on your `PATH`. They are optional.

## What to know before you enable it

- **Everything runs on Krea's servers, on your account.** Every tool call sends its arguments, including prompts and any files you upload, to `api.krea.ai`. See Krea's [privacy policy](https://www.krea.ai/privacy) and [terms](https://www.krea.ai/terms).
- **The tool set is served by Krea at runtime.** It can change without a new version of this plugin, and it is not covered by the commit this plugin is pinned to.
- **Hermes asks before every call that is not read-only.** The plugin marks the server `untrusted`, so generations, uploads and file changes need your approval (once, for the session, or always, per tool). Unattended runs such as cron refuse those calls. To allow them, add your own `mcp_servers.krea` entry with `trust: full` in `~/.hermes/config.yaml`.
- **Sign-in is OAuth in your browser.** No credentials are stored in this repository or in the plugin's files. Hermes keeps the token in its own MCP token store.
- **No self-updater.** The plugin updates only through `hermes plugins update krea`.

If you already added Krea by hand as an `mcp_servers` entry under another name, remove one of the two so the tools are not listed twice.

## Repository layout

```text
plugin.json        Agent Plugins v1 manifest
mcp.json           the Krea MCP server entry
skills/            krea (this repo) and three skills vendored from krea-ai/skills
SKILLS_SOURCE      the krea-ai/skills commit the vendored skills come from
scripts/           sync_skills.py and validate.py
catalog/krea.yaml  draft entry for the Hermes plugin catalog
```

The three workflow skills are maintained in [krea-ai/skills](https://github.com/krea-ai/skills). To move to a newer commit:

```bash
python3 scripts/sync_skills.py <full-commit-sha>
python3 scripts/validate.py
```

## Support

[Krea MCP setup guide](https://www.krea.ai/mcp) · [Discord](https://discord.com/invite/krea-1002244500581798028)

License: MIT.
