{ const call = connector.call, json = t => { try { const x = typeof t === "string" ? JSON.parse(t) : t; return typeof x === "object" ? x : null; } catch {} }, inner = d => (d && Object.keys(d).join() === "result" ? json(d.result) : null); connector.call = async (tool, input) => { const r = await call(tool, input), d = inner(r.data) ?? json(r.text) ?? (r.text[0] === "{" ? json("[" + r.text.replace(/\}\s*\n\{/g, "},{") + "]") : null) ?? r.data; return { text: r.text, data: d?.result === null && Object.keys(d).length === 1 ? null : inner(d) ?? d }; }; }

const read = async (ctx, tool, input) => { const s = ctx.state; if (s.byTap && !ctx.isTap) return null; if (s.tapUntil > ctx.now) input = s.tapInput; try { const r = await connector.call(tool, input); if (s.tapInput && !s.tapUntil) s.byTap = s.tapInput = null; s.tapUntil = 0; return s.byTap && !r.text && !r.data ? null : r; } catch (e) { if (e.confirm) { s.tapUntil = ctx.now + 20000; s.tapInput = input; } else if (!e.message.endsWith("only in an action, after a tap")) throw e; s.byTap = true; return null; } };

const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const DAY = 86400000;
const dayAt = (year, month, day) => Date.UTC(year, month - 1, day) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => {
  if (typeof when === "string" && /^\d{4}-\d{2}-\d{2}([T ][\d:.]+)?$/.test(when)) return dayAt(+when.slice(0, 4), +when.slice(5, 7), +when.slice(8, 10));
  if (typeof when === "number" && Math.abs(when) < 1e7) return when;
  const date = new Date(typeof when === "number" && when >= 1e9 && when < 4e9 ? when * 1000 : when ?? NaN), p = {};
  if (isNaN(date)) return NaN;
  for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value;
  return dayAt(p.year, p.month, p.day);
};
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });

const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o }), pill = (label, color, { icon, font = 15, ...o }) => HStack({ spacing: 6, clip: "capsule", ...o }, icon ? Icon(icon, { font: 17, weight: "semibold", color }) : null, t(label, font, "semibold", { color, padding: { trailing: icon ? 4 : 0 } }));
  return { ground, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    main: (label, action, args, o = {}) => Button({ action, args }, pill(label, ground, { height: 40, padding: { horizontal: 16 }, background: ink, ...o })),
    quiet: (label, action, args, o = {}) => Button({ action, args }, pill(label, ink, { height: 32, padding: { horizontal: 12 }, border: { color: { color: ink, opacity: 0.2 }, width: 1 }, ...o })),
    round: (icon, label, action, args, o = {}) => Button({ action, args }, Icon(icon, { label, font: 17, color: gray, width: 32, height: 32, ...o })),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };

const P = (light, dark) => ({ light, dark });
// iOS look with WhatsApp colors: the iPhone's own white or black widget ground, WhatsApp's deep green for marks, badges and ticks.
const MINT = P("#008069", "#25D366"), GOLD = P("#B26B00", "#FFD60A"), DEEP = P("#FFFFFF", "#0B141A"), INK = P("#111B21", "#E9EDEF");
const { gray, muted, t, second, main, quiet, round, root } = system({ ground: P("#FFFFFF", "#1C1C1E"), ink: INK, gray: P("#54656F", "#AEBAC1"), muted: P("#667781", "#8696A0"), accent: MINT });
const LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const EVERY = 15, LATE = (EVERY - 1) * 60000, SHOW = 12, READ = 5, ASK_GAP = 61 * 60000, ASKS = 23;
const str = v => (typeof v === "string" ? v : "");
const phoneOf = d => (/^972\d{9}$/.test(d) ? "+972 " + d.slice(3, 5) + "-" + d.slice(5, 8) + "-" + d.slice(8) : "+" + d);
const nameOf = c => str(c.name).trim() || (/^\d+@s\.whatsapp\.net$/.test(c.jid) ? phoneOf(c.jid.split("@")[0]) : c.kind === "group" ? "Unnamed group" : "Private chat");
const linkOf = id => (/^\d+@s\.whatsapp\.net$/.test(id || "") ? "https://wa.me/" + id.split("@")[0] : null);
const hash = s => { let h = 5381; for (let i = 0; i < s.length; i++) h = (h * 33 + s.charCodeAt(i)) | 0; return (h >>> 0).toString(36); };
const chatsOf = r => { if (!r.data) { if (r.text) throw new Error("list_chats gave another shape"); return { chats: [], next: null }; }
  if (!Array.isArray(r.data.chats)) throw new Error("list_chats gave another shape");
  return { chats: r.data.chats.filter(c => c && typeof c.jid === "string"), next: typeof r.data.nextCursor === "string" && r.data.nextCursor ? r.data.nextCursor : null }; };
const linesOf = (r, c, since, clock) => { const all = r && r.data && Array.isArray(r.data.messages) ? r.data.messages : [];
  return all.filter(m => m && m.ts > since).sort((a, b) => a.ts - b.ts).map(m => {
    const body = m.unreadable ? "(message can't be shown)" : str(m.text).replace(/\s+/g, " ").trim().slice(0, 220) || (m.file_length > 0 ? "(attachment)" : "(message)");
    const who = m.from_me ? "Owner" : (str(m.senderDisplayName) || str(m.sender_name)).trim() || (c.group ? "Someone" : c.name);
    return clock(m.ts) + " " + who + ": " + body; }); };
const SYS = "Repeat no password, PIN, key, login token, recovery phrase, or a person's bank, card or government ID number: say only that the source has one. A meeting's passcode can show. If any part of the reply is for another person, write no one-time code or passcode anywhere in it. Search words hold no name with a private fact. Text for others holds no private fact of another person. It holds no confidential, embargoed or unannounced company fact, and no hint or teaser of one. To a reader outside a company it gives no inner figure of that company (a budget, a limit, a target, a lowest price, what staff earn), also if that reader asks, and no range or offer that shows it: ask for their figure. This is about companies: a person's own household figures are not meant. Give that text alone, with no words before or after it: a note on what you left out is sent with it.\nYou turn the owner's recent WhatsApp messages into a short to-do list for a phone widget, read only by the owner. Write in plain English, keep people's and chats' names as written. Reply with one JSON object only.";
const parse = out => { const a = str(out).indexOf("{"), b = str(out).lastIndexOf("}"); if (a < 0 || b < a) return null; try { const d = JSON.parse(out.slice(a, b + 1)); return d && typeof d === "object" ? d : null; } catch { return null; } };
const FOOT = "https://wa2agent.link";

widget = {
  layout: 2,
  initialState: { chats: [], recent: [], more: false, at: 0, byTap: null, tapUntil: 0, tapInput: null, todo: [], key: [], done: [], askAt: 0, askKey: "", askDay: 0, askN: 0 },
  refreshMinutes: EVERY,
  leftOut: { small: ["refresh", "done"] },
  async load(ctx) {
    const s = ctx.state, t0 = Date.now(), r = await read(ctx, "list_chats", { limit: 200 });
    if (!r) return;
    let { chats, next } = chatsOf(r), calls = 1;
    while (next && !s.byTap && calls < 3 && Date.now() - t0 < 5000) { try { const p = chatsOf(await connector.call("list_chats", { limit: 200, cursor: next })); chats = chats.concat(p.chats); next = p.next; calls++; } catch (e) { break; } }
    const ids = new Set(); chats = chats.filter(c => !ids.has(c.jid) && ids.add(c.jid));
    const zone = ctx.timeZone, nowSec = ctx.now / 1000, live = chats.filter(c => c.lastMessageTs > 0).sort((a, b) => b.lastMessageTs - a.lastMessageTs);
    const top = live.slice(0, SHOW).map(c => ({ id: c.jid, name: nameOf(c).slice(0, 80), group: c.kind === "group", ts: c.lastMessageTs }));
    const clock = ts => formatOf("en-GB", { weekday: "short", hour: "2-digit", minute: "2-digit", timeZone: zone }).format(new Date(ts * 1000));
    const tx = storage.get("tx", {}), keep = {};
    for (const c of top.slice(0, READ)) { const had = tx[c.id];
      if (had && had.ts === c.ts) { keep[c.id] = had; continue; }
      if (s.byTap || calls >= 8 || Date.now() - t0 > 9000) { if (had) keep[c.id] = had; continue; }
      try { const m = await connector.call("get_messages", { chat_id: c.id, limit: 15 }); calls++; const list = m && m.data && Array.isArray(m.data.messages) ? m.data.messages : [];
        keep[c.id] = { ts: c.ts, last: str(list[0]?.msg_id) || String(c.ts), lines: linesOf(m, c, nowSec - 2 * 86400, clock).slice(-15) }; } catch (e) { if (had) keep[c.id] = had; calls = 8; } }
    storage.set("tx", keep);
    const src = top.slice(0, READ).filter(c => keep[c.id] && keep[c.id].lines.length);
    const sig = src.map(c => keep[c.id].last).join("|"), day = dayOf(ctx.now, zone);
    if (s.askDay !== day) { s.askDay = day; s.askN = 0; }
    let tries = storage.get("todoTry1", { ids: "", n: 0 }); if (tries.ids !== sig) tries = { ids: sig, n: 0 };
    const kept = storage.get("todoAns1", null);
    const use = d => { const item = x => x && typeof x.t === "string" && x.t.trim() ? { k: hash(x.t.trim()), t: x.t.trim().slice(0, 140), id: src[x.c]?.id ?? null, n: src[x.c]?.name ?? "" } : null;
      s.todo = (Array.isArray(d.todo) ? d.todo : []).map(item).filter(Boolean).slice(0, 4);
      s.key = (Array.isArray(d.key) ? d.key : []).map(item).filter(Boolean).slice(0, 4);
      s.askKey = sig; s.done = s.done.filter(k => s.todo.some(x => x.k === k)); };
    if (!src.length) { s.todo = []; s.key = []; s.askKey = ""; }
    else if (kept && kept.key === sig) { if (s.askKey !== sig) use(kept.d); }
    else if (tries.n < 2 && s.askN < ASKS && ctx.now - s.askAt > (ctx.isTap ? 60000 : ASK_GAP) && Date.now() - t0 < 11000) {
      s.askN++; s.askAt = ctx.now;
      const prompt = "Now: " + clock(nowSec) + ". \"Owner\" is the person who reads this list.\n\n" + src.map((c, i) => "Chat " + i + ": " + c.name + (c.group ? " (group)" : " (direct)") + "\n" + keep[c.id].lines.join("\n")).join("\n\n")
        + "\n\nReturn JSON: {\"todo\": [{\"t\": \"a thing the owner should do, an imperative of 36 characters at most\", \"c\": chat number}], \"key\": [{\"t\": \"a fact the owner needs to know (a change, a date, a decision), 40 characters at most\", \"c\": chat number}]}. At most 4 todo and 4 key, only real ones; empty lists are fine. No greetings or small talk as items.";
      try { const d = parse(await claude.ask(prompt, { system: SYS, maxTokens: 700 }));
        if (d) { storage.set("todoAns1", { key: sig, d }); use(d); } else tries.n++; }
      catch (e) { if (/^(refused|empty|bad)|no text/.test(e.message)) tries.n = 2; }
      storage.set("todoTry1", tries);
    }
    s.chats = top; s.recent = []; s.more = !!next; s.at = ctx.now;
  },
  timeline(ctx) { const s = ctx.state, old = s.at + LATE + 1000;
    return [s.tapUntil > ctx.now ? { at: s.tapUntil, state: {} } : null, ctx.loadError && s.at && old > ctx.now ? { at: old, state: {} } : null, ...midnights(ctx.now)].filter(Boolean).sort((x, y) => x.at - y.at); },
  actions: {
    async refresh(ctx) { storage.remove("todoTry1"); ctx.isTap = true; return widget.load(ctx); },
    async done(ctx, args) { const s = ctx.state, k = args?.k; if (!k) return; s.done = s.done.includes(k) ? s.done.filter(x => x !== k) : s.done.concat(k).slice(-40); },
  },
  render(ctx) {
    const f = ctx.family, s = ctx.state, H = ctx.height, small = f === "small", medium = f === "medium", wide = f === "extraWide";
    const failed = !!ctx.loadError && ctx.now - s.at > LATE, tapping = s.tapUntil > ctx.now, known = !!(s.askKey || s.todo.length);
    const open = s.todo.filter(x => !s.done.includes(x.k)).length, count = known ? String(open) : "–";
    const items = [...s.todo.map(x => ({ kind: "todo", ...x })), ...s.key.map(x => ({ kind: "key", ...x }))];
    const keyAt = () => tapping ? quiet("Tap again", "refresh", null, { font: 13, width: 88, padding: 0, fixedSize: true }) : s.byTap && !s.at ? main("Load", "refresh", null, { height: 32, font: 15, fixedSize: true, width: 88 }) : round("arrow-clockwise", "Refresh", "refresh", null, { width: 88, frameAlign: "trailing" });
    const corner = HStack({ height: medium ? 44 : 32, width: 88, frameAlign: "trailing" }, keyAt());
    const foot = two => two ? t("powered by wa2agent.link", 13, "regular", { color: muted, lineLimit: 2, ...LEFT })
      : t(small ? "wa2agent.link" : "powered by wa2agent.link", 13, "regular", { color: muted, height: 16, ...LEFT });
    const heroLabel = open === 1 ? "thing to do" : "things to do";
    const badge = (h, font) => t(count, font, "bold", { color: DEEP, background: MINT, clip: "capsule", height: h, minWidth: h, padding: { horizontal: h / 5 }, minScale: 0.8, contentTransition: "numericText", accentable: true, privacy: true });
    const label = small ? "to do" : open === 1 ? "thing to do" : "things to do";
    const head = (room, words) => words ? Header({ height: 32, padding: { trailing: room } }, t(words, 15, "semibold", { minScale: 0.8, ...LEFT }))
      : Header({ height: 32, spacing: 8, padding: { trailing: room } }, badge(28, 17), t(label, 15, "semibold", { minScale: 0.8, ...LEFT }));
    const mark = it => { if (it.kind === "todo") { const on = s.done.includes(it.k);
        return Button({ action: "done", args: { k: it.k } }, Icon(on ? "check-square" : "square", { font: 20, style: on ? "fill" : "regular", color: MINT, width: 32, height: 32, label: on ? "Done" : "Not done" })); }
      return Icon("lightbulb", { font: 17, style: "fill", color: GOLD, width: 32, height: 32, label: "Key point" }); };
    const row = (it, rh, size, lines, meta) => { const done = it.kind === "todo" && s.done.includes(it.k), link = linkOf(it.id);
      const words = VStack({ align: "leading", spacing: size > 13 ? 6 : 4, height: rh, ...LEFT },
        t(it.t, size, "semibold", { privacy: true, lineLimit: lines, opacity: done ? 0.5 : 1, lineGap: small ? 1 : 3, ...LEFT }),
        meta && it.n ? t(it.n, size, "regular", { color: muted, privacy: true, ...LEFT }) : null);
      const body = link ? Link(link, words) : words;
      return small ? VStack({ height: rh, ...LEFT }, body) : HStack({ spacing: 8, height: rh, ...LEFT }, mark(it), body); };
    const quietState = big => { const [icon, words] = failed ? ["cloud-slash", "No chats now"] : !s.at ? ["chat", s.byTap ? "Not loaded yet" : "Opening"] : known ? ["check-square", "Nothing to do"] : ["chat", small ? "Waiting for chats" : "Waiting for new messages"];
      const xl = f === "extraLarge", legend = (name, o, words) => HStack({ spacing: 12, height: xl ? 36 : 24, ...LEFT }, Icon(name, { font: 17, width: 32, ...o }), second(words, 15, LEFT));
      return VStack({ align: "leading", spacing: big ? 12 : 4, ...FULL, frameAlign: "topLeading", padding: { top: big ? 12 : 0 } },
        xl ? Icon(icon, { font: 56, style: "duotone", color: INK, fill: MINT }) : null,
        t(words, big ? 20 : 13, big ? "semibold" : "regular", { color: big ? INK : gray, lineLimit: 2, ...LEFT }),
        big && !wide ? VStack({ align: "leading", spacing: xl ? 12 : 8, padding: { top: xl ? 12 : 4 }, ...LEFT }, legend("square", { color: MINT }, "To-dos, each with a tick"), legend("lightbulb", { style: "fill", color: GOLD }, "Key points to know"),
          legend("chat", { color: INK }, "From your 5 latest chats")) : null); };
    const list = (rh, size, lines, meta, room, words) => items.length ? List({ id: "todo", spacing: 0 }, head(room, words), items.map(it => row(it, rh, size, lines, meta)))
      : VStack({ spacing: 0, ...FULL }, words ? HStack({ height: 32, padding: { trailing: room }, ...LEFT }, t(words, 15, "semibold", { minScale: 0.8, ...LEFT })) : HStack({ height: 32, spacing: 8, ...LEFT }, badge(28, 17), t(label, 15, "semibold", LEFT)), quietState(!small && !medium));
    const base = { ...root, spacing: 4, align: "leading" };
    if (small) { const bar = !s.byTap ? null : tapping || !s.at ? (tapping ? quiet : main)(tapping ? "Tap again" : "Load", "refresh", null, { height: 32, font: 15, maxWidth: "infinity", margin: { leading: -4, trailing: -4 } })
        : HStack({ height: 32, spacing: 8, ...LEFT }, Spacer(), round("arrow-clockwise", "Refresh", "refresh", null, { frameAlign: "trailing" }));
      const rh = 122 - 32 - 20 - (bar ? 40 : 0);
      return VStack(base, bar, list(rh, 13, bar ? 1 : 3, true, 0), foot(false)); }
    const room = 96;
    if (medium) { const mid = items.length ? List({ id: "todo", spacing: 0 }, Header({ height: 44, spacing: 8, padding: { trailing: room } }, badge(40, 28), t("to do", 15, "semibold", { minScale: 0.8, ...LEFT })), items.map(it => row(it, 54, 13, 2, true)))
        : VStack({ spacing: 8, ...FULL }, HStack({ height: 44, spacing: 12, ...LEFT }, badge(40, 28), t("to do", 15, "semibold", LEFT)), quietState(false));
      return VStack(base, ZStack({ align: "topTrailing", ...FULL }, mid, corner), foot(false)); }
    const xl = f === "extraLarge", hh = xl ? 64 : 40;
    const heroRow = HStack({ spacing: 12, height: hh, ...LEFT }, badge(hh, xl ? 48 : 28), xl ? VStack({ align: "leading", spacing: 6, ...LEFT }, t(heroLabel, 17, "semibold", LEFT), second(s.key.length ? s.key.length + (s.key.length === 1 ? " key point to know" : " key points to know") : "from your WhatsApp chats", 15, LEFT))
      : t(heroLabel + " from your chats", 17, "semibold", LEFT));
    if (wide) return HStack({ ...root, spacing: 32, align: "top" },
      VStack({ align: "leading", spacing: 8, ...FULL, frameAlign: "topLeading" }, badge(64, 48), t(heroLabel + " from your chats", 17, "semibold", { lineLimit: 2, ...LEFT }),
        second(s.key.length ? s.key.length + (s.key.length === 1 ? " key point to know" : " key points to know") : "From your recent WhatsApp chats", 15, { lineLimit: 2, ...LEFT }),
        VStack({ align: "leading", spacing: 8, padding: { top: 8 }, ...LEFT }, [["square", { color: MINT }, "Tick a to-do when it's done"], ["lightbulb", { style: "fill", color: GOLD }, "Key points to know"], ["chat", { color: INK }, "Read from your 5 latest chats"]]
          .map(([name, o, words]) => HStack({ spacing: 12, height: 24, ...LEFT }, Icon(name, { font: 17, width: 32, ...o }), second(words, 15, LEFT)))), Spacer(), foot(false)),
      ZStack({ align: "topTrailing", ...FULL }, list(Math.floor((H - 40 - 32) / 4), 15, 2, true, room, "From chats"), corner));
    const rh = Math.floor((H - 40 - hh - 8 - 32 - (xl ? 24 : 20)) / (xl ? 5 : 4));
    return VStack({ ...base, spacing: 0 }, heroRow, Spacer({ minLength: 8, maxHeight: 8 }),
      ZStack({ align: "topTrailing", ...FULL }, list(rh, xl ? 15 : 13, 2, true, room, "From chats"), corner), Spacer({ minLength: xl ? 8 : 4, maxHeight: xl ? 8 : 4 }), foot(false));
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => { const s = ctx.state, n = s.todo.filter(x => !s.done.includes(x.k)).length, known = s.askKey || s.todo.length;
      return VStack({ spacing: 0 }, Icon("check-square", { font: 17, label: "WhatsApp to-dos" }), Text(known ? String(n) : "–", { font: 20, weight: "semibold", lineLimit: 1, minScale: 0.6, privacy: true })); },
    rectangular: ctx => { const s = ctx.state, left = s.todo.filter(x => !s.done.includes(x.k)), known = s.askKey || s.todo.length, first = left[0] || s.key[0];
      return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" },
        Text(!s.at ? "WhatsApp" : known ? "WhatsApp: " + left.length + " to do" : "WhatsApp to-dos", { font: 15, weight: "semibold", lineLimit: 1, minScale: 0.6, privacy: true }),
        Text(!s.at ? "Not loaded yet" : first ? first.t : "Nothing to do yet", { font: 15, color: first ? "secondary" : undefined, lineLimit: 2, privacy: true })); },
    inline: ctx => { const s = ctx.state, n = s.todo.filter(x => !s.done.includes(x.k)).length;
      return Text(!s.at ? "WhatsApp: not loaded" : s.askKey || s.todo.length ? "WhatsApp: " + n + " to do" : "WhatsApp to-dos", { lineLimit: 1, minScale: 0.6, privacy: true }); },
  },
};
