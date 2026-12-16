---
name: whatsapp-widget
description: Put your WhatsApp on your iPhone Home Screen. Build live Claude widgets with the to-dos and key points from your WhatsApp chats, and a one-line summary of each recent chat, from a read-only wa2agent connection.
---

# WhatsApp widget for the iPhone Home Screen

Build two Home Screen widgets that look native to iOS and WhatsApp:

- **WhatsApp To-dos:** the things to do from your recent chats, each with a tick, plus key points to know. The count sits on a green badge.
- **WhatsApp Summary:** one line on what each recent chat is about, newest first, with a colored initial for each chat and how many chats were active today. Tapping a direct chat opens it in WhatsApp.

The widget reads WhatsApp live through the wa2agent MCP connector. It never sends a message. Message text stays on the person's iPhone and in their Claude account; nothing is written into the widget's code.

## What you need

- The Claude app on iPhone or iPad, iOS 26.4 or later, with Claude's Home Screen widgets. Claude builds the widget with its built-in **iphone-widget-builder** skill. This skill tells it what to build.
- A wa2agent vault connected to Claude as a connector, with tools `list_chats` and `get_messages`. Setup: the [wa2agent-whatsapp skill](../wa2agent-whatsapp/SKILL.md) or https://wa2agent.link/connect/claude.md.

If the chat has no wa2agent tools, say so in one line, link the setup above, and stop.

## How to build it

1. Load **iphone-widget-builder** and follow it exactly. It owns every step: the one question about reading the connector, `look.json`, `check.mjs`, the review and the publish. Where this skill and that one differ, that one wins.
2. Connector: name `Wa2agent MCP` (the name in Claude's settings), tools `list_chats` and `get_messages`. Both tools carry `readOnlyHint`, so the widget loads by itself. Keep the builder's load-by-tap code anyway: it costs nothing and protects older vaults.
3. Learn the real shape with 1 call of each tool, as the builder says: `list_chats {"limit": 200}`, then `get_messages {"chat_id": <a busy chat>, "after": <now minus 24 h, Unix seconds>, "limit": 40}`.
4. Start from [reference/todos](reference/todos/) and [reference/summary](reference/summary/). Both passed the builder's checker in every size (small, medium, large, extra large, iPad, Lock Screen). Adapt words and language to the person; keep the data logic and the look below.
5. If the real `get_messages` result has few or no items (a new vault), keep the real result and add invented items in the same shape, as the builder allows. [reference/sample-replies.json](reference/sample-replies.json) has such invented items. Never put real message text into widget.js, widget.json or a published file.

## The data logic (keep it)

- **Recent chats.** `list_chats` pages hold every permitted chat with its `lastMessageTs`, even when the vault has no message text yet. Read up to 3 pages (600 chats), newest first.
- **Messages.** `get_messages {chat_id, limit: 15}` for the 5 newest chats, only when a chat's `lastMessageTs` changed. Keep them in `storage`, so a load makes few calls (the limit is 8).
- **Claude's part.** One `claude.ask` with the builder's privacy `system` text turns those messages into JSON: to-dos and key points (To-dos widget), or one summary per chat (Summary widget). Cache the answer by the newest message ids. At most 23 asks a day and 1 an hour; a refresh tap may ask after 1 minute.
- **Refresh** about every 15 minutes for the chat list, plus a refresh button.
- **Ticks** and Done change only the widget. Nothing goes back to WhatsApp.

## The look (keep it)

- Ground: the iPhone's own widget colors, white `#FFFFFF` in light mode and `#1C1C1E` in dark mode.
- Ink `#111B21` / `#E9EDEF`, second text `#54656F` / `#AEBAC1`, faint text `#667781` / `#8696A0`.
- WhatsApp green for the badge, ticks and icons: `#008069` in light mode (white text on it), `#25D366` in dark mode (dark text on it).
- Chat initials on soft pastel circles. A small "powered by wa2agent.link" line at the bottom.

## Day one: a new vault

wa2agent collects messages from pairing on, so a new vault can have chats but almost no messages. The widgets still show real data: the Summary lists the newest chats by name and time, and its count of chats active today is right. Summaries and to-dos fill in as new messages arrive. Say so in your reply.

## Sizes

- **Small:** the count and the first item with its chat.
- **Medium:** the count and the newest items.
- **Large and extra large:** the badge and title, then the list with chat names, times and ticks.
- **Lock Screen (To-dos):** "WhatsApp: 4 to do" and the first to-do.

## Answers to common questions

- **Can the widget reply on WhatsApp?** No. wa2agent is read-only. The widget only shows what needs you.
- **How fresh is it?** The chat list about every 15 minutes, Claude's to-dos and summaries at most hourly, and at once when you tap refresh. iOS decides the exact moment.
- **Does it see all my chats?** Only the chats you chose in your wa2agent vault, and only messages that arrived after you linked it, for 30 days.
- **Does it work on Android?** Not this skill. Claude's Android widgets use a different builder.

Related: [WhatsApp brief](../whatsapp-brief/SKILL.md) for a full daily brief in chat, [group summary](../whatsapp-group-summary/SKILL.md) for one chat.
