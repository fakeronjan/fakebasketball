const { chromium } = require('/Users/ronjan/.npm/_npx/e41f203b7505f1fb/node_modules/playwright-core');
const fs = require('fs');
const SEASONS = +process.argv[2] || 3, FS = +process.argv[3] || 20;
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch({ executablePath: process.env.HOME + '/Library/Caches/ms-playwright/chromium-1234/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing' });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  await p.goto('http://localhost:8765/index.html');
  await p.waitForFunction(() => document.getElementById('loading') && document.getElementById('loading').style.display === 'none', null, { timeout: 240000 });
  await p.evaluate(fs_ => { term.options.fontSize = fs_; window.dispatchEvent(new Event('resize')); }, FS);
  const view = () => p.evaluate(() => { const b = term.buffer.active; const s = []; for (let i = b.viewportY; i < b.viewportY + term.rows; i++) s.push(b.getLine(i).translateToString(true)); return s.join('\n'); });
  let last = '', n = 0, t0 = Date.now(); const log = fs.createWriteStream('log.jsonl');
  let season = 0;
  while (Date.now() - t0 < 3 * 3600e3) {
    let v = await view(), stable = 0;
    for (let k = 0; k < 40; k++) { await sleep(150); const v2 = await view(); if (v2 === v) { if (++stable >= 3) break; } else { v = v2; stable = 0; } }
    if (v !== last) {
      n++; const f = `frames/${String(n).padStart(5, '0')}.png`;
      await p.screenshot({ path: f });
      const m = v.match(/Season (\d+)/g); if (m) season = Math.max(season, ...m.map(x => +x.split(' ')[1]));
      log.write(JSON.stringify({ n, f, season, text: v }) + '\n'); last = v;
      if (season > SEASONS) break;
    }
    await p.keyboard.press('Enter');
  }
  log.end(); await b.close(); console.log('frames', n, 'season', season, 'secs', Math.round((Date.now() - t0) / 1000));
})().catch(e => { console.error('FAIL', e); process.exit(1); });
