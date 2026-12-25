// One kind of sound: a real button, pressed and let go, recorded by Josh W. Comeau (github.com/joshwcomeau/button-sounds, MIT, licence in snd/LICENSE.txt).
// Buttons and links use a soft key, choices and switches a small flip switch. Everything else on the page is silent.
const KEY = 'crafeed-sound', KIT = { key: ['hi75-soft', 7], flip: ['carson-microflip', 5] }, LOUD = .3
let saved = null; try { saved = localStorage.getItem(KEY) } catch {}
export class Sound {
  constructor() { this.on = saved !== 'off'; this.subs = []; this.raw = {}; this.buf = {} }
  fetch() { if (this.on) for (const k in KIT) this.raw[k] ??= fetch(`snd/${KIT[k][0]}.mp3`).then((r) => r.arrayBuffer()).catch(() => null) }
  // browsers allow audio only after a click, tap or key, so this is called from one
  start() {
    if (!this.on) return; if (this.c) { if (this.c.state === 'suspended') this.c.resume(); return } const C = window.AudioContext || window.webkitAudioContext; if (!C) return
    const c = this.c = new C(); this.fetch(); this.out = c.createGain(); this.out.gain.value = LOUD; this.out.connect(c.destination); for (const k in KIT) this.buf[k] = this.raw[k].then((a) => c.decodeAudioData(a)).catch(() => null)
  }
  emit() { for (const f of this.subs) f(this.on) }
  set(on) { this.on = on; try { localStorage.setItem(KEY, on ? 'on' : 'off') } catch {} if (on) this.start(); this.emit() }
  // in each file the presses start on every whole second and last .2 s, and each release follows its press
  async play(k, up, wait = 0) { if (!this.on) return; this.start(); const b = await this.buf[k]; if (!b || !this.on) return; const s = this.c.createBufferSource(); s.buffer = b; s.playbackRate.value = .97 + Math.random() * .06; s.connect(this.out); s.start(this.c.currentTime + wait, 1 + (Math.random() * KIT[k][1] | 0) + (up ? .2 : 0), up ? .8 : .2) }
  wire() {
    const what = (e) => { const b = e.target.closest?.('a[href],button,label'); return !b || b.disabled ? null : b.matches('label,.snd,[role=tab],[aria-pressed]') ? 'flip' : 'key' }; let held = null
    for (const t of ['pointermove', 'touchstart', 'keydown']) addEventListener(t, () => this.fetch(), { once: true, passive: true })
    addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse' || e.button) return; held = what(e); if (held) this.play(held) }, { passive: true })
    addEventListener('pointerup', (e) => { if (e.pointerType === 'mouse' && held) { this.play(held, true); held = null } }, { passive: true })
    addEventListener('click', (e) => { if (e.target.matches?.('input') || (e.pointerType === 'mouse')) return; const k = what(e); if (k) { this.play(k); this.play(k, true, .09) } }, { passive: true }) // a finger or a key: both halves together, so scrolling past a button stays silent
  }
}
