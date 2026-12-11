// Run: node tests/wrapped/export-test.js /path/to/empty-test-directory
// Requires Playwright, its Chromium, and ffmpeg on PATH, like the exporter.
// The caller owns the test directory and can remove it after inspecting the output.
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const dir = process.argv[2];
if (!dir) throw new Error('Provide an empty test directory');
fs.mkdirSync(dir, { recursive: true });
if (fs.readdirSync(dir).length) throw new Error('Test directory must be empty');
const root = path.resolve(dir);
const emptyPath = path.join(root, 'empty-path');
fs.mkdirSync(emptyPath);
const html = path.join(root, 'story.html');
fs.writeFileSync(html, `<!doctype html><style>body{margin:0}section{width:405px;height:720px;background:#ffe86d}</style>
<section class="slide">Synthetic slide</section><section class="card">Synthetic summary</section>
<script>window.wrappedCount=1;window.wrappedShow=()=>{};</script>`);
const exporter = path.resolve(__dirname, '../../skills/whatsapp-wrapped/scripts/export.js');
const missingMessage = 'ffmpeg not found: made summary.png and slides, skipped wrapped.mp4 and wrapped.gif. Install ffmpeg (macOS: brew install ffmpeg; Debian/Ubuntu: sudo apt install ffmpeg; or pip install imageio-ffmpeg and set FFMPEG_PATH) and run again.';

function run(out, env) {
  const result = spawnSync(process.execPath, [exporter, html, out], { env, encoding: 'utf8' });
  assert.strictEqual(result.status, 0, `export failed: ${result.error || result.stderr}`);
  return result.stdout.trim();
}
function png(file) {
  const data = fs.readFileSync(file);
  assert(data.subarray(0, 8).equals(Buffer.from('89504e470d0a1a0a', 'hex')), `${file} is not a PNG`);
  assert.strictEqual(data.readUInt32BE(16), 1080);
  assert.strictEqual(data.readUInt32BE(20), 1920);
}
function stills(out) {
  png(path.join(out, 'slide-01.png'));
  png(path.join(out, 'summary.png'));
}
const missing = path.join(root, 'missing');
const noFfmpeg = { ...process.env, PATH: emptyPath };
delete noFfmpeg.FFMPEG_PATH;
assert.strictEqual(run(missing, noFfmpeg), missingMessage);
stills(missing);
assert(!fs.existsSync(path.join(missing, 'wrapped.mp4')));
assert(!fs.existsSync(path.join(missing, 'wrapped.gif')));

const video = path.join(root, 'video');
const env = { ...process.env };
delete env.FFMPEG_PATH;
run(video, env);
stills(video);
const mp4 = fs.readFileSync(path.join(video, 'wrapped.mp4'));
assert.strictEqual(mp4.subarray(4, 8).toString('ascii'), 'ftyp');
const gif = fs.readFileSync(path.join(video, 'wrapped.gif'));
assert(/^GIF8[79]a$/.test(gif.subarray(0, 6).toString('ascii')));
for (const name of ['wrapped.mp4', 'wrapped.gif']) {
  const decoded = spawnSync('ffmpeg', ['-v', 'error', '-i', path.join(video, name), '-f', 'null', '-'], { encoding: 'utf8' });
  assert.strictEqual(decoded.status, 0, `Could not decode ${name}: ${decoded.error || decoded.stderr}`);
}
console.log('Exporter regression passed: stills, missing ffmpeg, MP4 and GIF');
