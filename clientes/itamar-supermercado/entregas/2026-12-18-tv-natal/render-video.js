// Monta tv-natal.mp4 (1920x1080, 30 fps): extrai os quadros dos clipes do Magnific (clipes/*.mp4) e
// renderiza tv-natal.html quadro a quadro por cima.
// Uso: node render-video.js   ·   teste de um quadro: node render-video.js --quadro 12.3 saida.png
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
const AQUI = __dirname, URL = 'file://' + path.join(AQUI, 'tv-natal.html'), PARALELO = 4;

// 1. quadros dos clipes (30 fps); o Papai Noel vai reduzido para a área dele (700x1244)
const Q = path.join(AQUI, 'quadros');
for (const f of fs.readdirSync(path.join(AQUI, 'clipes')).filter(f => f.endsWith('.mp4'))) {
  const nome = f.replace('.mp4', ''), dir = path.join(Q, nome);
  if (fs.existsSync(dir)) continue;
  fs.mkdirSync(dir, { recursive: true });
  const vf = nome === 'papai-noel' ? 'fps=30,scale=700:1244' : 'fps=30';
  execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-i', path.join(AQUI, 'clipes', f), '-vf', vf, '-q:v', '2', path.join(dir, '%04d.jpg')]);
}

(async () => {
  const b = await chromium.launch();
  const nova = async () => { const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); await p.goto(URL); await p.evaluate(() => window.pronto); return p; };
  if (process.argv[2] === '--quadro') {
    const p = await nova(); await p.evaluate(t => window.setT(t), +process.argv[3]);
    await p.screenshot({ path: process.argv[4] }); await b.close(); return;
  }
  const p0 = await nova(); const DUR = await p0.evaluate(() => window.DUR); await p0.close();
  const TOTAL = Math.round(DUR * 30);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'tv-natal-'));
  await Promise.all([...Array(PARALELO)].map(async (_, w) => {
    const p = await nova();
    for (let n = w; n < TOTAL; n += PARALELO) {
      await p.evaluate(t => window.setT(t), n / 30);
      await p.screenshot({ path: path.join(tmp, String(n).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 95 });
    }
  }));
  await b.close();
  const saida = path.join(AQUI, 'tv-natal.mp4');
  execFileSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-framerate', '30', '-i', path.join(tmp, '%05d.jpg'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida]);
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log('Pronto:', saida, TOTAL, 'quadros,', DUR, 's');
})();
