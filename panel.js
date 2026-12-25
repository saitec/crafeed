// The picture panel: pick a quality, take off the finishing touches, see each set under one kind of light, read frame times.
// Opens from the footer or with the P key. Nothing here loads until then.
import { scenes, wake, refit } from './meadow.js'
const TIERS = ['Low', 'Medium', 'High', 'Ultra']
const FX = [['grain', 'Film grain'], ['edges', 'Darker corners']]
const VIEWS = ['The finished picture', 'Only the soft light', 'Only the sunbeams and lamps']
const save = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v) } catch {} }
let box = null, back = null, timer = 0
export function panel(G) {
  if (box) { G.peek = 0; clearInterval(timer); box.remove(); box = null; for (const s of scenes) s.dirty = true; wake(); back?.focus(); return }
  back = document.activeElement; box = document.createElement('section'); box.className = 'panel'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Picture settings')
  const pick = (name, list, now) => `<fieldset><legend>${name}</legend>${list.map(([v, l]) => `<label><input type="radio" name="${name}" value="${v}"${v === now ? ' checked' : ''}><span>${l}</span></label>`).join('')}</fieldset>`
  box.innerHTML = `<header><h2>Picture</h2><button type="button" class="x" aria-label="Close picture settings">×</button></header><p class="ms" role="status"></p>${pick('Quality', [['auto', 'Auto'], ...TIERS.map((t, i) => [String(i), t])], G.locked ? String(G.level) : 'auto')}<fieldset><legend>Finish</legend>${FX.map(([k, l]) => `<label><input type="checkbox" value="${k}"${G.set[k] ?? 1 ? ' checked' : ''}><span>${l}</span></label>`).join('')}</fieldset>${pick('Lights', VIEWS.map((l, i) => [String(i), l]), '0')}`
  const again = () => { for (const s of scenes) s.dirty = true; wake() }
  box.addEventListener('change', ({ target: t }) => {
    if (t.type === 'checkbox') { G.set[t.value] = t.checked ? 1 : 0; save('crafeed-picture', JSON.stringify(G.set)) }
    else if (t.name === 'Quality') { G.locked = t.value !== 'auto'; G.res = 1; if (G.locked) G.level = +t.value; else G.level = G.best; save('crafeed-quality', G.locked ? t.value : null); refit() }
    else G.peek = +t.value
    again()
  })
  box.querySelector('.x').addEventListener('click', () => panel(G)); box.addEventListener('keydown', (e) => { if (e.key === 'Escape') { e.stopPropagation(); panel(G) } })
  const ms = box.querySelector('.ms'), tell = () => { const s = scenes.find((q) => q.seen && q.w), f = G.ms || 0; ms.textContent = `${TIERS[G.level]}. ${f ? f.toFixed(1) + ' ms a frame' : 'Measuring'}${s ? `, ${s.px?.[0]} × ${s.px?.[1]}` : ''}` }
  tell(); timer = setInterval(tell, 700); document.body.append(box); box.querySelector('input:checked').focus({ preventScroll: true })
}
