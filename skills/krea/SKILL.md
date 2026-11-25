---
name: krea
description: "Start here for any Krea request in Hermes: generating, editing or enhancing images, video, 3D or audio, checking Krea credits, or when Krea tools are missing or sign-in has expired. Covers connecting the Krea MCP server, approvals, credits, and which Krea skill to load next."
license: MIT
---

# Krea in Hermes

Krea is a creative AI suite: image, video, 3D and audio generation, editing and enhancement across many models. This plugin connects Hermes to Krea's hosted MCP server, named `krea-ai`, and bundles Krea's workflow skills. Every tool call runs on the user's own Krea account.

Use the connected `krea-ai` MCP tools only. Read tool names and input fields from the schemas in the current session; the server's tool set changes over time, so never invent a tool or a field.

## If the Krea tools are missing

The server runs through a small local bridge (`mcp-remote`, started with `npx`), which opens a browser window for a one-time Krea sign-in the first time it connects. When no `krea-ai` tools are listed, or a call fails as unauthorized:

1. Check that Node.js 20.18.1 or newer and `npx` are installed on the machine running Hermes. Without them the server cannot start.
2. Ask the user to finish the Krea sign-in in the browser window that opened. If no window opened, have them run `/reload-mcp` or start a new session, which starts the bridge again.
3. If sign-in keeps failing, have them delete the saved sign-in under `~/.mcp-auth` and reconnect.

Do not ask for a Krea password or API key in chat, and do not fall back to another image or video tool while claiming the result came from Krea. The setup guide is at https://www.krea.ai/mcp.

## Approvals

This plugin marks the server untrusted, so Hermes asks the user before each Krea tool that is not read-only. Generations, uploads and file changes prompt; listing models, reading a schema, checking a job and checking the balance do not. Say what you are about to make before you call a tool that will prompt. In cron and other unattended runs those calls are refused: tell the user that, and that they can change the server's trust in their own `config.yaml` if they want unattended generation.

## Credits

Generations spend the user's Krea credits.

- Read a model's inputs from its schema before the first call to that model, and use the tool's preflight option, where the schema has one, to quote a cost without submitting. Quote first for video, batches, 4K output and training.
- When the user asks about their plan or remaining credits, use the balance tool.
- When a call fails for insufficient balance or a plan-gated model, relay the error as Krea returned it and point the user to https://www.krea.ai/pricing. Do not retry the same call.

## Jobs

Generation is asynchronous. A call returns a job, and the job tool reports progress and the result URLs. Poll at the interval the tool suggests, give the user a short progress line when a job runs longer than about 30 seconds, and return the result URL with one useful sentence. Do not print raw job ids or JSON.

## Inputs

Reference images, video and audio must be Krea-hosted before they are used in a generation. Upload local files and outside URLs through Krea's upload tool first; URLs Krea already returned can be passed as they are.

## Which skill next

- `krea-ai:krea-generate`: images, video, edits, enhancement, LoRA training and model choice. Load it before anything past the simplest one-shot request.
- `krea-ai:krea-marketing`: product photos, packaging, marketplace image sets, static and video ads, campaign key visuals.
- `krea-ai:krea-motion`: product and brand motion, reveal films, logo stings, loops.

Those skills were written for several agents. Where one mentions reconnecting through Cursor or Codex, use the Hermes steps above instead.

## Not Krea's job

For requests that are not about creating or editing media, do not call Krea.
