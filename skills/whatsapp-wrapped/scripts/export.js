// Turn wrapped.html into files people can send in WhatsApp.
//
//   node scripts/export.js wrapped.html out-dir
//
// Writes:
//   out-dir/summary.png       the whole year on one image (1080x1920). Send this one to the group:
//                             one message, and it ends with the prompt people forward to their AI.
//   out-dir/slide-01.png ...  every slide as a still image (1080x1920)
//   out-dir/teaser.gif        a loop of cover, two awards, the "make your own" slide; each stays up long enough to read.
//                             GIFs play by themselves in a WhatsApp chat.
//   out-dir/wrapped.mp4       the whole story as a video, for Status
//
// Needs Node with Playwright (and its Chromium) and ffmpeg. Motion is rendered frame by
// frame (every animation paused and stepped), so the video is smooth on any machine.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const FPS = 30;

function ffmpeg(args) {
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', ...args], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((ok, bad) => ff.on('close', (c) => (c === 0 ? ok() : bad(new Error('ffmpeg failed: ' + c)))));
  return { ff, done };
}

async function frames(page, k, seconds, fps, sink) {
  await page.evaluate((k) => { window.wrappedShow(k); document.getAnimations().forEach((a) => a.pause()); }, k);
  const n = Math.round(seconds * fps);
  for (let f = 0; f < n; f++) {
    await page.evaluate((t) => document.getAnimations().forEach((a) => { a.currentTime = t; }), (f * 1000) / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!sink.write(buf)) await new Promise((r) => sink.once('drain', r));
  }
}

// How long a slide stays up: its entrance motion, then reading time at about 4 words a
// second, then one beat to take it in. Clamped to 3-7 s so short slides don't flash past
// and long ones don't stall.
async function dwell(page, k) {
  const { motion, words } = await page.evaluate((k) => {
    window.wrappedShow(k);
    const slide = document.querySelectorAll('section.slide')[k];
    let end = 0;
    for (const a of document.getAnimations()) {
      const t = a.effect && a.effect.getComputedTiming().endTime;
      if (a.effect && slide.contains(a.effect.target) && Number.isFinite(t)) end = Math.max(end, t);
    }
    const text = (slide.innerText || '').replace(/\d[\d,.]*/g, ' 1 ');
    return { motion: end / 1000, words: text.split(/\s+/).filter(Boolean).length };
  }, k);
  return Math.min(7, Math.max(3, motion + words / 4 + 1));
}

(async () => {
  const [, , html, outDir] = process.argv;
  if (!html || !outDir) {
    console.error('usage: node export.js wrapped.html out-dir');
    process.exit(2);
  }
  fs.mkdirSync(outDir, { recursive: true });
  const url = 'file://' + path.resolve(html);
  const b = await chromium.launch();
  const page = await b.newPage({ viewport: { width: 720, height: 1280 }, deviceScaleFactor: 1.5 });
  await page.goto(url + '#auto=0', { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const n = await page.evaluate(() => window.wrappedCount);
  if (!n) throw new Error('no slides found: is this a wrapped.html made by wrapped.py render?');

  // 1. Stills: without the "play" class a slide shows its finished, motionless state.
  for (let k = 0; k < n; k++) {
    await page.evaluate((k) => { window.wrappedShow(k); document.querySelectorAll('.slide.play').forEach((s) => s.classList.remove('play')); }, k);
    await page.screenshot({ path: path.join(outDir, `slide-${String(k + 1).padStart(2, '0')}.png`) });
  }

  // 1b. Summary card: the whole year on one image, ending with the prompt and QR.
  const cp = await b.newPage({ viewport: { width: 405, height: 720 }, deviceScaleFactor: 8 / 3 });
  await cp.goto(url + '#card', { waitUntil: 'networkidle' });
  await cp.evaluate(() => document.fonts.ready);
  await (await cp.$('section.card')).screenshot({ path: path.join(outDir, 'summary.png') });
  await cp.close();

  // 2. Teaser GIF: cover, the two awards after the leaderboard, the last slide. 12 fps, 405 px wide.
  const kinds = await page.evaluate(() => [...document.querySelectorAll('section.slide')].map((s) => s.dataset.kind));
  const pick = [0];
  const firstAward = kinds.findIndex((k) => k === 'loudest');
  for (const k of [firstAward, kinds.findIndex((k, i) => i > firstAward && ['laugh', 'ghost', 'night'].includes(k))]) {
    if (k > 0 && !pick.includes(k)) pick.push(k);
  }
  pick.push(n - 1);
  const secs = [];
  for (const k of pick) secs.push(await dwell(page, k));
  console.log('teaser seconds per slide:', secs.map((x) => x.toFixed(1)).join(' '));
  const gif = ffmpeg(['-f', 'image2pipe', '-framerate', '12', '-c:v', 'mjpeg', '-i', '-',
    '-vf', 'scale=405:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',
    '-loop', '0', path.join(outDir, 'teaser.gif')]);
  for (let i = 0; i < pick.length; i++) await frames(page, pick[i], secs[i], 12, gif.ff.stdin);
  gif.ff.stdin.end();
  await gif.done;
  // Same loop as a short silent MP4, rendered from full-size frames: Telegram and some phones
  // show a .gif as a still photo, but play a short muted video as a looping animation.
  const tmp4 = ffmpeg(['-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
    path.join(outDir, 'teaser.mp4')]);
  for (let i = 0; i < pick.length; i++) await frames(page, pick[i], secs[i], FPS, tmp4.ff.stdin);
  tmp4.ff.stdin.end();
  await tmp4.done;

  // 3. Full video.
  const mp4 = ffmpeg(['-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
    path.join(outDir, 'wrapped.mp4')]);
  for (let k = 0; k < n; k++) await frames(page, k, await dwell(page, k), FPS, mp4.ff.stdin);
  mp4.ff.stdin.end();
  await mp4.done;

  await b.close();
  console.log(`Wrote ${n} slides, teaser.gif, teaser.mp4 and wrapped.mp4 to ${outDir}`);
})().catch((e) => { console.error(e.message); process.exit(1); });
