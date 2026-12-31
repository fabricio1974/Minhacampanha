// O palco: conta uma cena com a imagem ocupando a tela. Quem escreve uma aventura só dá os quadros.
// Um quadro: { img, foco: '50% 30%', zoom: 1.6, nome, texto, da, opcoes }. Quadros seguidos com a mesma img movem a câmera de um ponto ao outro, sem trocar de tela.
// foco é o ponto da imagem que fica à vista; zoom 1 mostra a imagem inteira na tela larga (no celular ela preenche a parte de cima).
const calmo = () => globalThis.semDemora || globalThis.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
export const quadrosDe = q => q ? [].concat(q).map(q => typeof q === 'string' ? { img: q } : q) : [];
export function montarPalco({ el, bt, cartao, sons, lupa }) {
  let ultima = null;                                          // { img, lente, como }: a imagem que está na tela e onde a câmera parou
  const prontas = new Map(), adiantar = src => { if (src && !prontas.has(src) && globalThis.Image) { const i = new Image(); i.src = src; prontas.set(src, i); } };
  const pose = q => ({ transformOrigin: q.foco || '50% 40%', transform: `scale(${q.zoom || 1})`, objectPosition: q.foco || '50% 40%' });
  // a parte da imagem: um fundo borrado dela mesma, e a janela com a câmera
  function vista(q, nome) {
    const f = el('img', { classe: 'vista', src: q.img, alt: q.alt || nome || '', draggable: 'false' }), j = el('div', { classe: 'janela' }, f), medir = () => { if (f.naturalWidth) j.style.setProperty('--ar', (f.naturalWidth / f.naturalHeight).toFixed(4)); };
    f.onload = medir; medir(); const como = pose(q); Object.assign(f.style, como);
    if (f.animate && !calmo()) { const de = ultima?.img === q.img ? ultima.como : null; if (de) { if (de.transform !== como.transform || de.objectPosition !== como.objectPosition) f.animate([de, como], { duration: q.dura || 1500, easing: 'cubic-bezier(.4,0,.2,1)' }); } else { f.animate([{ ...como, transform: `scale(${(q.zoom || 1) * 1.07})` }, como], { duration: 5200, easing: 'cubic-bezier(.1,.5,.3,1)' }); j.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 520 }); } }
    ultima = { img: q.img, como }; const L = el('button', { classe: 'ver', 'aria-label': `Ver ${nome || 'a imagem'} em tamanho grande`, onclick: () => lupa({ img: q.img, nome: nome || '' }) }, '+');
    return el('div', { classe: 'cenario' }, el('img', { classe: 'borrao', src: q.img, alt: '', 'aria-hidden': 'true' }), j, L); }
  // o texto que vai sendo escrito; um toque nele mostra tudo
  function dito(txt, { ao } = {}) { const p = el('p', { classe: 'dito', 'aria-label': txt }); let t = 0, i = 0; const fim = () => { clearInterval(t); t = 0; p.textContent = txt; p.classList.remove('vem'); ao?.(); }; p.onclick = fim; if (calmo()) fim(); else { p.classList.add('vem'); t = setInterval(() => { i += 2; p.textContent = txt.slice(0, i); if (i % 12 === 0) sons.tocar('pena'); if (i >= txt.length) fim(); }, 26); } return { p, fim, get escreve() { return !!t; }, para: () => clearInterval(t) }; }
  // mostra os quadros um por um; devolve o que foi escolhido no último que tiver opções
  async function contar(quadros, { fim = 'Seguir', nome = '' } = {}) { const Q = quadrosDe(quadros); Q.forEach(q => adiantar(q.img)); let r = null, img = null; sons.tocar('folha');
    for (let i = 0; i < Q.length; i++) { const q = { ...Q[i], img: Q[i].img || img }; img = q.img; const n = q.nome || nome, ult = i === Q.length - 1, D = dito(q.texto || ''); if (q.som) sons.tocar(q.som);
      const e = await cartao(sai => { const vai = v => D.escreve ? D.fim() : (sons.tocar('toque'), sai(v)); return [q.img && vista(q, n), el('div', { classe: 'legenda-palco' }, n ? el('h2', { id: 'cartao-t' }, n) : null, D.p, q.opcoes ? el('div', { classe: 'respostas' }, q.opcoes.map((o, k) => el('button', { classe: 'bt' + (k ? '' : ' cheio'), onclick: () => vai(o) }, o.diz))) : el('div', { classe: 'linha' }, bt(q.fim || (ult ? fim : 'Seguir'), () => vai(null), true), Q.length > 2 && !ult && bt('Pular', () => { D.para(); sai('pula'); })))].filter(Boolean); }, false, q.img ? 'palco' : 'palco sem-imagem');
      D.para(); if (e === 'pula') { const k = Q.findIndex((q, j) => j > i && q.opcoes); if (k < 0) break; i = k - 1; } else if (e) r = e; }
    ultima = null; return r; }
  return { contar, vista, dito, adiantar, larga: () => { ultima = null; } };
}
