// Headless render: start the Motion Canvas editor with Vite and press its Render button.
import {createRequire} from 'module';
import {spawn} from 'child_process';
const require = createRequire(import.meta.url);
const {chromium} = require('playwright');
const vite = spawn('../node_modules/.bin/vite', ['--port', '9000', '--strictPort'], {stdio: 'ignore', detached: true});
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
await sleep(4000);
const browser = await chromium.launch({args: ['--no-sandbox']});
const page = await browser.newPage({viewport: {width: 1600, height: 1000}});
page.on('pageerror', (e) => console.log('pageerror', e.message));
page.on('console', (m) => ['error', 'warning'].includes(m.type()) && console.log(m.type(), m.text().slice(0, 300)));
await page.goto('http://localhost:9000/', {waitUntil: 'networkidle'});
await page.evaluate(() => document.fonts.load('100px "Bebas Neue"'));
await sleep(2500);
await page.evaluate(() => document.getElementById('render').click());
const fs = require('fs');
let last = -1, same = 0;
for (let i = 0; i < 300; i++) {
  await sleep(2000);
  const size = fs.existsSync('output/project.mp4') ? fs.statSync('output/project.mp4').size : -1;
  same = size > 0 && size === last ? same + 1 : 0;
  last = size;
  if (same >= 5) break;
}
console.log('bytes', last);
await page.screenshot({path: '/tmp/claude-0/s/695247859695/scratchpad/mc_ui.png'});
await browser.close();
process.kill(-vite.pid);
