const { chromium } = require('/Users/ronjan/.npm/_npx/e41f203b7505f1fb/node_modules/playwright-core');
const fs = require('fs');
(async () => {
  const plan = JSON.parse(fs.readFileSync(process.argv[2]));
  const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium-1234/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', args: ['--allow-file-access-from-files'] });
  const p = await b.newPage(); await p.goto('file://' + __dirname + '/score.html');
  const r = await p.evaluate(pl => render(pl), plan);
  fs.writeFileSync('score.wav', Buffer.from(r.wav, 'base64'));
  fs.writeFileSync('marks.json', JSON.stringify({ beat: r.beat, marks: r.marks }, null, 1));
  console.log('peak', r.peak.toFixed(3), 'segments', r.marks.length, 'end', (r.marks.at(-1).start + r.marks.at(-1).beats * r.beat).toFixed(2));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
