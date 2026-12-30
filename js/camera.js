// Câmera que desce sozinha: de longe olha o mapa de cima; perto do chão inclina, e o relevo se ergue.
import { alto, altJa, merc, geo } from './oficina.js';
const liso = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, lim = (v, a, b) => Math.min(b, Math.max(a, v));
export const CHAO = 9.04, TROCA = 9.26;                    // começa a trocar o desenho pelo chão; daqui em diante, relevo
export const ajuste = { auto: true, giro: 0, desvio: 0 };
export const inclinacao = z => 55 * liso(9.06, 10.3, z) + 6 * liso(10.35, 12.2, z);
export const exagero = z => ajuste.auto ? liso(9.26, 10.1, z) * (2.05 - .55 * liso(10.2, 12.4, z)) : 0;
export const peso = z => ajuste.auto ? liso(9.02, 9.6, z) : 0;
export const nascer = z => ajuste.auto ? liso(9.09, 9.32, z) : 0;       // quanto da cena 3D já apareceu
const TETO = 75;

export function montarCamera(mapa, { aoTrocar }) {
  let ref = null, ub = 0, up = 0;
  const pitch = z => !ajuste.auto ? 0 : lim(inclinacao(z) + ajuste.desvio * peso(z), 0, 8 + (TETO - 8) * peso(z));
  const nivel = c => { const [X, Y] = merc([c.lng, c.lat]); return alto(X, Y); };
  mapa.setCenterClampedToGround(false); mapa._elevateCameraIfInsideTerrain = () => ({});
  mapa.transformCameraUpdate = t => {
    if (mapa._requestedCameraState !== ref) { ref = mapa._requestedCameraState; ub = mapa.transform.bearing; up = mapa.transform.pitch; }
    const z = t.zoom, w = peso(z); if (!ajuste.auto) { ajuste.giro = ajuste.desvio = 0; ub = t.bearing; up = t.pitch; return { pitch: 0, bearing: 0, elevation: 0 }; }
    let db = t.bearing - ub; db = ((db + 540) % 360) - 180; if (w > .25) { ajuste.giro += db / w; ajuste.desvio = lim(ajuste.desvio + t.pitch - up, -inclinacao(z), TETO - inclinacao(z)); } ub = t.bearing; up = t.pitch;
    if (w === 0) ajuste.giro = ajuste.desvio = 0;
    return { pitch: pitch(z), bearing: ajuste.giro * w, elevation: nivel(t.center) * exagero(z) };
  };
  const firmar = () => { delete mapa._requestedCameraState; const t = mapa.transform; t.setPitch(pitch(t.zoom)); t.setBearing(ajuste.giro * peso(t.zoom)); t.setElevation(ajuste.auto ? nivel(t.center) * exagero(t.zoom) : 0); };

  /* ponto do terreno sob a tela, sem ler de volta a placa de vídeo */
  function mira(p) {
    const t = mapa.transform, ex = mapa.terrain ? exagero(t.zoom) : 0; if (ex < .02) { const q = t.screenPointToLocation(p); return { ll: q, h: 0 }; }
    const k = 1 / (40075016.68557849 * Math.cos(t.center.lat * Math.PI / 180)), em = h => t.screenPointToMercatorCoordinateAtZ(p, h * k), alt = c => Math.max(0, altJa(c.x, c.y)) * ex; let a = 3800 * ex, c = em(a);
    const ceu = t.pitch > 52 && p.y < t.height * .5 && !isFinite(c.x); if (ceu) return { ll: t.center, h: t.elevation };
    let b = 0; for (let i = 1; i <= 28; i++) { const h = 3800 * ex * (1 - i / 28), q = em(h); if (alt(q) >= h) { b = h; for (let r = 0; r < 7; r++) { const m = (a + b) / 2, qm = em(m); alt(qm) >= m ? b = m : a = m; } break; } a = h; }
    c = em(b); const [lng, lat] = geo(c.x, c.y); return { ll: new maplibregl.LngLat(lng, lat), h: b };
  }
  const ponto = p => Array.isArray(p) ? new maplibregl.Point(p[0], p[1]) : p;
  mapa.unproject = p => mira(ponto(p)).ll;

  /* roda do mouse: zoom contínuo, preso ao ponto sob o cursor, já com a inclinação certa em cada quadro */
  mapa.scrollZoom.disable(); let alvo = null, onde = null, t0 = 0, lento = 95, vel = 0;
  function passo() {
    const agora = performance.now(), dt = Math.min(50, agora - t0) / 1000; t0 = agora; const t = mapa.transform;
    // mola sem balanço: a velocidade nunca dá salto, então vários toques da roda viram um movimento só
    const om = 2000 / lento, x = om * dt, freio = 1 / (1 + x + .48 * x * x + .235 * x * x * x), falta = t.zoom - alvo, q = (vel + om * falta) * dt; vel = (vel - om * q) * freio; let z = alvo + (falta + q) * freio; const fim = Math.abs(alvo - z) < .002 && Math.abs(vel) < .02; if (fim) { z = alvo; vel = 0; }
    const { ll, h } = mira(onde), n = t.clone(), ex0 = Math.max(.02, exagero(t.zoom)), k = 1 / (40075016.68557849 * Math.cos(t.center.lat * Math.PI / 180)), m = merc([ll.lng, ll.lat]); n.setZoom(z); n.setPitch(pitch(z)); n.setBearing(ajuste.giro * peso(z)); if (peso(z) === 0) ajuste.giro = ajuste.desvio = 0;
    for (let i = 0; i < 2; i++) { n.setElevation(nivel(n.center) * exagero(z)); const a = n.screenPointToMercatorCoordinateAtZ(onde, h / ex0 * exagero(z) * k), c = maplibregl.MercatorCoordinate.fromLngLat(n.center), [lng, lat] = geo(c.x + m[0] - a.x, c.y + m[1] - a.y); if (isFinite(lng) && isFinite(lat)) n.setCenter(new maplibregl.LngLat(lng, lat)); }
    n.setElevation(nivel(n.center) * exagero(z)); delete mapa._requestedCameraState; t.apply(n, false); mapa._fireMoveEvents({}); if (fim) { alvo = null; mapa.stop(); }
  }
  function rolar(dz, p, suave = 210) {
    const z = mapa.transform.zoom; alvo = lim((alvo ?? z) + dz, mapa.getMinZoom(), mapa.getMaxZoom()); lento = suave; const W = mapa.transform.width, H = mapa.transform.height; onde = new maplibregl.Point(p?.x ?? W / 2, lim(p?.y ?? H / 2, H * .30 * peso(z), H)); if (mapa._roda) return; vel = 0;
    mapa.stop(); mapa._roda = true; mapa._zooming = true; t0 = performance.now(); mapa._prepareEase({}, false, {}); mapa._ease(passo, () => { alvo = null; mapa._roda = false; mapa._afterEase({}); }, { animate: true, duration: 1e9, easing: x => x });
  }
  mapa.getCanvasContainer().addEventListener('wheel', e => { e.preventDefault(); const r = mapa.getCanvasContainer().getBoundingClientRect(), d = e.deltaY * (e.deltaMode === 1 ? 34 : e.deltaMode === 2 ? 400 : 1); rolar(e.ctrlKey ? -d / 70 : -lim(d, -240, 240) / 285, { x: e.clientX - r.left, y: e.clientY - r.top }, e.ctrlKey || Math.abs(d) < 40 ? 110 : 210); }, { passive: false });

  /* ao soltar o mapa, ele desliza mais um pouco e para devagar */
  mapa.dragPan.enable({ linearity: .22, deceleration: 1500, maxSpeed: 2200, easing: t => 1 - (1 - t) ** 3 });

  /* liga e desliga o relevo sem salto: ele nasce plano e só depois se ergue */
  let on = false; const ver = () => { const z = mapa.transform.zoom, quer = ajuste.auto && (on ? z > TROCA - .08 : z > TROCA);
    if (quer !== on && mapa.isStyleLoaded() !== undefined && mapa.getSource('altura')) { on = quer; const e = mapa.transform.elevation; mapa.setTerrain(on ? { source: 'altura', exaggeration: .001 } : null); mapa.transform.setElevation(e); if (on) { mapa.dragRotate.enable(); mapa.touchZoomRotate.enableRotation(); mapa.touchPitch.enable(); mapa.keyboard.enableRotation(); } else { mapa.dragRotate.disable(); mapa.touchZoomRotate.disableRotation(); mapa.touchPitch.disable(); mapa.keyboard.disableRotation(); } aoTrocar(on); }
    if (mapa.terrain) mapa.terrain.exaggeration = Math.max(.001, exagero(z)); };
  mapa.on('move', ver);
  mapa.painter.maybeDrawDepth = mapa.painter.maybeDrawCoords = () => {};      // passes extras que só serviriam para ler a placa de vídeo
  /* volta o norte para cima, devagar */
  function norte(feito) { const g = ajuste.giro, d = ajuste.desvio, t1 = performance.now(); const f = () => { const k = Math.min(1, (performance.now() - t1) / 600), e = 1 - (1 - k) ** 3; ajuste.giro = g * (1 - e); ajuste.desvio = d * (1 - e); firmar(); mapa._fireMoveEvents({}); if (k < 1) requestAnimationFrame(f); else { mapa.fire('moveend'); feito?.(); } }; f(); }
  function trocarAuto(v) { ajuste.auto = v; if (!v) { ajuste.giro = ajuste.desvio = 0; } const t1 = performance.now(), t = mapa.transform, p0 = t.pitch, b0 = t.bearing; ver(); const f = () => { const k = Math.min(1, (performance.now() - t1) / 700), e = 1 - (1 - k) ** 3, a = v ? pitch(t.zoom) : 0; firmar(); t.setPitch(p0 + (a - p0) * e); t.setBearing(b0 * (1 - e)); mapa._fireMoveEvents({}); if (k < 1) requestAnimationFrame(f); else { firmar(); mapa.fire('moveend'); } }; f(); }
  // para onde se está indo: o ponto sob o cursor durante a roda, ou o meio da tela
  const rumo = () => { const c = mapa.transform.center; if (!mapa._roda || !onde) return [c.lng, c.lat]; const { ll } = mira(onde); return isFinite(ll.lng) ? [ll.lng, ll.lat] : [c.lng, c.lat]; };
  return { rolar, norte, trocarAuto, mira, ver, firmar, onde: rumo, em3d: () => on };
}
