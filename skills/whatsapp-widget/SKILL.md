---
name: whatsapp-widget
description: Put your WhatsApp on your iPhone Home Screen. Build a live Claude widget that shows what in your WhatsApp needs you now (replies you owe, to-dos, dates) and which chats were busy today, from a read-only wa2agent connection.
---

# WhatsApp widget for the iPhone Home Screen

Build a Home Screen and Lock Screen widget that answers one question at a glance: **what in my WhatsApp needs me now?** It shows the count inside a speech bubble, the asks themselves (replies owed, to-dos, dates) with a Done button, and the chats that were busy today.

The widget reads WhatsApp live through the wa2agent MCP connector. It never sends a message. Message text stays on the person's iPhone and in their Claude account; nothing is written into the widget's code.

## What you need

- The Claude app on iPhone or iPad, iOS 26.4 or later, with Claude's Home Screen widgets. Claude builds the widget with its built-in **iphone-widget-builder** skill. This skill tells it what to build.
- A wa2agent vault connected to Claude as a connector, with tools `list_chats` and `get_messages`. Setup: the [wa2agent-whatsapp skill](../wa2agent-whatsapp/SKILL.md) or https://wa2agent.link/connect/claude.md.

If the chat has no wa2agent tools, say so in one line, link the setup above, and stop.

## How to build it

1. Load **iphone-widget-builder** and follow it exactly. It owns every step: the one question about reading the connector, `look.json`, `check.mjs`, the review and the publish. Where this skill and that one differ, that one wins.
2. Connector: name `Wa2agent MCP` (the name in Claude's settings), tools `list_chats` and `get_messages`. Both tools carry `readOnlyHint`, so the widget loads by itself. Keep the builder's load-by-tap code anyway: it costs nothing and protects older vaults.
3. Learn the real shape with 1 call of each tool, as the builder says: `list_chats {"limit": 200}`, then `get_messages {"chat_id": <a busy chat>, "after": <now minus 24 h, Unix seconds>, "limit": 40}`.
4. Start from [reference/widget.js](reference/widget.js) and [reference/widget.json](reference/widget.json). They passed the builder's checker in every size (small, medium, large, extra large, iPad, Lock Screen). Adapt words and language to the person; keep the data logic below.
5. If the real `get_messages` result has few or no items (a new vault), keep the real result and add invented items in the same shape, as the builder allows. [reference/sample-replies.json](reference/sample-replies.json) has such invented items. Never put real message text into widget.js, widget.json or a published file.

## The data logic (keep it)

- **Busy chats.** `list_chats` pages hold every permitted chat with its `lastMessageTs`, even when the vault has no message bodies yet. Read up to 3 pages (600 chats). A chat is busy when `lastMessageTs` is in the last 24 hours. Sort newest first.
- **Messages.** `get_messages` for the 4 busiest chats, `after` = now minus 24 hours, in parallel. That is at most 7 connector calls a load, under the limit of 8.
- **What needs you.** Send at most 80 messages to `claude.ask` with the builder's privacy `system` text, and ask for a JSON array of up to 8 items: `{n, kind: "reply" | "todo" | "date", text}`. Use the brief's rules: a question to the owner with no later answer from "You" is a reply; a task is a to-do; a dated event or deadline is a date; skip what a later message settled. Cache the answer in `storage` by the message ids, so the same messages cost one ask.
- **Without an answer** (quota, error, slow load): fall back to the last message of each chat that is not from the owner and is a question or a direct message.
- **Refresh** every 60 minutes (`claude.ask` allows 30 calls a day), plus a refresh button.
- **Done** hides a row on the widget only. It changes nothing in WhatsApp.

## Day one: a new vault

wa2agent collects messages from pairing on, so a new vault can have chats but almost no messages. Don't let the widget look broken:

- With messages but nothing to do: the bubble says **All clear**.
- With no messages yet: the bubble says **Listening**, and the list shows today's busy chats from `lastMessageTs`, with their last message time. This is real data from the first minute.
- Tell the person in your reply that the asks fill in as new messages arrive.

## Sizes

- **Small:** the count and the first ask, with its chat.
- **Medium:** the count and 1 or 2 asks with Done.
- **Large:** the speech bubble with the count, then the asks with chat, time and Done.
- **Extra large and iPad:** the same, plus a block with the asks by kind (replies, to-dos, dates).
- **Lock Screen:** "3 things need you", the first ask, its chat.

## Answers to common questions

- **Can the widget reply on WhatsApp?** No. wa2agent is read-only. The widget only shows what needs you.
- **How fresh is it?** About every hour, and at once when you tap refresh. iOS decides the exact moment.
- **Does it see all my chats?** Only the chats you chose in your wa2agent vault, and only messages that arrived after you linked it, for 30 days.
- **Does it work on Android?** Not this skill. Claude's Android widgets use a different builder.

Related: [WhatsApp brief](../whatsapp-brief/SKILL.md) for a full daily brief in chat, [group summary](../whatsapp-group-summary/SKILL.md) for one chat.
