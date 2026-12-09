// Monte seu kit em 3D — Personal Gift's
// Tudo procedural (sem modelos externos). Carregado sob demanda quando a seção entra na tela.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

export const BOX_COLORS = [
  { id: 'navy',   name: 'Azul-marinho', hex: '#1E2A47' },
  { id: 'preto',  name: 'Preto',        hex: '#15130F' },
  { id: 'kraft',  name: 'Kraft',        hex: '#C8A67A' },
  { id: 'creme',  name: 'Creme',        hex: '#EFE6D6' },
  { id: 'verde',  name: 'Verde',        hex: '#1F3D33' },
  { id: 'bordo',  name: 'Bordô',        hex: '#5A1F2B' },
];
export const RIBBON_COLORS = [
  { id: 'dourado', name: 'Dourada',  hex: '#C9A24A', metal: true },
  { id: 'navy',    name: 'Marinho',  hex: '#243457' },
  { id: 'vermelho',name: 'Vermelha', hex: '#B3262E' },
  { id: 'verde',   name: 'Verde',    hex: '#1F5A3C' },
  { id: 'branco',  name: 'Branca',   hex: '#F3EEE4' },
];
export const ITEMS = [
  { id: 'espumante', name: 'Espumante' },
  { id: 'taca',      name: 'Taça' },
  { id: 'caneca',    name: 'Caneca' },
  { id: 'caderno',   name: 'Caderno' },
  { id: 'termica',   name: 'Garrafa térmica' },
  { id: 'vela',      name: 'Vela' },
  { id: 'chocolate', name: 'Chocolates' },
];

const BOX = { w: 0.34, h: 0.19, d: 0.34, wall: 0.006 };
const LID = { w: 0.352, h: 0.075, d: 0.352 };
const FILL_Y = 0.03;
const easeOut = t => 1 - Math.pow(1 - t, 3);
const easeIO = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

export function createKit(canvas, opts = {}) {
  const state = { box: 'navy', ribbon: 'dourado', items: [], name: '', lidClosed: false };
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const tmpV = new THREE.Vector3();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(renderer), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(34, 1, 0.01, 10);
  camera.position.set(0.75, 1.25, 1.1); // mais de cima: mostra o interior da caixa
  const controls = new OrbitControls(camera, canvas);
  controls.target.set(0.2, 0.07, 0);
  controls.enableDamping = true;
  controls.enablePan = false;
  controls.minDistance = 0.6; controls.maxDistance = 2.6;
  // enquadra caixa + tampa aberta (raio ~0.52) seja qual for a proporção do canvas
  function fitCamera() {
    const vf = THREE.MathUtils.degToRad(camera.fov), hf = 2 * Math.atan(Math.tan(vf / 2) * camera.aspect);
    const dist = 0.46 / Math.sin(Math.min(vf, hf) / 2);
    const dir = tmpV.copy(camera.position).sub(controls.target).normalize();
    camera.position.copy(controls.target).addScaledVector(dir, dist);
    controls.minDistance = dist * 0.55; controls.maxDistance = dist * 1.5;
  }
  controls.maxPolarAngle = Math.PI / 2 - 0.08;
  controls.autoRotate = true; controls.autoRotateSpeed = 0.8;
  let idleTimer = 0;
  controls.addEventListener('start', () => { controls.autoRotate = false; clearTimeout(idleTimer); });
  controls.addEventListener('end', () => { idleTimer = setTimeout(() => { controls.autoRotate = true; }, 4000); });

  const key = new THREE.DirectionalLight(0xfff1dc, 2.4);
  key.position.set(0.5, 1.1, 0.6);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = key.shadow.camera.bottom = -0.7;
  key.shadow.camera.right = key.shadow.camera.top = 0.7;
  key.shadow.bias = -0.0004; key.shadow.radius = 4;
  scene.add(key, new THREE.AmbientLight(0xffffff, 0.2));
  const fill = new THREE.DirectionalLight(0xdfe7ff, 0.5); fill.position.set(-0.8, 0.6, -0.4); scene.add(fill);

  const ground = new THREE.Mesh(new THREE.CircleGeometry(1.6, 64), new THREE.ShadowMaterial({ opacity: 0.42 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  // ---------- materiais
  const matBox = new THREE.MeshStandardMaterial({ color: BOX_COLORS[0].hex, roughness: 0.92, metalness: 0 });
  const matRibbon = new THREE.MeshStandardMaterial({ color: RIBBON_COLORS[0].hex, roughness: 0.3, metalness: 1 });
  const matPaper = new THREE.MeshStandardMaterial({ color: 0x1a1c26, roughness: 1 });
  const matGold = new THREE.MeshStandardMaterial({ color: 0xC9A24A, roughness: 0.3, metalness: 1 });
  const matSteel = new THREE.MeshStandardMaterial({ color: 0xcfcfd2, roughness: 0.28, metalness: 1 });
  const matGlass = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.04, metalness: 0, transmission: 0.95, thickness: 0.012, ior: 1.45, transparent: true, opacity: 1 });
  const matCream = new THREE.MeshStandardMaterial({ color: 0xF1EADB, roughness: 0.7 });
  const matWax = new THREE.MeshStandardMaterial({ color: 0xF4EBDD, roughness: 0.85 });
  const matBottle = new THREE.MeshPhysicalMaterial({ color: 0x0e2a1b, roughness: 0.22, metalness: 0, clearcoat: 0.8, clearcoatRoughness: 0.15 });
  const matChoco = new THREE.MeshStandardMaterial({ color: 0x3a2214, roughness: 0.85 });

  const shadowed = m => { m.castShadow = true; m.receiveShadow = true; return m; };
  const box = (w, h, d, mat) => shadowed(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat));

  // ---------- caixa base
  const base = new THREE.Group();
  const { w, h, d, wall } = BOX;
  base.add(box(w, wall, d, matBox).translateY(wall / 2));
  base.add(box(w, h, wall, matBox).translateY(h / 2).translateZ(d / 2 - wall / 2));
  base.add(box(w, h, wall, matBox).translateY(h / 2).translateZ(-d / 2 + wall / 2));
  base.add(box(wall, h, d, matBox).translateY(h / 2).translateX(w / 2 - wall / 2));
  base.add(box(wall, h, d, matBox).translateY(h / 2).translateX(-w / 2 + wall / 2));
  // papel picado (superfície ondulada)
  const pg = new THREE.PlaneGeometry(w - 2 * wall, d - 2 * wall, 36, 36);
  const pos = pg.attributes.position; for (let i = 0; i < pos.count; i++) pos.setZ(i, (Math.random() - 0.5) * 0.012);
  pg.computeVertexNormals();
  const paper = new THREE.Mesh(pg, matPaper); paper.rotation.x = -Math.PI / 2; paper.position.y = FILL_Y; paper.receiveShadow = true; base.add(paper);
  scene.add(base);

  // ---------- tampa (telescópica) com texto
  const lid = new THREE.Group();
  const lidTex = new THREE.CanvasTexture(document.createElement('canvas'));
  lidTex.colorSpace = THREE.SRGBColorSpace; lidTex.anisotropy = 8;
  const matLidTop = new THREE.MeshStandardMaterial({ map: lidTex, roughness: 0.92 });
  const matLidTopMR = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.92, metalness: 0 });
  const topMats = [matBox, matBox, matLidTop, matBox, matBox, matBox];
  const lidTop = shadowed(new THREE.Mesh(new THREE.BoxGeometry(LID.w, wall, LID.d), topMats)); lidTop.position.y = LID.h - wall / 2; lid.add(lidTop);
  lid.add(box(LID.w, LID.h, wall, matBox).translateY(LID.h / 2).translateZ(LID.d / 2 - wall / 2));
  lid.add(box(LID.w, LID.h, wall, matBox).translateY(LID.h / 2).translateZ(-LID.d / 2 + wall / 2));
  lid.add(box(wall, LID.h, LID.d, matBox).translateY(LID.h / 2).translateX(LID.w / 2 - wall / 2));
  lid.add(box(wall, LID.h, LID.d, matBox).translateY(LID.h / 2).translateX(-LID.w / 2 + wall / 2));
  // fita: faixa no topo + laterais + laço
  const RW = 0.024, RT = 0.0015, rx = -LID.w * 0.28;
  const ribbon = new THREE.Group();
  ribbon.add(box(RW, RT, LID.d + 0.002, matRibbon).translateY(LID.h + RT / 2).translateX(rx));
  ribbon.add(box(RW, LID.h, RT, matRibbon).translateY(LID.h / 2).translateX(rx).translateZ(LID.d / 2 + RT / 2));
  ribbon.add(box(RW, LID.h, RT, matRibbon).translateY(LID.h / 2).translateX(rx).translateZ(-LID.d / 2 - RT / 2));
  const bowZ = -LID.d * 0.22;
  const loopGeo = new THREE.SphereGeometry(1, 32, 20);
  for (const s of [-1, 1]) {
    const loop = shadowed(new THREE.Mesh(loopGeo, matRibbon));
    loop.scale.set(0.042, 0.011, 0.018); loop.rotation.z = 0.25 * s; loop.rotation.y = 0.2 * s;
    loop.position.set(rx + s * 0.038, LID.h + 0.013, bowZ); ribbon.add(loop);
  }
  const knot = box(0.024, 0.013, 0.017, matRibbon); knot.rotation.z = 0.1; knot.position.set(rx, LID.h + 0.008, bowZ); ribbon.add(knot);
  for (const a of [-0.18, 0.22]) {
    const tail = box(RW, RT, 0.12, matRibbon); tail.position.set(0, 0, 0.06); const g = new THREE.Group(); g.add(tail);
    g.rotation.y = a; g.position.set(rx, LID.h + RT * 1.5, bowZ + 0.004); ribbon.add(g);
  }
  lid.add(ribbon);
  scene.add(lid);

  // posições da tampa
  const LID_OPEN = { pos: new THREE.Vector3(0.46, 0.0, 0.04), rot: new THREE.Euler(0, -0.35, 0) };
  const LID_CLOSED = { pos: new THREE.Vector3(0, BOX.h - LID.h + 0.004, 0), rot: new THREE.Euler(0, 0, 0) };
  lid.position.copy(LID_OPEN.pos); lid.rotation.copy(LID_OPEN.rot);
  let lidAnim = null;

  function drawLid() {
    const c = lidTex.image; c.width = 1024; c.height = 1024;
    const ctx = c.getContext('2d');
    const bc = BOX_COLORS.find(b => b.id === state.box).hex;
    ctx.fillStyle = bc; ctx.fillRect(0, 0, 1024, 1024);
    // ruído leve de papel
    const img = ctx.getImageData(0, 0, 1024, 1024), dd = img.data;
    for (let i = 0; i < dd.length; i += 4) { const n = (Math.random() - 0.5) * 10; dd[i] += n; dd[i + 1] += n; dd[i + 2] += n; }
    ctx.putImageData(img, 0, 0);
    const name = (state.name || '').trim();
    const gold = bc === '#EFE6D6' || bc === '#C8A67A' ? '#8A6A1E' : '#D9B759';
    ctx.fillStyle = gold; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const cx = 640, cy = 512;
    if (name) {
      let size = 140; ctx.font = `500 ${size}px "Cormorant Garamond", Georgia, serif`;
      while (ctx.measureText(name).width > 560 && size > 48) { size -= 6; ctx.font = `500 ${size}px "Cormorant Garamond", Georgia, serif`; }
      ctx.fillText(name, cx, cy - 10);
      ctx.font = '500 30px Montserrat, Arial, sans-serif'; ctx.letterSpacing = '8px';
      ctx.fillText('PRESENTE CORPORATIVO', cx, cy + size * 0.55 + 10);
    } else {
      ctx.font = 'italic 400 54px "Cormorant Garamond", Georgia, serif'; ctx.globalAlpha = 0.55;
      ctx.fillText('sua marca aqui', cx, cy); ctx.globalAlpha = 1;
    }
    // filete
    ctx.strokeStyle = gold; ctx.lineWidth = 3; ctx.globalAlpha = 0.6;
    ctx.beginPath(); ctx.moveTo(cx - 170, cy + 150); ctx.lineTo(cx + 170, cy + 150); ctx.stroke(); ctx.globalAlpha = 1;
    lidTex.needsUpdate = true;
  }
  drawLid();

  // ---------- itens
  function lathe(profile, seg = 48) {
    const pts = profile.map(([r, y]) => new THREE.Vector2(r, y));
    return new THREE.LatheGeometry(pts, seg);
  }
  // deita um objeto construído em pé (altura H, raio R): passa a ficar ao longo de z, apoiado no fundo
  function lying(parts, H, R, s = 1) {
    const g = new THREE.Group(), lie = new THREE.Group();
    lie.rotation.x = Math.PI / 2; lie.position.set(0, R * s, -H * s / 2); lie.scale.setScalar(s);
    parts.forEach(m => lie.add(m)); g.add(lie); return g;
  }
  const builders = {
    espumante() {
      const s = 1; // deitada, tamanho cheio
      const body = shadowed(new THREE.Mesh(lathe([[0, 0], [0.036, 0], [0.042, 0.008], [0.044, 0.03], [0.044, 0.175], [0.04, 0.2], [0.03, 0.22], [0.019, 0.24], [0.016, 0.26], [0.016, 0.29], [0, 0.29]]), matBottle));
      const foil = shadowed(new THREE.Mesh(lathe([[0.0405, 0.2], [0.0305, 0.221], [0.0195, 0.241], [0.0165, 0.262], [0.0165, 0.283], [0.0185, 0.286], [0.0185, 0.292], [0, 0.292]]), matGold));
      const label = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.0447, 0.0447, 0.085, 48, 1, true, Math.PI * 0.55, Math.PI * 0.9), matCream)); label.position.y = 0.105;
      const band = new THREE.Mesh(new THREE.CylinderGeometry(0.0449, 0.0449, 0.012, 48, 1, true, Math.PI * 0.55, Math.PI * 0.9), matGold); band.position.y = 0.075;
      return lying([body, foil, label, band], 0.292, 0.044, s);
    },
    taca() {
      const m = shadowed(new THREE.Mesh(lathe([[0, 0], [0.03, 0], [0.03, 0.003], [0.012, 0.008], [0.0045, 0.012], [0.0045, 0.1], [0.0075, 0.108], [0.017, 0.12], [0.024, 0.15], [0.0245, 0.185], [0.022, 0.215], [0.0205, 0.225]], 64), matGlass));
      m.castShadow = false; const g = lying([m], 0.225, 0.0245); g.rotation.y = Math.PI; return g;
    },
    caneca() {
      const g = new THREE.Group();
      const body = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.034, 0.088, 48), matBox.clone())); body.material.color.set('#1E2A47'); body.position.y = 0.044;
      const inner = new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.03, 0.08, 48, 1, true), new THREE.MeshStandardMaterial({ color: 0x0b0d14, roughness: 0.6, side: THREE.BackSide })); inner.position.y = 0.049;
      const rim = new THREE.Mesh(new THREE.TorusGeometry(0.036, 0.0025, 12, 48), matGold); rim.rotation.x = Math.PI / 2; rim.position.y = 0.088;
      const handle = shadowed(new THREE.Mesh(new THREE.TorusGeometry(0.022, 0.0055, 14, 40, Math.PI), body.material)); handle.rotation.z = -Math.PI / 2; handle.position.set(0.038, 0.047, 0);
      const bottom = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.036, 0.003, 48), matGold); bottom.position.y = 0.0015;
      g.add(body, inner, rim, handle, bottom); g.rotation.y = -0.6; return g;
    },
    caderno() {
      const g = new THREE.Group();
      const cover = box(0.13, 0.02, 0.095, new THREE.MeshStandardMaterial({ color: 0x1b2440, roughness: 0.75 })); cover.position.y = 0.01;
      const pages = box(0.126, 0.015, 0.09, matCream); pages.position.set(0.003, 0.01, 0);
      const band = box(0.016, 0.0212, 0.0962, matGold); band.position.set(0.04, 0.0106, 0);
      const pen = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.12, 16), matGold)); pen.rotation.z = Math.PI / 2; pen.rotation.y = 0.2; pen.position.set(0, 0.025, 0.02);
      g.add(cover, pages, band, pen); g.rotation.y = 0.35; return g;
    },
    termica() {
      const body = shadowed(new THREE.Mesh(lathe([[0, 0], [0.03, 0], [0.032, 0.004], [0.032, 0.11], [0.028, 0.118], [0.022, 0.124], [0.022, 0.126]]), new THREE.MeshStandardMaterial({ color: 0x1E2A47, roughness: 0.35, metalness: 0.2 })));
      const cap = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.016, 32), matSteel)); cap.position.y = 0.134;
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.031, 0.002, 10, 48), matSteel); ring.rotation.x = Math.PI / 2; ring.position.y = 0.112;
      return lying([body, cap, ring], 0.142, 0.032);
    },
    vela() {
      const g = new THREE.Group();
      const glass = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.034, 0.065, 48, 1, true), matGlass)); glass.position.y = 0.0325; glass.castShadow = false;
      const bottom = new THREE.Mesh(new THREE.CylinderGeometry(0.034, 0.034, 0.003, 48), matGlass); bottom.position.y = 0.0015;
      const wax = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(0.033, 0.033, 0.052, 48), matWax)); wax.position.y = 0.028;
      const wick = new THREE.Mesh(new THREE.CylinderGeometry(0.0012, 0.0012, 0.012, 8), new THREE.MeshStandardMaterial({ color: 0x222 })); wick.position.y = 0.059;
      const label = new THREE.Mesh(new THREE.CylinderGeometry(0.0365, 0.0365, 0.022, 48, 1, true, Math.PI * 0.6, Math.PI * 0.8), matGold); label.position.y = 0.034;
      g.add(bottom, wax, wick, glass, label); return g;
    },
    chocolate() {
      const g = new THREE.Group();
      const b = box(0.115, 0.026, 0.075, matChoco); b.position.y = 0.013;
      const band = box(0.1162, 0.027, 0.02, matGold); band.position.set(0, 0.0135, 0);
      const seal = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.002, 32), matGold); seal.position.set(0, 0.027, 0);
      g.add(b, band, seal); g.rotation.y = -0.25; return g;
    },
  };
  // pegada real de cada item (medida uma vez) para a disposição em fileiras
  const FOOT = {};
  for (const id in builders) {
    const g = builders[id](); const bb = new THREE.Box3().setFromObject(g);
    const sz = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
    FOOT[id] = { w: sz.x, l: sz.z, cx: c.x, cz: c.z };
  }
  const INNER = BOX.w - 2 * BOX.wall - 0.014, GAP = 0.012;
  const itemGroup = new THREE.Group(); scene.add(itemGroup);
  const live = new Map(); // id -> {group, base, fit, t, target}
  function layoutItems() {
    // itens mais compridos primeiro; cada fileira corre ao longo de z e recebe o que couber
    const ids = [...state.items].sort((a, b) => FOOT[b].l - FOOT[a].l);
    const lanes = [];
    for (const id of ids) {
      const f = FOOT[id];
      let lane = lanes.find(L => L.used + GAP + f.l <= INNER);
      if (!lane) { lane = { items: [], used: -GAP, w: 0 }; lanes.push(lane); }
      const z0 = lane.used + GAP; lane.items.push({ id, z0, l: f.l }); lane.used = z0 + f.l; lane.w = Math.max(lane.w, f.w);
    }
    const totalW = lanes.reduce((t, L) => t + L.w, 0) + GAP * (lanes.length - 1);
    const k = Math.min(1, INNER / totalW); // só encolhe se realmente não couber
    let x = -totalW / 2;
    for (const L of lanes) {
      const cx = x + L.w / 2; x += L.w + GAP;
      for (const it of L.items) {
        const o = live.get(it.id); if (!o) continue; const f = FOOT[it.id];
        o.fit = k; o.target.set((cx - f.cx) * k, FILL_Y, (it.z0 + it.l / 2 - L.used / 2 - f.cz) * k);
      }
    }
  }
  function syncItems() {
    for (const [id, o] of live) if (!state.items.includes(id)) { o.dying = true; }
    for (const id of state.items) if (!live.has(id)) {
      const g = builders[id](); const base = g.scale.x; g.position.set(0, FILL_Y, 0); g.scale.setScalar(base * 0.001);
      itemGroup.add(g); live.set(id, { group: g, base, fit: 1, t: 0, target: new THREE.Vector3(0, FILL_Y, 0) });
    }
    layoutItems();
  }

  // ---------- partículas (celebração)
  const N = 140, pGeo = new THREE.BufferGeometry();
  const pPos = new Float32Array(N * 3), pVel = [];
  pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  const sparkles = new THREE.Points(pGeo, new THREE.PointsMaterial({ color: 0xE3C878, size: 0.012, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
  scene.add(sparkles); let sparkT = -1;
  function celebrate() {
    for (let i = 0; i < N; i++) {
      pPos[i * 3] = (Math.random() - 0.5) * 0.3; pPos[i * 3 + 1] = 0.2 + Math.random() * 0.05; pPos[i * 3 + 2] = (Math.random() - 0.5) * 0.3;
      pVel[i] = [(Math.random() - 0.5) * 0.25, 0.25 + Math.random() * 0.35, (Math.random() - 0.5) * 0.25];
    }
    pGeo.attributes.position.needsUpdate = true; sparkT = 0;
  }

  // ---------- API
  const api = {
    state,
    setBox(id) { state.box = id; matBox.color.set(BOX_COLORS.find(b => b.id === id).hex); drawLid(); },
    setRibbon(id) { const r = RIBBON_COLORS.find(x => x.id === id); state.ribbon = id; matRibbon.color.set(r.hex); matRibbon.metalness = r.metal ? 1 : 0; matRibbon.roughness = r.metal ? 0.3 : 0.55; matRibbon.needsUpdate = true; },
    toggleItem(id) {
      const i = state.items.indexOf(id);
      if (i >= 0) state.items.splice(i, 1); else { if (state.items.length >= 4) return false; state.items.push(id); }
      syncItems(); if (state.lidClosed) api.setLid(false); return true;
    },
    setName(n) { state.name = n; drawLid(); },
    setLid(closed) {
      if (state.lidClosed === closed) return; state.lidClosed = closed;
      lidAnim = { from: closed ? LID_OPEN : LID_CLOSED, to: closed ? LID_CLOSED : LID_OPEN, t: 0, dur: 1.3 };
      controls.autoRotate = true;
    },
    celebrate,
    reset() { state.items = []; state.name = ''; api.setBox('navy'); api.setRibbon('dourado'); syncItems(); api.setLid(false); },
    summary() {
      const b = state.box === 'preto' ? 'preta' : BOX_COLORS.find(x => x.id === state.box).name, r = RIBBON_COLORS.find(x => x.id === state.ribbon).name;
      const it = state.items.map(id => ITEMS.find(x => x.id === id).name).join(', ') || 'a definir';
      return `Caixa ${b.toLowerCase()}, fita ${r.toLowerCase()}, itens: ${it}` + (state.name ? `, nome na tampa: ${state.name}` : '');
    },
    dispose() { running = false; renderer.dispose(); },
  };

  // ---------- loop
  let running = true, last = performance.now();
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    if (canvas.width !== Math.floor(w * renderer.getPixelRatio()) || canvas.height !== Math.floor(h * renderer.getPixelRatio())) { renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); fitCamera(); }
  }
  function frame(now) {
    if (!running) return;
    requestAnimationFrame(frame);
    const dt = Math.min((now - last) / 1000, 0.05); last = now;
    resize();
    // itens: pop-in / pop-out e deslize para a posição
    for (const [id, o] of [...live]) {
      if (o.dying) { o.t -= dt * 3; if (o.t <= 0) { itemGroup.remove(o.group); live.delete(id); continue; } }
      else o.t = Math.min(1, o.t + dt * 2.2);
      const s = easeOut(Math.max(0.001, o.t)); const over = o.dying ? 1 : 1 + 0.06 * Math.sin(Math.min(o.t, 1) * Math.PI);
      o.group.scale.setScalar(o.base * o.fit * s * over);
      o.group.position.lerp(tmpV.copy(o.target), 1 - Math.pow(0.001, dt));
    }
    // tampa
    if (lidAnim) {
      lidAnim.t = Math.min(1, lidAnim.t + dt / lidAnim.dur); const k = easeIO(lidAnim.t);
      lid.position.lerpVectors(lidAnim.from.pos, lidAnim.to.pos, k);
      lid.position.y += Math.sin(k * Math.PI) * 0.22; // arco por cima
      lid.rotation.y = THREE.MathUtils.lerp(lidAnim.from.rot.y, lidAnim.to.rot.y, k);
      lid.rotation.x = Math.sin(k * Math.PI) * -0.25;
      if (lidAnim.t >= 1) { lidAnim = null; if (state.lidClosed && opts.onClosed) opts.onClosed(); }
    }
    // partículas
    if (sparkT >= 0) {
      sparkT += dt; const a = sparkT < 0.3 ? sparkT / 0.3 : Math.max(0, 1 - (sparkT - 0.3) / 1.6);
      sparkles.material.opacity = a;
      for (let i = 0; i < N; i++) { pPos[i * 3] += pVel[i][0] * dt; pPos[i * 3 + 1] += pVel[i][1] * dt; pPos[i * 3 + 2] += pVel[i][2] * dt; pVel[i][1] -= 0.35 * dt; }
      pGeo.attributes.position.needsUpdate = true; if (sparkT > 2) sparkT = -1;
    }
    controls.update();
    renderer.render(scene, camera);
  }
  requestAnimationFrame(frame);
  return api;
}
