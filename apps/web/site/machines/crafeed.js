// Crafeed's own machines (packages/forge/crafeed.py). Same rules as the customers': wind up, let go, overshoot, settle.
import { clamp, move, mul, rotate, scale, smooth, stretch } from "./math.js";
import { TAU, turned } from "./toys.js";
import { rig } from "./customers.js";
const S = { x: 3, y: 5, a: 0.28 }, D2 = Math.PI / 180;
const row = (r, n, k, c) => Array.from({ length: n }, () => r.add(0, k, c));

export const OURS = {
  // a timeline you can play with. Roll it, like it, save it, talk back. rig.tell(what) lets the page know about it
  feed: rig(0.16, (r, at) => {
    const N = 3, PITCH = 680, [T0, T1] = at.win, [px0, py0, px1, py1] = at.pic, WIN = [62, T0, 578, T1], ROLL = 63, sh = { x: 3, y: 5, a: 0.24 }, thin = { x: 2, y: 3, a: 0.16 }, ink = 0.8, low = { x: 6, y: 10, a: 0.28 };
    const wrap = (n) => ((n % N) + N) % N, dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]), WHO = [0, 4, 2], row3 = (f) => [0, 1, 2].map(f);
    // the roll: s is how far it has gone, in posts. Post 0 is a film, 1 a shop, 2 the savings
    let s = 0, v = 0, goal = 0, start = 0, turn = 0, hit = null, from = null, last = null, slid = 0, hearts = [], seed = 5;
    const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const P = row3(() => ({ liked: 0, saved: 0, pop: r.add(0, 260, 13), flag: r.add(0, 300, 15), talk: r.add(0, 240, 9), say: r.add(1, 70, 12), last: -9, big: 0 })), push = r.add(0, 520, 22);
    // the stories: three rings, and behind each customer there is another one
    const ring = row3((i) => ({ n: i, seen: 0, flip: 0, spin: r.add(0, 60, 9) }));
    const stick = r.add(0, 420, 17), key = r.add(0, 260, 7), awn = r.add(1, 170, 9), door = r.add(1, 60, 8), bag = r.add(0, 240, 7), coin = r.add(0, 90, 11), tail = r.add(0, 260, 4), inn = (y) => (y < 0 ? clamp(1 + (y + 11) / 27) : clamp((131 - y) / 18));
    const kick = (k) => {
      if (k === 0) { stick.target = 0.235; stick.v = 5; r.cue.after(0.09, () => { key.v = -300; }); r.cue.after(0.5, () => { stick.target = 0; }); }
      else if (k === 1) { awn.v = 4.4; door.target = 0.62; r.cue.after(0.75, () => { door.target = 1; }); bag.v = -230; }
      else { coin.target = 136; coin.v = 350; tail.v = 9; r.cue.after(0.8, () => { coin.x = -39; coin.v = 0; coin.target = 0; }); }
    };
    const like = (k, on = !P[k].liked) => {
      const p = P[k]; p.pop.v = on ? 11 : -3; if (on) for (let i = 0; i < 7; i++) hearts.push({ x: at.heart[0], y: at.heart[1], k, vx: (rnd() - 0.32) * 230, vy: -330 - rnd() * 300, t: -i * 0.04, z: 0.13 + rnd() * 0.14, a: (rnd() - 0.5) * 0.7 });
      if (on && !p.liked) r.tell?.("like"); p.liked = on ? 1 : 0;
    };
    const go = (d) => { goal = Math.round(goal) + d; };
    // where the finger is: the post under it, and the thing on that post
    const find = (q) => {
      if (!q) return null;
      if (dist(q, at.roll) < 84) return { n: "roll" };
      for (let i = 0; i < 3; i++) if (dist(q, at.story[i]) < 74) return { n: "story", i };
      if (q[1] < T0 || q[1] > T1 || q[0] < 70 || q[0] > 570) return null;
      const f = Math.floor((q[1] - T0) / PITCH + s), y = q[1] + (s - f) * PITCH, k = wrap(f);
      if (Math.abs(y - at.heart[1]) < 46) for (const n of ["heart", "talk", "save"]) if (Math.abs(q[0] - at[n][0]) < 42) return { n, k };
      return y > py0 && y < py1 ? { n: "pic", k } : { n: "gap", k };
    };
    const tap = (h) => {
      if (!h || h.n === "gap") { const k = wrap(Math.round(goal)); if (P[k].liked) go(1); else like(k); return; }   // a key, or a press on nothing much: like this one, then the next
      const p = P[h.k];
      if (h.n === "heart") like(h.k); else if (h.n === "talk") { p.talk.v = 7; p.say.x = 0; } else if (h.n === "save") { p.saved = 1 - p.saved; p.flag.target = p.saved; }
      else if (h.n === "pic") { if (r.clock - p.last < 0.42) { p.big = 0.001; like(h.k, true); p.last = -9; } else { p.last = r.clock; kick(h.k); } }
      else if (h.n === "roll") go(1); else if (h.n === "story") { const g = ring[h.i]; if (!g.flip) { if (g.seen) g.flip = 0.001; else g.seen = 1; g.spin.v += 7; } }
    };
    r.clock = 0; r.look = () => ({ s, goal, liked: P.map((p) => p.liked), saved: P.map((p) => p.saved), who: ring.map((g) => g.n) }); r.roll = go;
    /** the finger moves while it is down. In the window it pulls the posts, on the wheel it turns the wheel, on a phone a sideways flick does it */
    r.drag = (q, touch) => {
      if (!from || !last) return; const dx = q[0] - last[0], dy = q[1] - last[1]; slid = Math.max(slid, dist(q, from));
      if (slid < 9) return; const d = hit?.n === "roll" ? (last[0] > at.roll[0] ? dy : -dy) : hit?.k !== undefined ? (touch ? -dx * 1.3 : -dy) : 0;
      push.target = 0; s += d / PITCH; const now = r.clock, dt = Math.max(0.008, now - (r.at ?? now)); v = v * 0.6 + (d / PITCH / dt) * 0.4; r.at = now; last = q; r.dragging = true;
    };
    r.cancel = () => { hit = { n: "none" }; };   // the page took the finger to scroll, so it wasn't a press
    return {
      press() { hit = find(r.pointer); from = last = r.pointer; slid = 0; v = 0; start = Math.round(goal); r.at = r.clock; r.dragging = false; push.target = 1; },
      release() {
        push.target = 0;
        if (r.dragging) { if (r.clock - r.at > 0.09) v = 0; const d = s + clamp(v, -9, 9) * 0.16 - start; goal = start + (Math.abs(d) < 0.12 ? 0 : Math.sign(d) * Math.max(1, Math.round(Math.abs(d)))); }
        else if (hit?.n !== "none") tap(hit);
        r.dragging = false; from = last = null;
      },
      busy: () => r.dragging || Math.abs(goal - s) > 1e-3 || Math.abs(v) > 1e-3 || hearts.length > 0 || P.some((p) => p.big) || ring.some((g) => g.flip),
      update(h) {
        r.clock = (r.clock + h) % 1e4; const was = s;
        if (!r.dragging) { v += ((goal - s) * 95 - v * 14.5) * h; s += v * h; if (Math.abs(goal - s) < 1e-3 && Math.abs(v) < 1e-2) { s = goal; v = 0; } }
        turn += (s - was) * PITCH / ROLL;
        for (const p of P) { if (p.say.x < 0) p.say.x = 0; if (p.big && (p.big += h / 0.8) >= 1) p.big = 0; }
        for (const g of ring) if (g.flip) { const f = g.flip; g.flip += h / 0.42; if (f < 0.5 && g.flip >= 0.5) g.n = (g.n + 3) % 6; if (g.flip >= 1) g.flip = 0; }
        if (hearts.length) { for (const q of hearts) { q.t += h; if (q.t > 0) { q.x += q.vx * h; q.y += q.vy * h; q.vy += 420 * h; q.vx *= 1 - 1.4 * h; } } hearts = hearts.filter((q) => q.t < 0.95); }
      },
      paint(p) {
        const dn = clamp(push.x, 0, 1.1), on = (n, k) => (hit && hit.n === n && (hit.k ?? hit.i) === k ? 1 - dn * 0.1 : 1), big = (c, z) => scale(c, z, z);
        // the posts. Each is painted at its place and moved along; they go in under the rod and out under the frame, so nothing out of sight is painted
        const f = Math.floor(s + 1e-6), c = at.love;
        for (let i = f; i <= f + 1; i++) {
          const k = wrap(i), q = P[k], y = (i - s) * PITCH, to = move(0, y); if (y > T1 - 262) continue;
          const seen = (a, b) => y + b > T0 && y + a < T1, put = (n, m, more = {}) => p.piece(n, { at: m ? mul(to, m) : to, clip: WIN, ...more }), lift = { shadow: thin, ink };
          if (seen(262, 322)) { const o = at.story[WHO[k] % 3]; put("who", null, lift); put("s" + (WHO[k] + 1), mul(move(at.who[0] - o[0], at.who[1] - o[1]), scale(o, 0.46, 0.46)), { ink }); }
          if (seen(py0, py1)) {
            put("pic", null, lift); const z = big(c, 1 - (1 - on("pic", k)) * 0.35), toy = (n, m, sh_) => put(n, m ? mul(z, m) : z, sh_ ? { shadow: sh_ } : {});
            if (k === 0) { toy("clapper_body", null, low); toy("clapper_spring"); toy("clapper_play", move(clamp(key.x, -14, 15), 0), sh); toy("clapper_stick", rotate(at.clapper_hinge, clamp(stick.x, -0.24, 0.24)), low); toy("clapper_cap"); }
            else if (k === 1) { const b = clamp(bag.x, -21, 6); toy("shop_body", null, low); toy("shop_spring"); toy("shop_pop", move(0, b), sh); toy("shop_door", scale(at.shop_door, clamp(door.x, 0.55, 1.02), 1), sh); toy("shop_awn", scale(at.shop_awn, 1, clamp(awn.x, 0.6, 1.12)), low); toy("shop_cap"); }
            else { const a = inn(coin.x); toy("piggy_tail", rotate(at.piggy_tail, clamp(tail.x, -0.5, 0.5)), sh); toy("piggy_body", null, low); put("piggy_coin", mul(z, move(0, clamp(coin.x, -41, 132))), { alpha: a, shadow: { ...sh, a: sh.a * a } }); toy("piggy_cap"); }
          }
          if (seen(at.heart[1] - 40, at.heart[1] + 40)) {
            const z = on("heart", k); if (!q.liked) put("heart", big(at.heart, z), lift); else { const e = 0.41 * z * (1 + clamp(q.pop.x, -0.4, 0.8)); put("love", mul(move(at.heart[0] - c[0], at.heart[1] - c[1]), big(c, e)), lift); }
            put("talk", mul(rotate(at.talk, q.talk.x * 0.4), big(at.talk, on("talk", k))), lift);
            const m = big(at.save, on("save", k)), e = clamp(q.flag.x, 0, 1.25); put("save", m, lift); if (e > 0.02) put("saved", mul(move(0, (1 - e) * -26), m), { alpha: smooth(0, 0.6, e), ...lift });
          }
          if (seen(840, 872)) put("line", scale(at.line, clamp(q.say.x, 0.03, 1.06), 1), lift);
          if (q.big) { const u = q.big, e = u < 0.25 ? smooth(0, 0.25, u) * 1.25 : 1.25 - 0.12 * smooth(0.25, 0.4, u); put("love", rotate(c, (1 - smooth(0, 0.3, u)) * -0.35, e), { alpha: smooth(1, 0.78, u), shadow: { x: 7, y: 11, a: 0.34 } }); }
        }
        for (const q of hearts) if (q.t > 0) { const i = f + wrap(q.k - f), e = q.z * smooth(0, 0.12, q.t); if (i <= f + 1) p.piece("love", { at: mul(move(q.x - c[0], q.y - c[1] + (i - s) * PITCH), rotate(c, q.a * (1 + q.t), e)), alpha: smooth(0.95, 0.6, q.t), clip: WIN }); }
        p.piece("rod", { shadow: thin }); p.body();
        // stories: the pink ring goes once you have looked. Look again and the next customer is there
        ring.forEach((g, i) => { const o = at.story[i], m = on("story", i), w = g.flip ? Math.max(0.04, Math.abs(Math.cos(g.flip * Math.PI))) : 1; if (!g.seen) p.piece("new", { at: mul(move(o[0] - at.story[0][0], 0), big(at.story[0], m)), shadow: thin }); p.piece("s" + (g.n + 1), { at: mul(rotate(o, clamp(g.spin.x, -0.5, 0.5), m), scale(o, w, 1)), shadow: thin, ink }); });
        p.piece("roll", { ...turned(at.roll, turn, 16), shadow: { x: 5, y: 8, a: 0.3 } });
      },
    };
  }),
  // pull the arm back, let it kick the reel, and the tape runs and coasts
  play: rig(0.28, (r, at) => {
    const arm = r.add(0, 420, 13); let a = 0, v = 0;
    return {
      press() { arm.target = 24; v = -1.4; },
      release() { arm.target = 0; arm.v = -420; v = 15; },
      busy: () => Math.abs(v) > 0.05,
      update(h) { v -= v * h * (r.held ? 0 : 1.25); if (Math.abs(v) < 0.05 && !r.held) v = 0; a += v * h; },
      paint(p) {
        const d = clamp(arm.x, -5, 30); p.body(); p.piece("spring", { at: stretch(at.arm, [at.arm[0] + d, at.arm[1]], at.stop), shadow: S });
        p.piece("reel", { ...turned(at.reel, a, 3), shadow: { x: 8, y: 11, a: 0.34 } }); p.piece("arm", { at: move(d, 0), shadow: S });
      },
    };
  }),
  // it thinks in steps: one, two, and then it sees it
  knight: rig(0.3, (r, at) => {
    const g = r.add(0, 190, 11), e = r.add(0, 260, 12), step = TAU / 15 * 2;
    return {
      press() { g.target -= 0.16; e.target = 1; },
      release() { g.target += 0.16 + step; g.v += 5; for (const t of [0.24, 0.48]) r.cue.after(t, () => { g.target += step; g.v += 5; }); r.cue.after(0.62, () => { e.target = 0; e.v = -9; }); },
      paint(p) {
        p.body(); p.piece("gearA", { ...turned(at.A, g.x, 15), shadow: { x: 5, y: 8, a: 0.32 } }); p.piece("gearB", { ...turned(at.B, -g.x * 1.5, 10), shadow: { x: 5, y: 8, a: 0.32 } });
        const k = clamp(e.x, -0.5, 1.2); p.piece("eye", { at: move(k * 3.5, k * 5) });
      },
    };
  }),
  // the hammer swings back, and lets the bell have it
  tag: rig(0.3, (r, at) => {
    const REST = 0.09, h = r.add(REST, 300, 9), b = r.add(0, 1500, 8); let rung = 1;
    return {
      press() { h.target = 0.46; rung = 0; },
      release() { h.target = REST; h.v = -9; },
      update() { if (h.x < 0) { h.x = 0; if (h.v < -1) { if (!rung) { rung = 1; b.v = 330; } h.v *= -0.45; } } },
      paint(p) {
        const a = h.x, q = clamp(b.x, -7, 7); p.body(); p.piece("spring", { at: stretch([306, 560], [306 + a * 16, 560], [158, 560]), shadow: S });
        p.piece("bell", { at: move(q * 0.8, -q * 0.5), shadow: { x: 9, y: 13, a: 0.36 }, lit: Math.min(0.4, Math.abs(q) * 0.08) }); p.piece("hammer", { at: rotate(at.hinge, a), shadow: { x: 5, y: 8, a: 0.32 } }); p.piece("cap");
      },
    };
  }),
  bead: rig(0, () => ({ paint(p) { p.body(); } })),
  // the disk ducks in and springs out again
  mac: rig(0.22, (r, at) => {
    const d = r.add(0, 190, 13), w = r.add(0, 30, 6), c = r.add(1, 420, 9), l = r.add(0, 60, 14);
    return {
      press() { d.target = 22; l.target = 1; },
      release() { d.target = 0; d.v = -520; w.target += TAU / 3; w.v = 7; c.v = 5; r.cue.after(0.5, () => { l.target = 0; }); },
      paint(p) { p.body(); p.piece("disk", { at: move(0, clamp(-d.x, -26, 34)), shadow: { x: 4, y: 6, a: 0.3 } }); p.piece("cone", { at: scale(at.cone, c.x, c.x), shadow: S }); p.piece("led", { lit: 0.4 + l.x }); p.piece("wheelA", { ...turned(at.A, w.x, 13), shadow: S }); p.piece("wheelB", { ...turned(at.B, -w.x, 13), shadow: S }); p.piece("cap"); },
    };
  }),
  // the feed unfolds and folds
  mark: rig(0.4, (r, at) => {
    const o = r.add(0, 120, 8), t = r.add(0, 24, 5), dir = { a: [0.5, -0.8], b: [0.9, 0.35], c: [-0.8, 0.6] }, k = () => clamp(o.x, -7, 40);
    return {
      press() { o.target = -6; },
      release() { o.target = 0; o.v = 640; t.target += TAU; t.v = 9; },
      casts: () => Object.entries(dir).map(([name, [x, y]]) => ({ name, x: x * k(), y: y * k() })),
      paint(p) { for (const n of ["c", "b", "a"]) p.piece(n, { at: move(dir[n][0] * k(), dir[n][1] * k()) }); },
    };
  }),
  // a sip, a slosh, and it fills up again
  chai: rig(0.44, (r, at) => {
    const lvl = r.add(0, 60, 9), sl = r.add(0, 90, 3.6); let t = 0;
    return {
      always: true,
      press() { lvl.target = 74; sl.target = 0.05; },
      release() { lvl.target = 0; sl.target = 0; sl.v = -1.5; },
      update(h) { t += h; },
      paint(p) {
        const l = clamp(lvl.x, -6, 90), a = clamp(sl.x, -0.06, 0.06), y = l, w = 1 - l * 0.00085;
        for (let i = 0; i < 3; i++) { const q = (t * 0.22 + i / 3) % 1; p.piece(`steam${i + 1}`, { at: mul(move(Math.sin(t * 0.9 + i * 2) * 5, 14 - q * 26), scale([206 + i * 50, 78], 1, 0.8 + 0.3 * q)), alpha: smooth(0, 0.3, q) * smooth(1, 0.55, q) * 0.4 }); }
        p.body(); const top = [at.top[0], at.top[1]], m = mul(rotate([256, 176 + y], a), move(0, 0));
        p.piece("tea", { at: mul(m, stretch([256, 176], [256, 176 + y], [256, 414])), lit: 0.1 });
        at.bub.forEach((b, i) => { const q = (t * (0.14 + i * 0.05) + i * 0.37) % 1, by = 392 - q * (212 - y); p.piece(`bub${i + 1}`, { at: move(256 + (b[0] - 256) * 0.9 + Math.sin(t * 2 + i) * 3 - b[0], by - b[1]), alpha: smooth(0, 0.12, q) * smooth(1, 0.9, q) }); });
        p.piece("foam", { at: mul(m, mul(move(0, y), scale(top, w, 1))), shadow: { x: 2, y: 4, a: 0.2 } }); p.piece("cap", { alpha: 0.2 });
      },
    };
  }),
  // turn the page, and it's Monday again. It's always Monday
  calendar: rig(0.42, (r, at) => {
    const f = r.add(1, 120, 9), g = r.add(0, 40, 7), [n1, n2] = at.n;
    return {
      casts: () => [{ name: "page", y: (clamp(f.x, 0.12, 1.03) - 1) * 60 }],
      press() { f.target = 0.88; g.target = -0.25; },
      release() { f.target = 0.16; f.v = -3; g.target = 0; g.v = 9; r.cue.after(0.42, () => { f.target = 1; }); },
      paint(p) { const q = clamp(f.x, 0.12, 1.03); p.body(); p.piece("g1", { ...turned(at.g[0], g.x, n1), shadow: S }); p.piece("g2", { ...turned(at.g[1], -g.x * n1 / n2, n2), shadow: S }); p.piece("page", { at: scale(at.hinge, 1, q), lit: (1 - q) * 0.12, shadow: { x: 4, y: 5 + (1 - q) * 10, a: 0.3 } }); p.piece("cap", { shadow: S }); },
    };
  }),
  // turn it up
  flame: rig(0.34, (r, at) => {
    const k = r.add(0, 120, 10), f = r.add(0, 70, 6); let t = 0;
    return {
      always: true,
      press() { k.target = -0.5; f.target = -0.2; },
      release() { k.target += 0.5 + TAU / 4; k.v = 10; f.target = 0; f.v = 4; },
      update(h) { t += h; },
      paint(p) { p.body(); const f0 = r.fade(), w = (s, a) => (Math.sin(t * s) * a + Math.sin(t * s * 1.73 + 1) * a * 0.6) * f0, g = clamp(f.x, -0.3, 0.12); p.piece("mid", { at: mul(rotate(at.base, w(4.3, 0.018)), scale(at.base, 1 + g * 0.3 + w(3.1, 0.012), 1 + g + w(5.7, 0.022))), lit: 0.25 }); p.piece("core", { at: mul(rotate(at.base, w(6.1, 0.03)), scale(at.base, 1 + g * 0.5, 1 + g * 1.3 + w(7.3, 0.04))), lit: 0.3 }); p.piece("knob", { ...turned(at.knob, k.x, 14), shadow: S }); },
    };
  }),
  // pour, bounce, sort. Every ball is an ad.
  sorter: (at, sheet) => {
    const R = 13, r = rig(0.3, (r) => {
      const gate = r.add(0, 130, 9), B = [], L = ["ba", "bb", "bc", "bd"], W = at.wall, seg = at.funnel; let wait = 0, seed = 7, left = 0;
      const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647), S1 = (a, b, x, y) => { const dx = b[0] - a[0], dy = b[1] - a[1], t = clamp(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)); return [a[0] + dx * t, a[1] + dy * t]; };
      const put = (x, y) => { B.push({ x, y, vx: (rnd() - 0.5) * 160, vy: 40, k: L[(rnd() * 4) | 0], a: 0, still: 0, out: 0 }); if (B.length > 46) { const old = B.find((b) => !b.out && b.still > 0.3) ?? B[0]; old.out = 0.001; } };
      r.pour = (n) => { left = Math.min(60, left + n); }; r.balls = B; r.count = () => B.reduce((o, b) => (b.y > 500 && (b.x > at.div[1][0] && b.x < at.div[2][0] ? o.mid++ : o.side++), o), { mid: 0, side: 0 });
      const hit = (b, cx, cy, d, e) => { const nx = b.x - cx, ny = b.y - cy, l = Math.hypot(nx, ny); if (l >= d || !l) return false; const ux = nx / l, uy = ny / l, vn = b.vx * ux + b.vy * uy; b.x = cx + ux * d; b.y = cy + uy * d; if (vn < 0) { b.vx -= (1 + e) * vn * ux; b.vy -= (1 + e) * vn * uy; } return true; };
      const step = (h) => {
        if (left > 0 && (wait -= h) <= 0) { left--; wait = 0.07; put(500 + rnd() * 100, 74); }
        for (const b of B) {
          b.vy += 1500 * h; b.x += b.vx * h; b.y += b.vy * h; b.vx *= 1 - 0.25 * h;
          for (const q of at.pegs) if (Math.abs(q[0] - b.x) < 26 && Math.abs(q[1] - b.y) < 26 && hit(b, q[0], q[1], R + 9.5, 0.42)) b.vx += (rnd() - 0.5) * 50;
          for (const [x0, y0, x1, y1] of seg) { const c = S1([x0, y0], [x1, y1], b.x, b.y); hit(b, c[0], c[1], R + 6.5, 0.25); }
          for (const [x, y0] of at.div) { const c = S1([x, y0 + 6], [x, 640], b.x, b.y); hit(b, c[0], c[1], R + 6, 0.2); }
          { const g = gate.x, c = at.gate, d = Math.hypot(b.x - c[0], b.y - c[1]); if (d < 60) { hit(b, c[0], c[1], R + 21, 0.2); for (let i = 0; i < 4; i++) { const a = i * TAU / 4 + 0.4 + g, e = [c[0] + 44 * Math.cos(a), c[1] + 44 * Math.sin(a)], q = S1(c, e, b.x, b.y); if (hit(b, q[0], q[1], R + 6, 0.2)) { b.vx -= gate.v * (q[1] - c[1]) * 0.12; b.vy += gate.v * (q[0] - c[0]) * 0.12; } } } }
          if (b.x < W[0] + R) { b.x = W[0] + R; b.vx = Math.abs(b.vx) * 0.4; } if (b.x > W[2] - R) { b.x = W[2] - R; b.vx = -Math.abs(b.vx) * 0.4; }
          const fl = (b.x > 486 && b.x < 614 ? 612 : W[3]) - R; if (b.y > fl) { b.y = fl; b.vy = b.vy > 60 ? -b.vy * 0.3 : 0; b.vx *= 0.96; }
        }
        for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) { const a = B[i], b = B[j], dx = b.x - a.x, dy = b.y - a.y; if (Math.abs(dx) > 26 || Math.abs(dy) > 26) continue; const l = Math.hypot(dx, dy); if (l >= 2 * R || !l) continue; const ux = dx / l, uy = dy / l, o = (2 * R - l) / 2, v = (b.vx - a.vx) * ux + (b.vy - a.vy) * uy; a.x -= ux * o; a.y -= uy * o; b.x += ux * o; b.y += uy * o; if (v < 0) { const k = v * 0.6; a.vx += k * ux; a.vy += k * uy; b.vx -= k * ux; b.vy -= k * uy; } }
        for (let i = B.length - 1; i >= 0; i--) { const b = B[i]; b.still = Math.hypot(b.vx, b.vy) < 30 ? b.still + h : 0; if (b.out) { b.out += h * 2.4; if (b.out >= 1) B.splice(i, 1); } }
      };
      // it comes with a few in it already. Same seed, same balls, so the picture and the live one agree
      left = 22; for (let i = 0; i < 1100; i++) step(1 / 120); for (const b of B) { b.vx = b.vy = 0; b.still = 1; }
      return {
        press() { gate.target -= 0.4; },
        release() { gate.target += 0.4 + TAU / 4 * 2; gate.v = 9; r.pour(14); r.onpour?.(); },
        busy: () => left > 0 || B.some((b) => b.still < 0.8 || b.out),
        update(h) { step(h); },
        paint(p) { p.body(); for (const b of B) { const i = L.indexOf(b.k), win = b.y > 520 && b.x > at.div[1][0] && b.x < at.div[2][0], a = 1 - b.out, o = at.ball[i]; const m = win ? move(b.x - at.gold[0], b.y - at.gold[1]) : move(b.x - o[0], b.y - o[1]); p.piece(win ? "gold" : b.k, { at: m, alpha: a, shadow: { x: 4, y: 7, a: 0.36 * a } }); } p.piece("gate", { ...turned(at.gate, gate.x, 4), shadow: S }); },
      };
    })(at, sheet);
    return r;
  },
  // a steel rod. Nobody presses it
  rail: rig(0, () => ({ paint(p) { p.body(); } })),
};
