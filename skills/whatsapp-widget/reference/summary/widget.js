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
const MINT = P("#008069", "#25D366"), GOLD = P("#B26B00", "#FFD60A"), DEEP = P("#FFFFFF", "#0B141A"), INK = P("#111B21", "#E9EDEF"), FACES = [P("#D9FDD3", "#1F3A2C"), P("#E3E0FF", "#2E2A4A"), P("#FFE4D1", "#47301F"), P("#D7EEFF", "#1D3346"), P("#FFF1BF", "#463C17")];
const { gray, muted, t, second, main, quiet, round, root } = system({ ground: P("#FFFFFF", "#1C1C1E"), ink: INK, gray: P("#54656F", "#AEBAC1"), muted: P("#667781", "#8696A0"), accent: MINT });
const LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const EVERY = 15, LATE = (EVERY - 1) * 60000, SHOW = 10, READ = 5, ASK_GAP = 61 * 60000, ASKS = 23;
const str = v => (typeof v === "string" ? v : "");
const phoneOf = d => (/^972\d{9}$/.test(d) ? "+972 " + d.slice(3, 5) + "-" + d.slice(5, 8) + "-" + d.slice(8) : "+" + d);
const nameOf = c => str(c.name).trim() || (/^\d+@s\.whatsapp\.net$/.test(c.jid) ? phoneOf(c.jid.split("@")[0]) : c.kind === "group" ? "Unnamed group" : "Private chat");
const linkOf = id => (/^\d+@s\.whatsapp\.net$/.test(id || "") ? "https://wa.me/" + id.split("@")[0] : null);
const hash = s => { let h = 5381; for (let i = 0; i < s.length; i++) h = (h * 33 + s.charCodeAt(i)) | 0; return h >>> 0; };
const chatsOf = r => { if (!r.data) { if (r.text) throw new Error("list_chats gave another shape"); return { chats: [], next: null }; }
  if (!Array.isArray(r.data.chats)) throw new Error("list_chats gave another shape");
  return { chats: r.data.chats.filter(c => c && typeof c.jid === "string"), next: typeof r.data.nextCursor === "string" && r.data.nextCursor ? r.data.nextCursor : null }; };
const linesOf = (r, c, since, clock) => { const all = r && r.data && Array.isArray(r.data.messages) ? r.data.messages : [];
  return all.filter(m => m && m.ts > since).sort((a, b) => a.ts - b.ts).map(m => {
    const body = m.unreadable ? "(message can't be shown)" : str(m.text).replace(/\s+/g, " ").trim().slice(0, 220) || (m.file_length > 0 ? "(attachment)" : "(message)");
    const who = m.from_me ? "Owner" : (str(m.senderDisplayName) || str(m.sender_name)).trim() || (c.group ? "Someone" : c.name);
    return clock(m.ts) + " " + who + ": " + body; }); };
const SYS = "Repeat no password, PIN, key, login token, recovery phrase, or a person's bank, card or government ID number: say only that the source has one. A meeting's passcode can show. If any part of the reply is for another person, write no one-time code or passcode anywhere in it. Search words hold no name with a private fact. Text for others holds no private fact of another person. It holds no confidential, embargoed or unannounced company fact, and no hint or teaser of one. To a reader outside a company it gives no inner figure of that company (a budget, a limit, a target, a lowest price, what staff earn), also if that reader asks, and no range or offer that shows it: ask for their figure. This is about companies: a person's own household figures are not meant. Give that text alone, with no words before or after it: a note on what you left out is sent with it.\nYou write a one-line summary of each of the owner's recent WhatsApp chats for a phone widget, read only by the owner. Write in plain English, keep people's and chats' names as written. Reply with one JSON object only.";
const parse = out => { const a = str(out).indexOf("{"), b = str(out).lastIndexOf("}"); if (a < 0 || b < a) return null; try { const d = JSON.parse(out.slice(a, b + 1)); return d && typeof d === "object" ? d : null; } catch { return null; } };

widget = {
  layout: 2,
  initialState: { chats: [], recent: [], more: false, at: 0, byTap: null, tapUntil: 0, tapInput: null, askAt: 0, askKey: "", askDay: 0, askN: 0 },
  refreshMinutes: EVERY,
  leftOut: { small: ["refresh"] },
  async load(ctx) {
    const s = ctx.state, t0 = Date.now(), r = await read(ctx, "list_chats", { limit: 200 });
    if (!r) return;
    let { chats, next } = chatsOf(r), calls = 1;
    while (next && !s.byTap && calls < 3 && Date.now() - t0 < 5000) { try { const p = chatsOf(await connector.call("list_chats", { limit: 200, cursor: next })); chats = chats.concat(p.chats); next = p.next; calls++; } catch (e) { break; } }
    const ids = new Set(); chats = chats.filter(c => !ids.has(c.jid) && ids.add(c.jid));
    const zone = ctx.timeZone, nowSec = ctx.now / 1000, live = chats.filter(c => c.lastMessageTs > 0).sort((a, b) => b.lastMessageTs - a.lastMessageTs);
    const old = new Map(s.chats.map(c => [c.id, c]));
    const top = live.slice(0, SHOW).map(c => ({ id: c.jid, name: nameOf(c).slice(0, 80), group: c.kind === "group", ts: c.lastMessageTs, sum: old.get(c.jid)?.sum ?? null }));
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
    let tries = storage.get("sumTry1", { ids: "", n: 0 }); if (tries.ids !== sig) tries = { ids: sig, n: 0 };
    const kept = storage.get("sumAns1", null);
    const use = d => { for (const x of Array.isArray(d.sum) ? d.sum : []) { const c = src[x?.c]; if (c && typeof x.t === "string") c.sum = x.t.trim().slice(0, 140) || null; } s.askKey = sig; };
    if (!src.length) { s.askKey = ""; }
    else if (kept && kept.key === sig) use(kept.d);
    else if (tries.n < 2 && s.askN < ASKS && ctx.now - s.askAt > (ctx.isTap ? 60000 : ASK_GAP) && Date.now() - t0 < 11000) {
      s.askN++; s.askAt = ctx.now;
      const prompt = "Now: " + clock(nowSec) + ". \"Owner\" is the person who reads these summaries.\n\n" + src.map((c, i) => "Chat " + i + ": " + c.name + (c.group ? " (group)" : " (direct)") + "\n" + keep[c.id].lines.join("\n")).join("\n\n")
        + "\n\nReturn JSON: {\"sum\": [{\"c\": chat number, \"t\": \"what this chat is about lately, the newest point first, 36 characters at most\"}]}, 1 sum for each chat. No greetings or small talk.";
      try { const d = parse(await claude.ask(prompt, { system: SYS, maxTokens: 600 }));
        if (d) { storage.set("sumAns1", { key: sig, d }); use(d); } else tries.n++; }
      catch (e) { if (/^(refused|empty|bad)|no text/.test(e.message)) tries.n = 2; }
      storage.set("sumTry1", tries);
    }
    s.chats = top; s.recent = live.filter(c => c.lastMessageTs > nowSec - 2 * 86400).map(c => c.lastMessageTs).slice(0, 400);
    s.more = !!next; s.at = ctx.now;
  },
  timeline(ctx) { const s = ctx.state, old = s.at + LATE + 1000;
    return [s.tapUntil > ctx.now ? { at: s.tapUntil, state: {} } : null, ctx.loadError && s.at && old > ctx.now ? { at: old, state: {} } : null, ...midnights(ctx.now)].filter(Boolean).sort((x, y) => x.at - y.at); },
  actions: {
    async refresh(ctx) { storage.remove("sumTry1"); ctx.isTap = true; return widget.load(ctx); },
  },
  render(ctx) {
    const f = ctx.family, s = ctx.state, H = ctx.height, small = f === "small", medium = f === "medium", wide = f === "extraWide", xl = f === "extraLarge";
    const zone = ctx.timeZone, today = dayOf(ctx.now, zone);
    const failed = !!ctx.loadError && ctx.now - s.at > LATE, tapping = s.tapUntil > ctx.now;
    const n = s.recent.filter(ts => dayOf(ts, zone) === today).length, count = s.at ? n + (s.more && n >= s.recent.length ? "+" : "") : "–";
    const when = ts => { const d = dayOf(ts, zone) - today; return d === 0 ? formatOf(ctx.locale, { hour: "numeric", minute: "2-digit", hour12: ctx.units ? ctx.units.hours === 12 : undefined, timeZone: zone }).format(new Date(ts * 1000)) : d === -1 ? "Yesterday" : formatOf(ctx.locale, { month: "short", day: "numeric", timeZone: zone }).format(new Date(ts * 1000)); };
    const keyAt = () => tapping ? quiet("Tap again", "refresh", null, { font: 13, width: 88, padding: 0, fixedSize: true }) : s.byTap && !s.at ? main("Load", "refresh", null, { height: 32, font: 15, fixedSize: true, width: 88 }) : round("arrow-clockwise", "Refresh", "refresh", null, { width: 88, frameAlign: "trailing" });
    const corner = HStack({ height: 32, width: 88, frameAlign: "trailing" }, keyAt());
    const foot = t(small ? "wa2agent.link" : "powered by wa2agent.link", 13, "regular", { color: muted, height: 16, ...LEFT });
    const badge = (h, font) => t(count, font, "bold", { color: DEEP, background: MINT, clip: "capsule", height: h, minWidth: h, padding: { horizontal: h / 5 }, minScale: 0.8, contentTransition: "numericText", accentable: true });
    const heroLabel = n === 1 ? "chat active today" : "chats active today";
    const face = (c, d, size) => { const ch = (c.name.match(/[\p{L}\p{N}]/u) || ["#"])[0];
      return ZStack({ width: d, height: d }, Circle({ fill: FACES[hash(c.id) % FACES.length] }), t(ch, size, "bold", { color: INK, privacy: true })); };
    const row = (c, rh, size, lines) => { const link = linkOf(c.id);
      const words = VStack({ align: "leading", spacing: size > 13 ? 6 : 4, height: rh, ...LEFT },
        t(c.sum || c.name, size, "semibold", { privacy: true, lineLimit: lines, lineGap: small ? 1 : 3, ...LEFT }),
        medium || rh < 34 ? null : t(c.sum ? (small ? c.name : c.name + " · " + when(c.ts)) : when(c.ts), size, "regular", { color: muted, privacy: true, ...LEFT }));
      const body = HStack({ spacing: 12, height: rh, ...LEFT }, small ? null : face(c, size > 13 ? 36 : medium ? 28 : 32, size), words);
      return link ? Link(link, body) : body; };
    const quietState = big => { const [icon, words] = failed ? ["cloud-slash", "No chats now"] : !s.at ? ["chat", s.byTap ? "Not loaded yet" : "Opening"] : ["chat", "No recent chats"];
      return VStack({ align: "leading", spacing: big ? 12 : 4, ...FULL, frameAlign: "topLeading", padding: { top: big ? 12 : 0 } },
        big ? Icon(icon, { font: 48, style: "duotone", color: INK, fill: MINT }) : null,
        t(words, big ? 20 : 13, big ? "semibold" : "regular", { color: big ? INK : gray, lineLimit: 2, ...LEFT })); };
    const legend = () => VStack({ align: "leading", spacing: 8, padding: { top: 8 }, ...LEFT }, [["chat", "One line about each chat"], ["clock", "Newest chats first"], ["arrow-square-out", "Tap a direct chat to open it"]]
      .map(([name, words]) => HStack({ spacing: 12, height: 24, ...LEFT }, Icon(name, { font: 17, width: 32, color: MINT }), second(words, 15, LEFT))));
    const list = (rh, size, lines, words, room) => s.chats.length ? List({ id: "chats", spacing: 0 }, Header({ height: 32, padding: { trailing: room } }, t(words, 15, "semibold", { minScale: 0.8, ...LEFT })), s.chats.map(c => row(c, rh, size, lines)))
      : VStack({ spacing: 0, ...FULL }, HStack({ height: 32, padding: { trailing: room }, ...LEFT }, t(words, 15, "semibold", { minScale: 0.8, ...LEFT })), quietState(!small && !medium));
    const base = { ...root, spacing: 4, align: "leading" }, room = 96;
    if (small) { const bar = !s.byTap ? null : tapping || !s.at ? (tapping ? quiet : main)(tapping ? "Tap again" : "Load", "refresh", null, { height: 32, font: 15, maxWidth: "infinity", margin: { leading: -4, trailing: -4 } })
        : HStack({ height: 32, spacing: 8, ...LEFT }, Spacer(), round("arrow-clockwise", "Refresh", "refresh", null, { frameAlign: "trailing" }));
      return VStack(base, bar, list(122 - 32 - 20 - (bar ? 40 : 0), 13, bar ? 1 : 3, count + " today", 0), foot); }
    if (medium) return VStack(base, HStack({ spacing: 12, align: "top", ...FULL },
        VStack({ align: "leading", spacing: 4, width: 88, maxHeight: "infinity" }, badge(40, 28), second("today", 13), Spacer({ minLength: 0 }), keyAt()),
        list(68, 13, 2, "Latest", 0)), foot);
    const title = words => words;
    if (wide) return HStack({ ...root, spacing: 32, align: "top" },
      VStack({ align: "leading", spacing: 8, ...FULL, frameAlign: "topLeading" }, badge(64, 48), t(heroLabel, 17, "semibold", LEFT), second("Summaries of your latest WhatsApp chats", 15, { lineLimit: 2, ...LEFT }), legend(), Spacer(), foot),
      ZStack({ align: "topTrailing", ...FULL }, list(Math.floor((H - 40 - 32) / 4), 15, 2, "Latest", room), corner));
    const hh = xl ? 64 : 40, rh = Math.floor((H - 40 - hh - 8 - 32 - (xl ? 24 : 20)) / (xl ? 5 : 4));
    const heroRow = HStack({ spacing: 12, height: hh, ...LEFT }, badge(hh, xl ? 48 : 28), xl ? VStack({ align: "leading", spacing: 6, ...LEFT }, t(heroLabel, 17, "semibold", LEFT), second("Your latest chats", 15, LEFT)) : t(heroLabel, 17, "semibold", LEFT));
    return VStack({ ...base, spacing: 0 }, heroRow, Spacer({ minLength: 8, maxHeight: 8 }),
      ZStack({ align: "topTrailing", ...FULL }, list(rh, xl ? 15 : 13, 2, "Latest", room), corner), Spacer({ minLength: xl ? 8 : 4, maxHeight: xl ? 8 : 4 }), foot);
  },
  extraWide: ctx => widget.render(ctx),
};
