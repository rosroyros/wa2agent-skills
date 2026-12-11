// Turn wrapped.html into files people can send in WhatsApp.
//
//   node scripts/export.js wrapped.html out-dir
//
// Writes:
//   out-dir/summary.png       the whole year on one image (1080x1920). Send this one to the group:
//                             one message, and it ends with the prompt people forward to their AI.
//   out-dir/slide-01.png ...  every slide as a still image (1080x1920)
//   out-dir/wrapped.gif       the whole story as a GIF (405 px, 12 fps). GIFs play by themselves
//                             in a WhatsApp chat, so this is the one to send.
//   out-dir/wrapped.mp4       the whole story as a 720p video, for Status, or where a .gif shows
//                             as a still photo (Telegram does this)
//
// Needs Node with Playwright (and its Chromium). Video and GIF also need ffmpeg;
// without it the still images are still produced. Motion is rendered frame by frame
// (every animation paused and stepped), so the video is smooth on any machine.
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const FPS = 30;

function findFfmpeg() {
  const works = (exe) => exe && spawnSync(exe, ['-version'], { stdio: 'ignore' }).status === 0;
  if (works(process.env.FFMPEG_PATH)) return process.env.FFMPEG_PATH;
  if (works('ffmpeg')) return 'ffmpeg';
  const python = spawnSync('python3', ['-c', 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())'], { encoding: 'utf8' });
  const bundled = python.status === 0 && python.stdout.trim();
  return works(bundled) ? bundled : null;
}

function ffmpeg(exe, args) {
  const ff = spawn(exe, ['-v', 'error', '-y', ...args], { stdio: ['pipe', 'inherit', 'inherit'] });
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

// Seconds each slide stays up: a beat for the cover, time to read an award, a little longer
// on the last slide so people can take in the prompt. Pace set by review: 2.5 / 3.5 / 4 s.
const COVER = 2.5, SLIDE = 3.5, LAST = 4;
const QUICK = 3; // the emoji slide is a glance, not a read
const MOMENT = 3; // per memory on the moments slide, plus one beat
const PODIUM = 6.5; // Most Messages reveals 3rd, 2nd, 1st over about 3 s
const JOKE = 5.5; // a slide with a joke bubble needs time to read the fact, then the joke
const EXCHANGE = 7; // fastest reply: the fact, the two-message exchange, then the joke

(async () => {
  const [, , html, outDir] = process.argv;
  if (!html || !outDir) {
    console.error('usage: node export.js wrapped.html out-dir');
    process.exit(2);
  }
  const ffmpegPath = findFfmpeg();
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

  if (!ffmpegPath) {
    await b.close();
    console.log('ffmpeg not found: made summary.png and slides, skipped wrapped.mp4 and wrapped.gif. Install ffmpeg (macOS: brew install ffmpeg; Debian/Ubuntu: sudo apt install ffmpeg; or pip install imageio-ffmpeg and set FFMPEG_PATH) and run again.');
    return;
  }

  // 2. The whole story as a 720p video, then the same frames as a GIF.
  const mp4path = path.join(outDir, 'wrapped.mp4');
  const mp4 = ffmpeg(ffmpegPath, ['-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    // 720p with tune=animation: flat colours compress well, and WhatsApp shrinks larger video anyway.
    '-vf', 'scale=720:1280:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-tune', 'animation',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4path]);
  const jokes = await page.evaluate(() => [...document.querySelectorAll('section.slide')].map((s) => !!s.querySelector('.note')));
  const kinds2 = await page.evaluate(() => [...document.querySelectorAll('section.slide')].map((s) => s.dataset.kind));
  const chats = await page.evaluate(() => [...document.querySelectorAll('section.slide')].map((s) => !!s.querySelector('.xch')));
  for (let k = 0; k < n; k++) {
    const nMom = kinds2[k] === 'moments' ? await page.evaluate((k) => document.querySelectorAll('section.slide')[k].querySelectorAll('.mo').length, k) : 0;
    const secs = k === 0 ? COVER : k === n - 1 ? LAST : nMom ? 1 + MOMENT * nMom : kinds2[k] === 'speed' && chats[k] ? EXCHANGE : kinds2[k] === 'loudest' ? PODIUM + (jokes[k] ? 1.5 : 0) : jokes[k] ? JOKE : kinds2[k] === 'emoji' ? QUICK : SLIDE;
    await frames(page, k, secs, FPS, mp4.ff.stdin);
  }
  mp4.ff.stdin.end();
  await mp4.done;
  const gif = ffmpeg(ffmpegPath, ['-nostdin', '-i', mp4path,
    '-vf', 'fps=12,scale=405:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',
    '-loop', '0', path.join(outDir, 'wrapped.gif')]);
  await gif.done;

  await b.close();
  console.log(`Wrote ${n} slides, summary.png, wrapped.gif and wrapped.mp4 to ${outDir}`);
})().catch((e) => { console.error(e.message); process.exit(1); });
