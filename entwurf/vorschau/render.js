// Rendert Ansichten der Vorschau als PNG.
//   node render.js hero rueck dach automat solo      (Ausgabe nach ./bilder, anderer Ordner: OUT=... node render.js ...)
// Braucht: npm install (three, playwright) und die erzeugten Modelle in ./erzeugt (siehe ../README.adoc).
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');

const root = __dirname, out = process.env.OUT || path.join(root, 'bilder');
fs.mkdirSync(out, { recursive: true });
const types = { '.js': 'text/javascript', '.html': 'text/html; charset=utf-8', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  const file = path.join(root, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'text/plain' });
    res.end(data);
  });
}).listen(0);

(async () => {
  const port = server.address().port;
  // Software-Rendering, damit es auch ohne Grafikkarte laeuft
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1400, height: 1050 } });
  page.on('pageerror', e => console.error('Fehler in der Szene:', e.message));
  for (const name of process.argv.slice(2)) {
    const query = name === 'solo' ? 'solo=cab' : `v=${name}`;
    await page.goto(`http://localhost:${port}/scene.html?${query}`);
    await page.waitForFunction('window.done', null, { timeout: 300000 });
    await page.screenshot({ path: path.join(out, `${name}.png`) });
    console.log('gerendert:', name);
  }
  await browser.close(); server.close();
})();
