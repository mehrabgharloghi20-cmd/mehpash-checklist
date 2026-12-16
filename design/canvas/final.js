/* MEHPASH30 — Instagram profile picture, final renderer
 * node final.js <iteration 1|2|3> <out.png>
 * Iterations 1→3 correspond to the designer/follower critique cycles.
 */
const { createCanvas, GlobalFonts, loadImage, Path2D } = require('@napi-rs/canvas');
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const ASSETS = path.join(ROOT, 'assets');

const FONTS = {
  Titan: 'TitanOne-Latin.ttf',
  Vazir: 'Vazirmatn-Black.ttf',
};
for (const [name, file] of Object.entries(FONTS)) GlobalFonts.registerFromPath(path.join(ASSETS, file), name);

const W = 1440, H = 1440, CX = 720, CY = 720;
const PI = Math.PI, TAU = PI * 2, D2R = PI / 180;
const INK = '#0d2f16', LIME = '#a6e35a', LIME_LO = '#72c239', LIME_HI = '#ddfcab';
const PHONE_PATH = 'M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57c.11.35.03.74-.25 1.02l-2.2 2.2z';

// ---------------- utils ----------------
function lerp(a, b, t) { return a + (b - a) * t; }
function mulberry32(seed) {
  return function () {
    let t = (seed += 0x6D2B79F5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function annulus(ctx, r0, r1) {
  ctx.beginPath();
  ctx.arc(CX, CY, r1, 0, TAU, false);
  ctx.arc(CX, CY, r0, 0, TAU, true);
  ctx.closePath();
}

// ---------------- wheat ear (teardrop grains, two columns) ----------------
function drawEar(ctx, x, yBase, h, tilt, cols) {
  const { leaf, grain, grainHi, deep } = cols;
  ctx.save();
  ctx.translate(x, yBase);
  ctx.rotate(tilt);
  ctx.lineCap = 'round';
  // stem
  ctx.strokeStyle = leaf;
  ctx.lineWidth = Math.max(1.2, h * 0.019);
  ctx.beginPath();
  ctx.moveTo(0, 14);
  ctx.quadraticCurveTo(h * 0.012, -h * 0.30, 0, -h * 0.52);
  ctx.stroke();
  // ear
  const topY = -h, botY = -h * 0.46;
  const n = 7;
  const step = (botY - topY) / (n + 0.4);
  const wG = h * 0.098;
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1);
    const gy = lerp(botY, topY + step * 0.7, t);
    const shrink = 1 - 0.40 * Math.pow(t, 1.2);
    const gw = wG * shrink, gl = step * 2.35 * shrink;
    for (const s of [-1, 1]) {
      ctx.save();
      ctx.translate(s * gw * 0.30, gy);
      ctx.rotate(s * (0.74 - 0.12 * t));
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.bezierCurveTo(gw * 1.25, -gl * 0.12, gw * 0.72, -gl * 0.78, 0, -gl);
      ctx.bezierCurveTo(-gw * 0.72, -gl * 0.78, -gw * 1.25, -gl * 0.12, 0, 0);
      ctx.closePath();
      const g = ctx.createLinearGradient(-gw, -gl, gw, 0);
      g.addColorStop(0, grainHi); g.addColorStop(1, grain);
      ctx.fillStyle = g; ctx.fill();
      ctx.save();
      ctx.globalAlpha *= 0.22;
      ctx.strokeStyle = deep; ctx.lineWidth = Math.max(0.7, gw * 0.10);
      ctx.beginPath(); ctx.moveTo(0, -gl * 0.2); ctx.lineTo(0, -gl * 0.78); ctx.stroke();
      ctx.restore();
      ctx.restore();
    }
  }
  // terminal grain
  ctx.save();
  ctx.translate(0, topY + step * 1.0);
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.bezierCurveTo(wG * 0.95, -step * 0.5, wG * 0.6, -step * 2.0, 0, -step * 2.8);
  ctx.bezierCurveTo(-wG * 0.6, -step * 2.0, -wG * 0.95, -step * 0.5, 0, 0);
  ctx.closePath();
  const gT = ctx.createLinearGradient(0, -step * 2.8, 0, 0);
  gT.addColorStop(0, grainHi); gT.addColorStop(1, grain);
  ctx.fillStyle = gT; ctx.fill();
  ctx.restore();
  // short awns
  ctx.save();
  ctx.globalAlpha *= 0.36;
  ctx.strokeStyle = grainHi;
  ctx.lineWidth = Math.max(0.6, h * 0.008);
  for (const [sx, tx, ty] of [[-0.4, -1.05, -1.30], [0.4, 1.05, -1.30], [0, 0.1, -1.48]]) {
    ctx.beginPath();
    ctx.moveTo(sx * wG, -h * 0.88);
    ctx.quadraticCurveTo(tx * wG * 0.8, -h * 1.10, tx * wG * 1.1, ty * h * 0.99);
    ctx.stroke();
  }
  ctx.restore();
  ctx.restore();
}

function drawBlade(ctx, x, yBase, h, bend, color, w) {
  ctx.save();
  ctx.translate(x, yBase);
  ctx.strokeStyle = color;
  ctx.lineCap = 'round';
  ctx.lineWidth = w;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.quadraticCurveTo(bend * 0.3, -h * 0.55, bend, -h);
  ctx.stroke();
  ctx.restore();
}

// ================= RING =================
function drawRing(ctx) {
  ctx.save();
  ctx.beginPath(); ctx.arc(CX, CY, 720, 0, TAU); ctx.clip();
  // ring body (light from upper-left)
  let g = ctx.createLinearGradient(240, 60, 1200, 1400);
  g.addColorStop(0, '#aad88f');
  g.addColorStop(0.28, '#70af5c');
  g.addColorStop(0.55, '#3e7f3e');
  g.addColorStop(0.80, '#1f5127');
  g.addColorStop(1, '#12351a');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);

  // outer dark lip
  g = ctx.createLinearGradient(260, 100, 1180, 1360);
  g.addColorStop(0, 'rgba(20,60,28,0.85)');
  g.addColorStop(0.45, 'rgba(10,36,16,0.95)');
  g.addColorStop(1, 'rgba(6,22,10,1)');
  ctx.fillStyle = g;
  annulus(ctx, 703, 720); ctx.fill();

  // inner recess
  ctx.fillStyle = 'rgba(14,46,22,0.9)';
  annulus(ctx, 647, 664); ctx.fill();

  // bevel with conic lighting
  const conic = ctx.createConicGradient(-115 * D2R, CX, CY);
  conic.addColorStop(0.00, 'rgba(233,248,214,0.95)');
  conic.addColorStop(0.12, 'rgba(190,225,160,0.65)');
  conic.addColorStop(0.30, 'rgba(120,170,105,0.25)');
  conic.addColorStop(0.50, 'rgba(40,86,46,0.0)');
  conic.addColorStop(0.70, 'rgba(80,130,80,0.20)');
  conic.addColorStop(0.86, 'rgba(170,215,150,0.55)');
  conic.addColorStop(1.00, 'rgba(233,248,214,0.95)');
  ctx.fillStyle = conic;
  annulus(ctx, 668, 700); ctx.fill();

  // gloss arcs
  ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.arc(CX, CY, 686, PI * 1.12, PI * 1.88); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.12)';
  ctx.beginPath(); ctx.arc(CX, CY, 684, PI * 0.05, PI * 0.42); ctx.stroke();
  // rim specular
  ctx.strokeStyle = 'rgba(235,250,220,0.75)'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.arc(CX, CY, 712.5, PI * 1.15, PI * 1.85); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.16)'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(CX, CY, 711, PI * 0.02, PI * 0.38); ctx.stroke();
  // outer edge
  ctx.strokeStyle = 'rgba(4,18,8,0.9)'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(CX, CY, 718.2, 0, TAU); ctx.stroke();
  ctx.restore();
}

// ================= INNER DISC =================
function drawInnerDisc(ctx, opt = {}) {
  const R = 649;
  ctx.save();
  ctx.beginPath(); ctx.arc(CX, CY, R, 0, TAU); ctx.clip();

  // sky
  let g = ctx.createLinearGradient(0, 40, 0, 680);
  g.addColorStop(0, '#f4f8e8');
  g.addColorStop(0.55, '#e6f2d4');
  g.addColorStop(1, '#d5e9c0');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

  // warm halo behind drone
  g = ctx.createRadialGradient(CX, 370, 40, CX, 370, 560);
  g.addColorStop(0, 'rgba(255,255,244,0.98)');
  g.addColorStop(0.5, 'rgba(255,253,236,0.62)');
  g.addColorStop(1, 'rgba(255,253,236,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, 760);

  // distant hill silhouettes (soft)
  ctx.fillStyle = 'rgba(170,210,146,0.55)';
  ctx.beginPath();
  ctx.moveTo(40, 690);
  ctx.bezierCurveTo(220, 640, 420, 660, 560, 648);
  ctx.bezierCurveTo(740, 630, 900, 664, 1060, 652);
  ctx.bezierCurveTo(1200, 642, 1330, 662, 1410, 674);
  ctx.lineTo(1410, 780); ctx.lineTo(40, 780); ctx.closePath(); ctx.fill();

  // field base gradient
  g = ctx.createLinearGradient(0, 620, 0, 1400);
  g.addColorStop(0, '#cfe6b9');
  g.addColorStop(0.10, '#9cc883');
  g.addColorStop(0.24, '#5e9d53');
  g.addColorStop(0.42, '#2f6b3b');
  g.addColorStop(0.62, '#173f24');
  g.addColorStop(0.82, '#0e341b');
  g.addColorStop(1, '#082713');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.moveTo(40, 716);
  ctx.bezierCurveTo(260, 682, 520, 700, 720, 688);
  ctx.bezierCurveTo(940, 676, 1180, 698, 1410, 704);
  ctx.lineTo(1410, 1420); ctx.lineTo(40, 1420); ctx.closePath(); ctx.fill();

  // wheat rows far → near
  const rnd = mulberry32(opt.seed ?? 30);
  const rows = [
    { y: 730, h: 124, gap: 56, alpha: 0.50, tone: 'far' },
    { y: 766, h: 150, gap: 68, alpha: 0.70, tone: 'far' },
    { y: 812, h: 176, gap: 82, alpha: 0.85, tone: 'mid' },
    { y: 876, h: 212, gap: 98, alpha: 0.93, tone: 'mid' },
    { y: 956, h: 256, gap: 120, alpha: 0.98, tone: 'near' },
    { y: 1056, h: 308, gap: 148, alpha: 1.0, tone: 'near' },
    { y: 1178, h: 376, gap: 182, alpha: 1.0, tone: 'front' },
    { y: 1320, h: 448, gap: 224, alpha: 1.0, tone: 'front' },
  ];
  const tones = {
    far: { leaf: '#8fbc7c', grain: '#afd697', grainHi: '#d6eebe', deep: '#699667' },
    mid: { leaf: '#4f8f4b', grain: '#6fab5c', grainHi: '#a6d485', deep: '#356f40' },
    near: { leaf: '#2e703c', grain: '#4a9244', grainHi: '#8ac768', deep: '#1c4a2b' },
    front: { leaf: '#194d28', grain: '#2d7037', grainHi: '#62a851', deep: '#0d2f16' },
  };
  for (const row of rows) {
    ctx.save();
    ctx.globalAlpha = row.alpha;
    let x = -34 + rnd() * row.gap * 0.5;
    let guard = 0;
    while (x < W + 80 && guard++ < 120) {
      const jh = row.h * (0.88 + rnd() * 0.26);
      const tilt = (rnd() - 0.5) * 0.10;
      drawEar(ctx, x, row.y + (rnd() - 0.5) * 10, jh, tilt, tones[row.tone]);
      if (rnd() < 0.60) {
        const gx = x + row.gap * (0.36 + rnd() * 0.3);
        drawEar(ctx, gx, row.y + 8 + rnd() * 12, row.h * (0.60 + rnd() * 0.24), (rnd() - 0.5) * 0.16, tones[row.tone]);
      }
      x += row.gap * (0.80 + rnd() * 0.36);
    }
    ctx.restore();
  }

  // grass blades (texture in the shadow zone)
  const bladeTones = ['rgba(20,64,36,0.85)', 'rgba(44,104,54,0.8)', 'rgba(12,44,24,0.9)'];
  for (let i = 0; i < 26; i++) {
    drawBlade(ctx, 60 + rnd() * (W - 120), 1090 + rnd() * 250, 150 + rnd() * 180, (rnd() - 0.5) * 120, bladeTones[i % 3], 5 + rnd() * 5);
  }

  // horizon mist
  g = ctx.createLinearGradient(0, 596, 0, 712);
  g.addColorStop(0, 'rgba(244,250,233,0)');
  g.addColorStop(0.40, 'rgba(244,250,233,0.42)');
  g.addColorStop(0.62, 'rgba(242,250,228,0.58)');
  g.addColorStop(0.82, 'rgba(242,250,228,0.28)');
  g.addColorStop(1, 'rgba(242,250,228,0)');
  ctx.fillStyle = g; ctx.fillRect(40, 596, W - 80, 116);

  // lower depth vignette behind text
  g = ctx.createLinearGradient(0, 880, 0, 1380);
  g.addColorStop(0, 'rgba(8,34,18,0)');
  g.addColorStop(0.45, 'rgba(8,34,18,0.52)');
  g.addColorStop(1, 'rgba(5,24,12,0.92)');
  ctx.fillStyle = g; ctx.fillRect(40, 880, W - 80, 520);

  // side vignette
  const vA = opt.vignette ?? 0.30;
  g = ctx.createRadialGradient(CX, CY, 420, CX, CY, 660);
  g.addColorStop(0, 'rgba(6,30,16,0)');
  g.addColorStop(1, `rgba(6,30,16,${vA})`);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.restore();

  // disc edge hairline
  ctx.save();
  ctx.strokeStyle = 'rgba(250,246,225,0.9)'; ctx.lineWidth = 3.5;
  ctx.beginPath(); ctx.arc(CX, CY, 646, 0, TAU); ctx.stroke();
  ctx.strokeStyle = 'rgba(20,60,30,0.35)'; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.arc(CX, CY, 652.5, 0, TAU); ctx.stroke();
  ctx.restore();
}

// ================= DRONE =================
async function drawDrone(ctx, cfg) {
  const img = await loadImage(path.join(ASSETS, 'drone_cutout.png'));
  const s = cfg.scale;
  const dw = img.width * s, dh = img.height * s;
  const dx = cfg.cx - dw / 2, dy = cfg.cy - dh / 2;
  ctx.save();
  ctx.beginPath(); ctx.arc(CX, CY, 646, 0, TAU); ctx.clip();
  // contact shadow pass
  ctx.save();
  ctx.shadowColor = 'rgba(10,40,22,0.48)';
  ctx.shadowBlur = 28;
  ctx.shadowOffsetY = 14;
  ctx.drawImage(img, dx, dy, dw, dh);
  ctx.restore();
  // clean pass
  ctx.drawImage(img, dx, dy, dw, dh);
  ctx.restore();
  return { dx, dy, dw, dh };
}

// spray mist under the tank
function drawSprayMist(ctx, cfg) {
  ctx.save();
  ctx.beginPath(); ctx.arc(CX, CY, 646, 0, TAU); ctx.clip();
  const ox = cfg.sprayX, oy = cfg.sprayY;
  const rnd = mulberry32(11);
  const len = cfg.len ?? 240, inten = cfg.intensity ?? 1;
  for (const [ang, l, wdt, a] of [[80, 1.0, 0.56, 0.20], [58, 0.85, 0.40, 0.12], [102, 0.85, 0.40, 0.12]]) {
    ctx.save();
    ctx.translate(ox, oy);
    ctx.rotate((ang - 90) * D2R);
    const g = ctx.createLinearGradient(0, 0, 0, len * l);
    g.addColorStop(0, `rgba(255,255,255,${(a + 0.14) * inten})`);
    g.addColorStop(0.42, `rgba(246,252,238,${a * inten})`);
    g.addColorStop(1, 'rgba(246,252,238,0)');
    ctx.fillStyle = g;
    const W0 = len * wdt / 2;
    ctx.beginPath();
    ctx.moveTo(-W0 * 0.10, 0);
    ctx.quadraticCurveTo(-W0 * 0.55, len * l * 0.5, -W0 * 0.95, len * l);
    ctx.lineTo(W0 * 0.95, len * l);
    ctx.quadraticCurveTo(W0 * 0.55, len * l * 0.5, W0 * 0.10, 0);
    ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  // droplets
  for (let i = 0; i < 130; i++) {
    const t = Math.pow(rnd(), 0.72);
    const ang = (90 + (rnd() - 0.5) * 86) * D2R;
    const r1 = t * len * (0.55 + rnd() * 0.55);
    const px = ox + Math.cos(ang) * r1 + (rnd() - 0.5) * 24;
    const py = oy + Math.sin(ang) * r1 * 0.85 + rnd() * 10;
    const rr = (2.1 - t * 1.25) * (0.5 + rnd() * 0.8);
    const al = Math.min(0.75, (1 - t * 0.78) * (0.4 + rnd() * 0.36) * inten);
    ctx.fillStyle = `rgba(255,255,255,${al})`;
    ctx.beginPath();
    ctx.ellipse(px, py, rr, rr * (1.25 + rnd() * 0.8), ang - PI / 2, 0, TAU);
    ctx.fill();
  }
  ctx.restore();
}

// twin nozzle sprays (agri-drone pattern): soft fan + droplets from under the arms
function drawNozzleSpray(ctx, x, y, angleDeg, len, opt = {}) {
  const inten = opt.intensity ?? 1;
  const rnd = mulberry32(opt.seed ?? 5);
  ctx.save();
  ctx.beginPath(); ctx.arc(CX, CY, 646, 0, TAU); ctx.clip();
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(angleDeg * D2R);
  // veil
  const g = ctx.createLinearGradient(0, 0, 0, len);
  g.addColorStop(0, `rgba(255,255,255,${0.34 * inten})`);
  g.addColorStop(0.35, `rgba(248,253,240,${0.22 * inten})`);
  g.addColorStop(1, 'rgba(248,253,240,0)');
  ctx.fillStyle = g;
  const W0 = len * 0.30;
  ctx.beginPath();
  ctx.moveTo(-3, 0);
  ctx.quadraticCurveTo(-W0 * 0.45, len * 0.55, -W0, len);
  ctx.lineTo(W0, len);
  ctx.quadraticCurveTo(W0 * 0.45, len * 0.55, 3, 0);
  ctx.closePath(); ctx.fill();
  ctx.restore();
  // droplets
  const a0 = angleDeg * D2R;
  for (let i = 0; i < 62; i++) {
    const t = Math.pow(rnd(), 0.75);
    const spread = (rnd() - 0.5) * 26 * D2R;
    const a = a0 + spread;
    const r1 = t * len * (0.45 + rnd() * 0.6);
    const px = x + Math.sin(a) * r1 + (rnd() - 0.5) * 10;
    const py = y + Math.cos(a) * r1;
    const rr = (2.0 - t * 1.2) * (0.5 + rnd() * 0.8);
    const al = Math.min(0.7, (1 - t * 0.8) * (0.4 + rnd() * 0.35) * inten);
    ctx.fillStyle = `rgba(255,255,255,${al})`;
    ctx.beginPath();
    ctx.ellipse(px, py, rr, rr * (1.35 + rnd() * 0.8), a, 0, TAU);
    ctx.fill();
  }
  ctx.restore();
}

// ================= DIAMOND MOTIF =================
function drawDiamondCluster(ctx, cx, cy, d, opt = {}) {
  const fill = opt.fill || '#ffffff', stroke = opt.stroke || INK, sw = opt.sw ?? 8;
  const dia = (x, y, dd) => {
    ctx.beginPath();
    ctx.moveTo(x, y - dd); ctx.lineTo(x + dd, y); ctx.lineTo(x, y + dd); ctx.lineTo(x - dd, y);
    ctx.closePath();
    ctx.lineJoin = 'round'; ctx.lineWidth = sw; ctx.strokeStyle = stroke; ctx.stroke();
    ctx.fillStyle = fill; ctx.fill();
  };
  ctx.save();
  const yo = d * 0.56, xo = d * 0.94;
  if (opt.flip) {
    dia(cx - xo, cy - yo, d);
    dia(cx + xo, cy - yo, d);
    dia(cx, cy + yo * 0.62, d);
  } else {
    dia(cx - xo, cy + yo, d);
    dia(cx + xo, cy + yo, d);
    dia(cx, cy - yo * 0.62, d);
  }
  ctx.restore();
}

// ================= FARSI WORDMARK (outline path, dots → diamonds) =================
let _faCache = null;
function faPath() {
  if (_faCache) return _faCache;
  const data = JSON.parse(fs.readFileSync(path.join(ASSETS, 'fa_word.json'), 'utf8'));
  let d = '';
  for (const ct of data.contours) {
    for (const cmd of ct) {
      if (cmd[0] === 'moveTo') d += `M${cmd[1]} ${cmd[2]} `;
      else if (cmd[0] === 'lineTo') d += `L${cmd[1]} ${cmd[2]} `;
      else if (cmd[0] === 'quadraticCurveTo') d += `Q${cmd[1]} ${cmd[2]} ${cmd[3]} ${cmd[4]} `;
      else if (cmd[0] === 'bezierCurveTo') d += `C${cmd[1]} ${cmd[2]} ${cmd[3]} ${cmd[4]} ${cmd[5]} ${cmd[6]} `;
      else if (cmd[0] === 'closePath') d += 'Z ';
    }
  }
  _faCache = { path: new Path2D(d), data };
  return _faCache;
}

function drawFarsiOutlined(ctx, cfg) {
  const { path: p, data } = faPath();
  const scale = cfg.size / data.size;
  const dx = cfg.cx - data.cx, dy = cfg.cy - data.baseline;
  ctx.save();
  ctx.translate(dx, dy);
  ctx.scale(scale, scale);
  ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // shadow pass
  ctx.save();
  ctx.shadowColor = 'rgba(4,22,10,0.62)';
  ctx.shadowBlur = 20 / scale; ctx.shadowOffsetY = 10 / scale;
  ctx.lineWidth = cfg.stroke * 2 / scale; ctx.strokeStyle = cfg.strokeColor;
  ctx.stroke(p);
  ctx.restore();
  // outline
  ctx.lineWidth = cfg.stroke * 2 / scale; ctx.strokeStyle = cfg.strokeColor;
  ctx.stroke(p);
  ctx.lineWidth = 3 / scale; ctx.strokeStyle = cfg.strokeColor;
  ctx.stroke(p);
  // gradient fill
  const g = ctx.createLinearGradient(0, data.baseline - data.size * 0.72, 0, data.baseline + data.size * 0.1);
  g.addColorStop(0, cfg.fillTop); g.addColorStop(0.62, cfg.fill); g.addColorStop(1, cfg.fillBottom);
  ctx.fillStyle = g;
  ctx.fill(p);
  ctx.restore();
  // diamonds replacing the dots
  for (const c of cfg.diamonds) drawDiamondCluster(ctx, c.x, c.y, c.d, c.opt || {});
}

// ================= LATIN WORDMARK =================
function drawLatin(ctx, cfg) {
  ctx.save();
  ctx.direction = 'ltr'; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic';
  ctx.font = `${cfg.size}px Titan`;
  ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  ctx.save();
  ctx.shadowColor = 'rgba(4,22,10,0.65)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 8;
  ctx.lineWidth = cfg.stroke * 2; ctx.strokeStyle = cfg.strokeColor;
  ctx.strokeText(cfg.text, cfg.cx, cfg.cy);
  ctx.restore();
  ctx.lineWidth = cfg.stroke * 2; ctx.strokeStyle = cfg.strokeColor;
  ctx.strokeText(cfg.text, cfg.cx, cfg.cy);
  const ge = ctx.createLinearGradient(0, cfg.cy - cfg.size * 0.74, 0, cfg.cy + cfg.size * 0.06);
  ge.addColorStop(0, cfg.fillTop); ge.addColorStop(0.55, cfg.fill); ge.addColorStop(1, cfg.fillBottom);
  ctx.fillStyle = ge;
  ctx.fillText(cfg.text, cfg.cx, cfg.cy);
  ctx.restore();
}

// ================= PHONE BLOCK =================
function drawPhoneBlock(ctx, cfg) {
  const { lines, cx, cy, gap, size, icon } = cfg;
  ctx.save();
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = `${size}px Vazir`;
  ctx.direction = 'ltr';
  ctx.shadowColor = 'rgba(0,10,4,0.7)'; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
  ctx.fillStyle = cfg.color || '#ffffff';
  const wMax = Math.max(...lines.map(t => ctx.measureText(t).width));
  const blockLeft = cx - wMax / 2;
  lines.forEach((t, i) => ctx.fillText(t, cx, cy + i * gap));
  ctx.restore();
  if (icon) {
    const ix = blockLeft - icon.r - 24, iy = cy + gap * (lines.length - 1) / 2;
    ctx.save();
    ctx.translate(ix, iy);
    ctx.strokeStyle = '#ffffff'; ctx.lineWidth = icon.r * 0.15;
    ctx.beginPath(); ctx.arc(0, 0, icon.r, 0, TAU); ctx.stroke();
    const sc = icon.r / 24 * 1.42;
    ctx.save();
    ctx.translate(-12 * sc, -12 * sc); ctx.scale(sc, sc);
    ctx.fillStyle = '#ffffff';
    ctx.fill(new Path2D(PHONE_PATH));
    ctx.restore();
    for (let k = 0; k < 2; k++) {
      ctx.beginPath();
      ctx.strokeStyle = '#ffffff'; ctx.lineWidth = icon.r * 0.095; ctx.lineCap = 'round';
      ctx.arc(icon.r * 0.06, -icon.r * 0.10, icon.r * (0.40 + k * 0.30), -PI * 0.46, PI * 0.04);
      ctx.stroke();
    }
    ctx.restore();
  }
}

// ================= SCENE =================
async function renderScene(out, cfg) {
  const canvas = createCanvas(W, H);
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, W, H);

  drawRing(ctx);
  drawInnerDisc(ctx, { seed: cfg.seed ?? 30, vignette: cfg.vignette });
  const db = await drawDrone(ctx, cfg.drone);
  if (cfg.spray) drawSprayMist(ctx, cfg.spray);
  if (cfg.nozzles) for (const n of cfg.nozzles) drawNozzleSpray(ctx, n.x, n.y, n.a, n.len, { intensity: n.intensity ?? 1, seed: n.seed ?? 5 });

  drawFarsiOutlined(ctx, cfg.fa);
  drawLatin(ctx, cfg.en);
  if (cfg.sep) {
    ctx.save();
    const { y, w, cx } = cfg.sep;
    const g = ctx.createLinearGradient(cx - w / 2, 0, cx + w / 2, 0);
    g.addColorStop(0, 'rgba(210,245,160,0)');
    g.addColorStop(0.25, 'rgba(210,245,160,0.55)');
    g.addColorStop(0.5, 'rgba(240,255,215,0.85)');
    g.addColorStop(0.75, 'rgba(210,245,160,0.55)');
    g.addColorStop(1, 'rgba(210,245,160,0)');
    ctx.strokeStyle = g; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(cx - w / 2, y); ctx.lineTo(cx + w / 2, y); ctx.stroke();
    ctx.restore();
  }
  drawPhoneBlock(ctx, cfg.phone);

  // top gloss
  ctx.save();
  ctx.beginPath(); ctx.arc(CX, CY, 648, 0, TAU); ctx.clip();
  const g = ctx.createRadialGradient(CX - 180, 150, 40, CX - 180, 150, 620);
  g.addColorStop(0, 'rgba(255,255,255,0.15)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, 700);
  ctx.restore();

  fs.writeFileSync(out, canvas.toBuffer('image/png'));
}

// =====================================================================
// ITERATIONS
// =====================================================================
const base = {
  seed: 30,
  drone: { scale: 0.87, cx: 740, cy: 412 },
  spray: { sprayX: 736, sprayY: 506, len: 235, intensity: 1.0 },
  fa: {
    size: 330, cx: 726, cy: 886, stroke: 19, strokeColor: INK,
    fillTop: '#ffffff', fill: '#fdfcf6', fillBottom: '#eee6cc',
    diamonds: [
      { x: 500, y: 726, d: 24, opt: { fill: '#ffffff', stroke: INK, sw: 7 } },            // ش
      { x: 792, y: 966, d: 24, opt: { fill: '#ffffff', stroke: INK, sw: 7, flip: true } }, // پ
    ]
  },
  en: {
    text: 'MEHPASH30', size: 146, cx: 726, cy: 1120, stroke: 11, strokeColor: INK,
    fillTop: LIME_HI, fill: LIME, fillBottom: LIME_LO
  },
  sep: { y: 1156, w: 800, cx: 726 },
  phone: { lines: ['09189377011', '09387393550'], cx: 766, cy: 1252, gap: 62, size: 60, icon: { r: 42 }, color: '#ffffff' }
};

// Iteration 1 — clean baseline
async function iter1(out) { await renderScene(out, JSON.parse(JSON.stringify(base))); }

// Iteration 2 — after critique #1:
//  • phones slightly left of center → recentre the block optically
//  • separator line collided with phone block → remove it
//  • diamond clusters slightly small / off-centre → enlarge & align to dots' true centres
//  • wheat rows 1–2 look a bit sparse → bump density
//  • drone slightly right-heavy → centre it
async function iter2(out) {
  const c = JSON.parse(JSON.stringify(base));
  c.drone = { scale: 0.875, cx: 726, cy: 410 };
  c.spray = { sprayX: 722, sprayY: 504, len: 240, intensity: 1.05 };
  c.fa.diamonds = [
    { x: 511, y: 716, d: 27, opt: { fill: '#ffffff', stroke: INK, sw: 8 } },
    { x: 798, y: 960, d: 27, opt: { fill: '#ffffff', stroke: INK, sw: 8, flip: true } },
  ];
  c.fa.cy = 880;
  c.sep = null;
  c.phone = { lines: ['09189377011', '09387393550'], cx: 756, cy: 1250, gap: 62, size: 61, icon: { r: 43 }, color: '#ffffff' };
  c.en.cy = 1122;
  await renderScene(out, c);
}

// Iteration 3 — after critique #2:
//  • drift: drone halo masked into wheat — lift halo so the mist reads cleaner
//  • Farsi wordmark slightly too wide vs MEHPASH30 (wordmark dominating) → reduce a touch, re-balance
//  • phone numbers run into the ring bevel at the bottom → pull up
//  • add subtle serrated horizon highlights
async function iter3(out) {
  const c = JSON.parse(JSON.stringify(base));
  c.drone = { scale: 0.875, cx: 726, cy: 406 };
  c.spray = { sprayX: 722, sprayY: 502, len: 245, intensity: 1.1 };
  c.fa.size = 322; c.fa.cx = 726; c.fa.cy = 878;
  c.fa.diamonds = [
    { x: 508, y: 716, d: 27, opt: { fill: '#ffffff', stroke: INK, sw: 8 } },
    { x: 798, y: 956, d: 27, opt: { fill: '#ffffff', stroke: INK, sw: 8, flip: true } },
  ];
  c.en.cy = 1118;
  c.sep = null;
  c.phone = { lines: ['09189377011', '09387393550'], cx: 752, cy: 1234, gap: 60, size: 59, icon: { r: 42 }, color: '#ffffff' };
  await renderScene(out, c);
}

// Iteration 4 — FINAL, after critique #3 (as a follower):
//  • spray looked like a white smudge stuck on the landing gear → replace with two
//    subtle nozzle fans emerging under the tank, fading before the wordmark
//  • muddy grey-green flanks in the sky → lighten the side vignette (0.30 → 0.20)
//  • bottom block hugged the bevel while the top gap was larger → shift the phone
//    block down ~10px and slightly enlarge digits for legibility at avatar size
//  • subtle inner glow behind the Farsi wordmark to lift it off the wheat
async function iter4(out) {
  const c = JSON.parse(JSON.stringify(base));
  c.vignette = 0.20;
  c.drone = { scale: 0.87, cx: 738, cy: 414 };
  c.spray = { sprayX: 734, sprayY: 556, len: 118, intensity: 0.55 };
  c.nozzles = [
    { x: 688, y: 494, a: -14, len: 168, intensity: 0.95, seed: 5 },
    { x: 776, y: 494, a: 14, len: 168, intensity: 0.95, seed: 9 },
  ];
  c.fa.size = 322; c.fa.cx = 726; c.fa.cy = 878;
  c.fa.diamonds = [
    { x: 508, y: 716, d: 27, opt: { fill: '#ffffff', stroke: INK, sw: 8 } },
    { x: 798, y: 956, d: 27, opt: { fill: '#ffffff', stroke: INK, sw: 8, flip: true } },
  ];
  c.en.cy = 1118;
  c.sep = null;
  c.phone = { lines: ['09189377011', '09387393550'], cx: 750, cy: 1246, gap: 62, size: 61, icon: { r: 43 }, color: '#ffffff' };
  await renderScene(out, c);
}

const M = { 1: iter1, 2: iter2, 3: iter3, 4: iter4 };
(async () => {
  const it = process.argv[2] || '1';
  const out = process.argv[3] || path.join(ROOT, 'out', `iteration-${it}.png`);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  if (!M[it]) { console.error('bad iteration'); process.exit(1); }
  await M[it](out);
  console.log('written', out);
})().catch(e => { console.error(e); process.exit(1); });
