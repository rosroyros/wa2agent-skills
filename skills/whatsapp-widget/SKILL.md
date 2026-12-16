---
name: whatsapp-widget
description: "Builds an iPhone or iPad Home Screen or Lock Screen widget from the person's WhatsApp chats (wa2agent connector): what needs them (questions, changed plans, deadlines, to-dos, replies waiting) and chat summaries. Use it whenever someone asks for any widget about WhatsApp on an iPhone, iPad or iOS, even a vague one (\"make me a WhatsApp widget\", \"my WhatsApp on my home screen\"). Load it together with iphone-widget-builder: that skill owns the build steps, this one adds the WhatsApp data logic and look. Not for Android, web pages or mockups."
---

# WhatsApp widget for the iPhone Home Screen

Build two Home Screen widgets that look native to iOS and WhatsApp:

- **WhatsApp Needs You:** only what needs you from your recent chats. Questions people asked you (blue question mark), plans that changed (amber arrows) and deadlines (coral calendar), at most 6 items of 40 characters each. Each item shows its chat. Tick it when done, hide it with ×. The count sits on a green badge.

WhatsApp, minus the noise: never miss the question buried in a 200-message group.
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
4. Start from [reference/needs-you](reference/needs-you/) and [reference/summary](reference/summary/). In Needs You, set `OWNER` to the person's name as it shows in their chats, so Claude knows which questions are for them. Both passed the builder's checker in every size (small, medium, large, extra large, iPad, Lock Screen). Adapt words and language to the person; keep the data logic and the look below.
5. If the real `get_messages` result has few or no items (a new vault), keep the real result and add invented items in the same shape, as the builder allows. [reference/sample-replies.json](reference/sample-replies.json) has such invented items. Never put real message text into widget.js, widget.json or a published file.

## The data logic (keep it)

- **Recent chats.** `list_chats` pages hold every permitted chat with its `lastMessageTs`, even when the vault has no message text yet. Read up to 3 pages (600 chats), newest first. Archived chats can be left out in the vault (Skip archived chats).
- **Messages.** `get_messages {chat_id, limit: 15}` for the 5 newest chats, only when a chat's `lastMessageTs` changed. Keep them in `storage`, so a load makes few calls (the limit is 8).
- **Claude's part.** One `claude.ask` with the builder's privacy `system` text turns those messages into JSON: items of kind `q`, `change` or `due`, each with a chat number and an optional due date (Needs You), or one summary of at most 36 characters per chat (Summary). Cache the answer by the newest message ids. At most 23 asks a day and 1 an hour; a refresh tap may ask after 1 minute.
- **Refresh** about every 15 minutes for the chat list, plus a refresh button.
- **Ticks, × and refresh** change only the widget. Nothing goes back to WhatsApp.
- **Links.** Tapping an item from a direct chat opens it with a `wa.me` link. WhatsApp has no link to a group, so group items do not open.

## The look (keep it)

- Ground: the iPhone's own widget colors, white `#FFFFFF` in light mode and `#1C1C1E` in dark mode.
- Ink `#111B21` / `#E9EDEF`, second text `#54656F` / `#AEBAC1`, faint text `#667781` / `#8696A0`.
- Needs You kinds: question blue `#0A6FB0` / `#64D2FF`, changed amber `#B26B00` / `#FFD60A`, deadline coral `#C2410C` / `#FF9F7A`.
- WhatsApp green for the badge, ticks and icons: `#008069` in light mode (white text on it), `#25D366` in dark mode (dark text on it).
- Chat initials on soft pastel circles. A small "powered by wa2agent.link" line at the bottom.

## Day one: a new vault

wa2agent collects messages from pairing on, so a new vault can have chats but almost no messages. The widgets still show real data: the Summary lists the newest chats by name and time, and its count of chats active today is right. Summaries and Needs You items fill in as new messages arrive. Say so in your reply.

## Sizes

- **Small:** the count and the first item with its chat.
- **Medium:** the count and the newest items.
- **Large and extra large:** the badge and title, then the list with chat names, times and ticks.
- **Lock Screen (Needs You):** the count and the first item.
- **Empty states:** "Nothing yet" (no messages), "All clear" with the time it checked, "All done" (all ticked), "No connection". All clear means all clear: it tells you when it checked.

## Answers to common questions

- **Can the widget reply on WhatsApp?** No. wa2agent is read-only. The widget only shows what needs you.
- **How fresh is it?** The chat list about every 15 minutes, Claude's items and summaries at most hourly, and at once when you tap refresh. iOS decides the exact moment.
- **Does it see all my chats?** Only the chats you chose in your wa2agent vault, and only messages that arrived after you linked it, for 30 days.
- **Is it private?** Your chats stay encrypted. Your agent reads them, wa2agent can't. Messages go only to Claude in your own account.
- **What if it says it couldn't update?** The connector did not answer. It shows the last good list and tries again at the next refresh.
- **Does it work on Android?** Not this skill. Claude's Android widgets use a different builder.

Related: [WhatsApp brief](../whatsapp-brief/SKILL.md) for a full daily brief in chat, [group summary](../whatsapp-group-summary/SKILL.md) for one chat.
