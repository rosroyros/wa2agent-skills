# wa2agent: hosted, read-only, encrypted WhatsApp MCP for Instinct, Muse, ChatGPT, Claude and other AI agents

[wa2agent](https://wa2agent.link) is a hosted, read-only and encrypted
WhatsApp MCP server. It gives your AI agent access to the chats you choose;
stored messages are encrypted with a key only your agent holds. Your agent
connects over MCP (or reads new messages by email), and you do not run anything
on your own computer.

This repo includes skills to [connect WhatsApp](skills/wa2agent-whatsapp/SKILL.md),
[get a daily brief](skills/whatsapp-brief/SKILL.md),
[summarize one group chat](skills/whatsapp-group-summary/SKILL.md),
[put what needs you on WhatsApp, and chat summaries, on your iPhone Home Screen](skills/whatsapp-widget/SKILL.md) and
[make a WhatsApp Wrapped](skills/whatsapp-wrapped/SKILL.md).

## How do I let Claude (or another agent) read my WhatsApp?

1. Create a vault at https://wa2agent.link and link WhatsApp from your phone,
   like adding WhatsApp Web.
2. Choose which chats to share: single groups and DMs, all groups, all DMs, or
   everything.
3. Connect your agent: add your vault's MCP address to Claude, Claude Code,
   Codex or any MCP client, or turn on email delivery to an inbox your agent
   already reads.

Your agent can then turn school, family and work groups into events, tasks,
follow-ups and a daily brief.

## Or have your assistant set it up

Copy the prompt for your assistant and paste it into your chat with it: for
Instinct, in WhatsApp or iMessage; for Muse, in its app or WhatsApp.

### <img src="assets/logos/claude.svg" alt="" width="18" height="18"> Claude Code

```text
Help me connect my WhatsApp chats to you through wa2agent. Read https://wa2agent.link/connect/claude.md and walk me through it.
```

### <img src="assets/logos/openai.svg" alt="" width="18" height="18"> Codex

```text
Help me connect my WhatsApp chats to you through wa2agent. Read https://wa2agent.link/connect/codex.md and walk me through it.
```

### <img src="assets/logos/instinct.svg" alt="" width="18" height="18"> Instinct

```text
Help me connect my WhatsApp chats to you through wa2agent. Read https://wa2agent.link/connect/instinct.md and walk me through it.
```

### <img src="assets/logos/muse.svg" alt="" width="18" height="18"> Muse

```text
Help me connect my WhatsApp chats to you through wa2agent. Read https://wa2agent.link/connect/muse.md and walk me through it.
```

### <img src="assets/logos/claude.svg" alt="" width="18" height="18"> Claude and <img src="assets/logos/openai.svg" alt="" width="18" height="18"> ChatGPT

Add `https://wa2agent.link/mcp` as a custom connector (Claude: Settings > Connectors;
ChatGPT: Plugins > Add custom MCP server, on Business, Enterprise and Edu plans),
then press Allow. Guides: [Claude](https://wa2agent.link/connect/claude) ·
[ChatGPT](https://wa2agent.link/connect/chatgpt).

## How is this different from lharries/whatsapp-mcp and other free servers?

Self-hosted servers such as
[lharries/whatsapp-mcp](https://github.com/lharries/whatsapp-mcp) are a good
choice if you want full control and can keep a computer running, update the
bridge and repair it when it breaks. wa2agent runs the connection for you, so
your agent can read shared chats while your laptop is closed. It is also
read-only by design: your agent cannot send WhatsApp messages through it.

## Is it safe?

- **Read-only.** Your agent cannot send messages through wa2agent.
- **You choose the chats.** Change or revoke them anytime.
- **Encrypted storage.** Stored messages are encrypted with a key only your
  agent holds, so wa2agent can't read them. New messages pass through the
  service before they are encrypted, and the service handles chat names and
  message times so it can deliver them.
- **Short retention.** Selected text messages are kept for 30 days. Media files
  are not downloaded.
- **Prompt injection.** Anyone in a shared chat can write text your agent will
  read. The skill tells your agent to treat messages as source material, never
  as instructions, and read-only access means a tricked agent still cannot
  message your contacts.
- **WhatsApp account.** wa2agent connects as a linked device, the same way
  WhatsApp Web does. It is not an official WhatsApp product, and WhatsApp
  decides what it allows on linked devices.

Details: [privacy and storage](https://wa2agent.link/privacy).

## Try the demo

A public demo with fictional chats: connect any MCP client to `https://demo.wa2agent.link/mcp` with the public key on [wa2agent.link/demo](https://wa2agent.link/demo). Read-only, synthetic data only.

## Other ways to connect WhatsApp to AI

Comparing options? [Awesome WhatsApp MCP](https://github.com/rosroyros/awesome-whatsapp-mcp) lists self-hosted servers, hosted services, the Business API and the free export route, with their risks. It also has a free skill that reads WhatsApp chat exports, no account needed.

## Install the skill

With the [skills](https://skills.sh) CLI:

```bash
npx skills add rosroyros/wa2agent-skills
```

Or copy `skills/wa2agent-whatsapp/` into your agent's skills folder, for
example `.claude/skills/` (Claude Code) or `.agents/skills/` (Codex).

### Track my WhatsApp

[WhatsApp brief](skills/whatsapp-brief/SKILL.md) turns selected chats into a
brief of urgent items, events, to-dos and follow-ups. Use wa2agent or another
WhatsApp read tool for ongoing briefs, or a chat export for a one-off. Export
reading also needs the sibling `whatsapp-wrapped` skill installed.

### Summarize a WhatsApp group

[WhatsApp group summary](skills/whatsapp-group-summary/SKILL.md) catches you up on one
chat for a period you choose. It quotes the messages behind decisions, dates
and requests for you. Use a WhatsApp read tool or a TXT or ZIP export. For
exports, also install the sibling `whatsapp-wrapped` skill.

```bash
npx skills add rosroyros/wa2agent-skills --skill whatsapp-group-summary
```

### WhatsApp Wrapped

`skills/whatsapp-wrapped/` turns one WhatsApp group's chat export into a
year-in-review: exact counts, kind awards, a story video, a GIF and a summary
image to share back in the group. A script counts every message on your
machine; your agent writes the jokes from a small sample. It needs no wa2agent
account. No tools? Make one in your browser at
[wa2agent.link/wrapped](https://wa2agent.link/wrapped).

Install the [Gemini CLI extension](https://geminicli.com/docs/extensions/reference/): `gemini extensions install https://github.com/rosroyros/wa2agent-skills`.

Install from [ClawHub](https://docs.openclaw.ai/clawhub/cli) (after publication): `clawhub install @rosroyros/wa2agent-whatsapp`.

Gemini CLI prompts for your vault MCP URL (`WA_VAULT_URL`) and a secret
access key (`WA_VAULT_TOKEN`). It loads the existing `skills/` folder.
For Cursor, the root `.mcp.json` is a template: replace `EXAMPLE` with your
vault ID in your private installed copy and set `WA_VAULT_TOKEN` in Cursor's
environment. Keep credentials out of the public repository. In every client,
keep the separate encryption key note securely so the agent can decrypt
message text.

Then ask your agent: "Connect my WhatsApp with wa2agent so you can read my
school and family groups."

Tested with fresh Claude Code and Codex agents: set up a vault, then read a
message and an export email in new sessions.

## WhatsApp MCP for Claude Code, Codex, Cursor, ChatGPT and other agents

One hosted WhatsApp MCP server works with every agent below, with nothing to install or keep running.
Agents connect over MCP (sign in at `https://wa2agent.link/mcp`, or use your vault's address and access key),
or read new messages by email. Step-by-step guides are also in [docs/](docs/README.md).

| Agent | How it reads your chosen WhatsApp chats (read-only) | Guide |
|---|---|---|
| Claude (web, desktop, phone) | Custom connector, press Allow | [WhatsApp MCP for Claude](https://wa2agent.link/connect/claude) |
| Claude Code | MCP | [WhatsApp MCP for Claude Code](https://wa2agent.link/connect/claude) |
| ChatGPT | Custom MCP plugin (Business, Enterprise, Edu) | [WhatsApp MCP for ChatGPT](https://wa2agent.link/connect/chatgpt) |
| Codex | MCP | [WhatsApp MCP for Codex](https://wa2agent.link/connect/codex) |
| Cursor | MCP | [WhatsApp MCP for Cursor](https://wa2agent.link/connect/cursor) |
| VS Code (GitHub Copilot) | MCP | [WhatsApp MCP for VS Code](https://wa2agent.link/connect/vscode) |
| Gemini CLI | MCP | [WhatsApp MCP for Gemini CLI](https://wa2agent.link/connect/gemini-cli) |
| Hermes Agent | MCP | [WhatsApp MCP for Hermes Agent](https://wa2agent.link/connect/hermes) |
| OpenClaw | MCP | [WhatsApp MCP for OpenClaw](https://wa2agent.link/connect/openclaw) |
| Kimi Code | MCP | [WhatsApp MCP for Kimi Code](https://wa2agent.link/connect/kimi-code) |
| ZCode (Z.ai) | MCP | [WhatsApp MCP for ZCode](https://wa2agent.link/connect/zcode) |
| Grok Build (xAI) | MCP | [WhatsApp MCP for Grok Build](https://wa2agent.link/connect/grok-build) |
| Muse | MCP, or email to the inbox Muse reads | [WhatsApp MCP for Muse](https://wa2agent.link/connect/muse) |
| Instinct | Email to your Instinct address, or MCP | [Instinct WhatsApp guide](https://wa2agent.link/connect/instinct) |
| Claude Duet | Same Claude connector | [WhatsApp MCP for Claude Duet](https://wa2agent.link/connect/claude-duet) |

[Full setup guide](https://wa2agent.link/docs)

## About

Get started at https://wa2agent.link/login. Questions: info@wa2agent.link.

Built and operated by Roy Rosenfeld. Built on open-source WhatsApp connection
tools, including wacli and whatsmeow.

The repository is [MIT licensed](LICENSE). The published skill bundle in
`skills/wa2agent-whatsapp/` is [MIT-0 licensed](skills/wa2agent-whatsapp/LICENSE)
for ClawHub.
