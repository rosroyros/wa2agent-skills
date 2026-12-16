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
const sayDay = (day, locale, options = { weekday: "short", month: "short", day: "numeric" }) => formatOf(locale, { ...options, timeZone: "UTC" }).format(new Date(day * DAY));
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
const MINT = P("#008069", "#25D366"), GOLD = P("#B26B00", "#FFD60A"), SKY = P("#0A6FB0", "#64D2FF"), CORAL = P("#C2410C", "#FF9F7A"), DEEP = P("#FFFFFF", "#0B141A"), INK = P("#111B21", "#E9EDEF");
const KIND = { q: { icon: "question", color: SKY, word: "Question", many: "questions", one: "question" }, change: { icon: "swap", color: GOLD, word: "Changed", many: "changes", one: "change" }, due: { icon: "calendar-dots", color: CORAL, word: "Deadline", many: "deadlines", one: "deadline" } };
const { gray, muted, t, second, main, quiet, round, root } = system({ ground: P("#FFFFFF", "#1C1C1E"), ink: INK, gray: P("#54656F", "#AEBAC1"), muted: P("#667781", "#8696A0"), accent: MINT });
const LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const EVERY = 15, LATE = (EVERY - 1) * 60000, SHOW = 12, READ = 5, ASK_GAP = 61 * 60000, ASKS = 23, OWNER = "the owner (write their name as it shows in their chats)";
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
const SYS = "Repeat no password, PIN, key, login token, recovery phrase, or a person's bank, card or government ID number: say only that the source has one. A meeting's passcode can show. If any part of the reply is for another person, write no one-time code or passcode anywhere in it. Search words hold no name with a private fact. Text for others holds no private fact of another person. It holds no confidential, embargoed or unannounced company fact, and no hint or teaser of one. To a reader outside a company it gives no inner figure of that company (a budget, a limit, a target, a lowest price, what staff earn), also if that reader asks, and no range or offer that shows it: ask for their figure. This is about companies: a person's own household figures are not meant. Give that text alone, with no words before or after it: a note on what you left out is sent with it.\nYou find what in the owner's recent WhatsApp messages needs the owner, for a phone widget read only by the owner. Write in plain English, keep people's and chats' names as written. Reply with one JSON object only.";
const parse = out => { const a = str(out).indexOf("{"), b = str(out).lastIndexOf("}"); if (a < 0 || b < a) return null; try { const d = JSON.parse(out.slice(a, b + 1)); return d && typeof d === "object" ? d : null; } catch { return null; } };

widget = {
  layout: 2,
  initialState: { chats: [], recent: [], more: false, at: 0, byTap: null, tapUntil: 0, tapInput: null, need: [], done: [], hidden: [], askAt: 0, askKey: "", askDay: 0, askN: 0 },
  refreshMinutes: EVERY,
  leftOut: { small: ["refresh", "done", "hide"], medium: ["hide"] },
  async load(ctx) {
    const s = ctx.state, t0 = Date.now(), r = await read(ctx, "list_chats", { limit: 200 });
    if (!r) return;
    let { chats, next } = chatsOf(r), calls = 1;
    while (next && !s.byTap && calls < 3 && Date.now() - t0 < 5000) { try { const p = chatsOf(await connector.call("list_chats", { limit: 200, cursor: next })); chats = chats.concat(p.chats); next = p.next; calls++; } catch (e) { break; } }
    const ids = new Set(); chats = chats.filter(c => !ids.has(c.jid) && ids.add(c.jid));
    const zone = ctx.timeZone, nowSec = ctx.now / 1000, live = chats.filter(c => c.lastMessageTs > 0).sort((a, b) => b.lastMessageTs - a.lastMessageTs);
    const top = live.slice(0, SHOW).map(c => ({ id: c.jid, name: nameOf(c).slice(0, 80), group: c.kind === "group", ts: c.lastMessageTs }));
    const clock = ts => formatOf("en-GB", { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: zone }).format(new Date(ts * 1000));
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
    let tries = storage.get("needTry1", { ids: "", n: 0 }); if (tries.ids !== sig) tries = { ids: sig, n: 0 };
    const kept = storage.get("needAns1", null);
    const use = d => { const item = x => x && KIND[x.k] && typeof x.t === "string" && x.t.trim() ? { k: hash(x.k + x.t.trim()), kind: x.k, t: x.t.trim().slice(0, 140), id: src[x.c]?.id ?? null, n: src[x.c]?.name ?? "", due: /^\d{4}-\d{2}-\d{2}$/.test(str(x.due)) ? x.due : null } : null;
      s.need = (Array.isArray(d.items) ? d.items : []).map(item).filter(Boolean).slice(0, 6);
      s.askKey = sig; s.done = s.done.filter(k => s.need.some(x => x.k === k)); };
    if (!src.length) { s.need = []; s.askKey = ""; }
    else if (kept && kept.key === sig) { if (s.askKey !== sig) use(kept.d); }
    else if (tries.n < 2 && s.askN < ASKS && ctx.now - s.askAt > (ctx.isTap ? 60000 : ASK_GAP) && Date.now() - t0 < 11000) {
      s.askN++; s.askAt = ctx.now;
      const prompt = "Now: " + clock(nowSec) + ". The owner is " + OWNER + "; the owner's own messages are marked \"Owner\".\n\n" + src.map((c, i) => "Chat " + i + ": " + c.name + (c.group ? " (group)" : " (direct)") + "\n" + keep[c.id].lines.join("\n")).join("\n\n")
        + "\n\nFind what needs the owner. Return JSON: {\"items\": [{\"k\": \"q\" | \"change\" | \"due\", \"t\": \"40 characters at most\", \"c\": chat number, \"due\": \"YYYY-MM-DD\" or null}]}."
        + " q: a question someone asked the owner (by name, in a direct chat, or to all where the owner should answer) that the owner has not answered, as who asks what (\"Dana: can you drive Thu?\")."
        + " change: a plan, time or place that changed, with the new value (\"Trip moved to Sun 8:00\")."
        + " due: a deadline, payment or form the owner must handle, with its date in due."
        + " At most 6 items, the most urgent first. Only real ones; an empty list is fine. No greetings or small talk.";
      try { const d = parse(await claude.ask(prompt, { system: SYS, maxTokens: 700 }));
        if (d) { storage.set("needAns1", { key: sig, d }); use(d); } else tries.n++; }
      catch (e) { if (/^(refused|empty|bad)|no text/.test(e.message)) tries.n = 2; }
      storage.set("needTry1", tries);
    }
    s.chats = top; s.recent = []; s.more = !!next; s.at = ctx.now;
  },
  timeline(ctx) { const s = ctx.state, old = s.at + LATE + 1000;
    return [s.tapUntil > ctx.now ? { at: s.tapUntil, state: {} } : null, ctx.loadError && s.at && old > ctx.now ? { at: old, state: {} } : null, ...midnights(ctx.now)].filter(Boolean).sort((x, y) => x.at - y.at); },
  actions: {
    async refresh(ctx) { storage.remove("needTry1"); ctx.isTap = true; return widget.load(ctx); },
    async done(ctx, args) { const s = ctx.state, k = args?.k; if (!k) return; s.done = s.done.includes(k) ? s.done.filter(x => x !== k) : s.done.concat(k).slice(-40); },
    async hide(ctx, args) { const s = ctx.state, k = args?.k; if (!k) return; s.hidden = (s.hidden ?? []).filter(x => x !== k).concat(k).slice(-60); s.done = s.done.filter(x => x !== k); },
  },
  render(ctx) {
    const f = ctx.family, s = ctx.state, H = ctx.height, small = f === "small", medium = f === "medium", wide = f === "extraWide";
    const failed = !!ctx.loadError && ctx.now - s.at > LATE, tapping = s.tapUntil > ctx.now, known = !!(s.askKey || s.need.length);
    const hid = s.hidden ?? [], shown = s.need.filter(x => !hid.includes(x.k)), left = shown.filter(x => !s.done.includes(x.k)), open = left.length, count = known ? String(open) : "–";
    const today = dayOf(ctx.now, ctx.timeZone), items = shown;
    const dueWord = d => { if (!d) return "Deadline"; const n = dayOf(d, ctx.timeZone) - today;
      return n < 0 ? "Overdue" : n === 0 ? "Due today" : n === 1 ? "Due tomorrow" : "Due " + sayDay(dayOf(d), ctx.locale, n < 7 ? { weekday: "short" } : { month: "short", day: "numeric" }); };
    const counts = Object.keys(KIND).map(k => [k, left.filter(x => x.kind === k).length]).filter(([, n]) => n);
    const kindsRow = fallback => counts.length ? HStack({ spacing: 16, ...LEFT }, counts.map(([k, n]) => HStack({ spacing: 6 }, Icon(KIND[k].icon, { font: 15, style: "fill", color: KIND[k].color, label: n === 1 ? KIND[k].one : KIND[k].many }), t(n, 15, "semibold", { privacy: true }))))
      : second(fallback, 15, LEFT);
    const keyAt = () => tapping ? quiet("Tap again", "refresh", null, { font: 13, width: 88, padding: 0, fixedSize: true }) : s.byTap && !s.at ? main("Load", "refresh", null, { height: 32, font: 15, fixedSize: true, width: 88 }) : round("arrow-clockwise", "Refresh", "refresh", null, { width: 88, frameAlign: "trailing" });
    const corner = HStack({ height: medium ? 44 : 32, width: 88, frameAlign: "trailing" }, keyAt());
    const foot = t(small ? "wa2agent.link" : "powered by wa2agent.link", 13, "regular", { color: muted, height: 16, ...LEFT });
    const calm = known && open === 0;
    const clockOf = ms => { const d = dayOf(ms / 1000, ctx.timeZone) - today; return d === 0 ? formatOf(ctx.locale, { hour: "numeric", minute: "2-digit", hour12: ctx.units ? ctx.units.hours === 12 : undefined, timeZone: ctx.timeZone }).format(new Date(ms)) : d === -1 ? "yesterday" : sayDay(dayOf(ms / 1000, ctx.timeZone), ctx.locale, { weekday: "short" }); };
    const heroLabel = calm ? (shown.length ? "All done" : "All clear") : count === "–" ? "Needs you" : open === 1 ? "needs you" : "need you";
    const badge = (h, font) => calm ? ZStack({ width: h, height: h }, Circle({ fill: MINT }), Icon("check", { font: Math.round(font * 0.7), weight: "bold", color: DEEP, label: "Nothing needs you", accentable: true }))
      : t(count, font, "bold", { color: DEEP, background: MINT, clip: "capsule", height: h, minWidth: h, padding: { horizontal: h / 5 }, minScale: 0.8, contentTransition: "numericText", accentable: true, privacy: true });
    const smallHead = calm ? heroLabel : count === "–" ? "Needs you" : count + " " + heroLabel;
    const head = (room, words) => words ? Header({ height: 32, padding: { trailing: room } }, t(words, 15, "semibold", { minScale: 0.8, ...LEFT }))
      : Header({ height: 32 }, t(smallHead, 15, "semibold", { minScale: 0.75, privacy: true, ...LEFT }));
    const mark = it => { const on = s.done.includes(it.k);
      return Button({ action: "done", args: { k: it.k } }, Icon(on ? "check-square" : "square", { font: 20, style: on ? "fill" : "regular", color: MINT, width: 32, height: 32, label: on ? "Done" : "Not done" })); };
    const row = (it, rh, size, lines, meta) => { const done = s.done.includes(it.k), link = linkOf(it.id), K = KIND[it.kind];
      const what = it.kind === "due" ? dueWord(it.due) : K.word, late = it.kind === "due" && it.due && dayOf(it.due, ctx.timeZone) - today <= 1;
      const words = VStack({ align: "leading", spacing: size > 13 ? 6 : 4, height: rh, ...LEFT },
        t(it.t, size, "semibold", { privacy: true, lineLimit: lines, opacity: done ? 0.5 : 1, lineGap: small ? 1 : 3, ...LEFT }),
        meta ? HStack({ spacing: 6, ...LEFT }, Icon(K.icon, { font: size, style: "fill", color: K.color, label: K.word }),
          t(what + (it.n ? " · " + it.n : ""), size, late ? "semibold" : "regular", { color: late ? CORAL : muted, privacy: true, ...LEFT })) : null);
      const body = link ? Link(link, words) : words;
      return small ? VStack({ height: rh, ...LEFT }, body) : HStack({ spacing: 8, height: rh, ...LEFT }, mark(it), body, medium ? null : Button({ action: "hide", args: { k: it.k } }, Icon("x", { font: 15, color: muted, width: 32, height: 32, label: "Remove" }))); };
    const legendRows = (h, lead) => [["question", SKY, "Questions people asked you"], ["swap", GOLD, "Plans that changed"], ["calendar-dots", CORAL, "Deadlines with their dates"]]
      .map(([name, color, words]) => HStack({ spacing: 12, height: h, ...LEFT }, Icon(name, { font: 17, width: 32, style: "fill", color }), second(words, 15, LEFT)));
    const quietState = () => { const big = !small && !medium, xl = f === "extraLarge", first = !!s.at && !failed, clear = first && known;
      const [icon, words, line, o] = failed ? ["cloud-slash", "No connection", "Trying again soon", {}]
        : !s.at ? ["chat", s.byTap ? "Not loaded yet" : "Opening", s.byTap ? "Tap Load to start" : "Reading your chats", {}]
        : known ? ["check-circle", "Nothing needs you", "Checked " + clockOf(s.at), { style: "fill", color: MINT }]
        : ["chat", "Nothing yet", big ? "Your next items show here" : small ? "Questions, plans, dates" : "Questions, plans and dates show here", {}];
      if (!big) return VStack({ align: "leading", spacing: 4, ...FULL, frameAlign: "topLeading" },
        HStack({ spacing: 8, ...LEFT }, small ? null : Icon(icon, { font: 17, color: MINT, ...o }), t(words, 15, "semibold", { minScale: 0.8, lineLimit: small ? 2 : 1, ...LEFT })),
        small && s.byTap ? null : small && first && !clear ? HStack({ spacing: 12, height: 24, ...LEFT }, [["question", SKY, "Questions"], ["swap", GOLD, "Changed plans"], ["calendar-dots", CORAL, "Deadlines"]].map(([name, color, label]) => Icon(name, { font: 17, style: "fill", color, label })))
          : second(line, 13, { lineLimit: 2, ...LEFT }));
      return VStack({ align: "leading", spacing: 12, ...FULL, frameAlign: "topLeading", padding: { top: 12 } },
        !first || (xl && !known) ? Icon(icon, o.style ? { font: xl ? 56 : 40, ...o } : { font: xl ? 56 : 40, style: "duotone", color: INK, fill: MINT }) : null,
        VStack({ align: "leading", spacing: 4, ...LEFT }, t(words, 20, "semibold", { lineLimit: 2, ...LEFT }), second(line, 15, { lineLimit: 2, ...LEFT })),
        first && !wide ? VStack({ align: "leading", spacing: xl ? 12 : 8, padding: { top: 4 }, ...LEFT }, legendRows(xl ? 36 : 24)) : null); };
    const list = (rh, size, lines, meta, room, words) => items.length ? List({ id: "need", spacing: 0 }, head(room, words), items.map(it => row(it, rh, size, lines, meta)))
      : VStack({ spacing: 0, ...FULL }, HStack({ height: 32, padding: { trailing: room }, ...LEFT }, t(words || smallHead, 15, "semibold", { minScale: 0.75, ...LEFT })), quietState());
    const base = { ...root, spacing: 4, align: "leading" };
    if (small) { if (s.byTap && (tapping || !s.at)) return VStack(base, t(smallHead, 15, "semibold", { height: 32, minScale: 0.75, ...LEFT }),
          second(tapping ? "Tap to load" : "Not loaded yet", 13, { ...FULL, frameAlign: "topLeading" }),
          (tapping ? quiet : main)(tapping ? "Tap again" : "Load", "refresh", null, { height: 32, font: 13, width: 88, padding: 0, fixedSize: true }), foot);
      const bar = !s.byTap ? null : HStack({ height: 32, spacing: 8, ...LEFT }, Spacer(), round("arrow-clockwise", "Refresh", "refresh", null, { frameAlign: "trailing" }));
      const rh = 122 - 32 - 20 - (bar ? 36 : 0);
      return VStack(base, bar, list(rh, 13, bar ? 2 : 4, false, 0), foot); }
    const room = 96;
    if (medium) return VStack(base, HStack({ spacing: 12, align: "top", ...FULL },
        VStack({ align: "leading", spacing: 4, width: 88, maxHeight: "infinity" }, badge(40, 28), second(heroLabel, 13), Spacer({ minLength: 0 }), keyAt()),
        list(35, 13, 2, false, 0, "WhatsApp")), foot);
    const xl = f === "extraLarge", hh = xl ? 64 : 40;
    const heroRow = HStack({ spacing: 12, height: hh, ...LEFT }, badge(hh, xl ? 48 : 28), xl ? VStack({ align: "leading", spacing: 6, ...LEFT }, t(heroLabel, 17, "semibold", LEFT), kindsRow("From your WhatsApp chats"))
      : t(heroLabel, 17, "semibold", LEFT));
    if (wide) return HStack({ ...root, spacing: 32, align: "top" },
      VStack({ align: "leading", spacing: 8, ...FULL, frameAlign: "topLeading" }, badge(64, 48), t(heroLabel, 17, "semibold", LEFT),
        kindsRow("From your WhatsApp chats"),
        VStack({ align: "leading", spacing: 8, padding: { top: 8 }, ...LEFT }, legendRows(24, true)), Spacer(), foot),
      ZStack({ align: "topTrailing", ...FULL }, list(Math.floor((H - 40 - 32) / 4), 13, 2, true, room, "WhatsApp"), corner));
    const rh = Math.floor((H - 40 - hh - 8 - 32 - (xl ? 24 : 20)) / (xl ? 5 : 4));
    return VStack({ ...base, spacing: 0 }, heroRow, Spacer({ minLength: 8, maxHeight: 8 }),
      ZStack({ align: "topTrailing", ...FULL }, list(rh, 13, 2, true, room, "WhatsApp"), corner), Spacer({ minLength: xl ? 8 : 4, maxHeight: xl ? 8 : 4 }), foot);
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => { const s = ctx.state, n = s.need.filter(x => !(s.hidden ?? []).includes(x.k) && !s.done.includes(x.k)).length, known = s.askKey || s.need.length;
      return VStack({ spacing: 0 }, Icon("hand-waving", { font: 17, label: "WhatsApp, needs you" }), Text(known ? String(n) : "–", { font: 20, weight: "semibold", lineLimit: 1, minScale: 0.6, privacy: true })); },
    rectangular: ctx => { const s = ctx.state, left = s.need.filter(x => !(s.hidden ?? []).includes(x.k) && !s.done.includes(x.k)), known = s.askKey || s.need.length, first = left[0];
      return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" },
        Text(!s.at ? "WhatsApp" : known ? (left.length ? "WhatsApp: " + left.length + (left.length === 1 ? " needs you" : " need you") : "WhatsApp: all clear") : "WhatsApp", { font: 15, weight: "semibold", lineLimit: 1, minScale: 0.6, privacy: true }),
        Text(!s.at ? "Not loaded yet" : first ? first.t : known ? "Nothing needs you" : "Nothing yet", { font: 15, color: first ? "secondary" : undefined, lineLimit: 2, privacy: true })); },
    inline: ctx => { const s = ctx.state, n = s.need.filter(x => !(s.hidden ?? []).includes(x.k) && !s.done.includes(x.k)).length;
      return Text(!s.at ? "WhatsApp: not loaded" : s.askKey || s.need.length ? (n ? "WhatsApp: " + n + (n === 1 ? " needs you" : " need you") : "WhatsApp: all clear") : "WhatsApp: waiting", { lineLimit: 1, minScale: 0.6, privacy: true }); },
  },
};
