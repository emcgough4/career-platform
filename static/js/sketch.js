// sketch.js: the drawings. Goes with sketch.css; the site still works without it.
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const PLANE = `<path d="M26 0 L-21 -16 L-11 -2 Z"/><path d="M26 0 L-11 -2 L-14 11 L-5 4 Z"/><path d="M26 0 L-5 4 L-1 15 Z"/>`;

  // 1. "Ellie" in pen. The end of the "e" turns into a dotted flight path.
  const NAME = "M212 112 C200 52 96 48 92 124 C90 180 146 192 176 188 C104 190 50 226 54 284 C60 356 196 352 264 266 " +
    "C330 186 392 62 350 44 C306 30 290 168 296 240 C302 322 356 318 406 262 " +
    "C470 186 532 62 490 44 C446 30 430 168 436 240 C442 322 496 318 540 266 " +
    "C566 234 578 214 584 196 C572 250 560 314 604 314 C640 314 668 286 696 258 " +
    "C744 224 768 178 738 170 C702 162 682 214 688 256 C696 322 776 326 838 270";
  const AGAIN = "M216 108 C196 58 100 44 88 128 C92 184 150 188 180 191 C98 194 54 220 51 288 C64 350 200 356 262 270 " +
    "C334 180 396 66 347 47 C302 34 294 164 293 244 C306 318 352 322 409 259 " +
    "C466 190 536 66 487 47 C450 34 426 172 433 244 C446 318 500 314 543 262";
  const FLIGHT = "M850 260 C905 214 960 268 1010 236 C1062 200 1040 122 990 134 C944 146 962 218 1022 190 C1066 168 1070 96 1092 58";
  const grid = document.querySelector(".hero-grid");
  if (grid) {
    grid.insertAdjacentHTML("afterbegin", `
      <svg class="ink ink--name" viewBox="0 0 1000 370" aria-hidden="true">
        <mask id="ink-write" maskUnits="userSpaceOnUse" x="-20" y="-20" width="1200" height="420">
          <path class="reveal" d="${NAME}" pathLength="1" stroke="#fff" stroke-width="34" stroke-dasharray="1 1"/>
          <path class="late" d="M594 128 L604 142" pathLength="1" stroke="#fff" stroke-width="26" stroke-dasharray="1 1"/>
        </mask>
        <mask id="ink-fly" maskUnits="userSpaceOnUse" x="800" y="-60" width="400" height="420">
          <path class="fly" d="${FLIGHT}" pathLength="1" stroke="#fff" stroke-width="16" stroke-dasharray="1 1"/>
        </mask>
        <g mask="url(#ink-write)">
          <path class="pen" d="${NAME}" stroke-width="6.5"/>
          <path class="pen" d="${AGAIN}" stroke-width="1.8" stroke-opacity="0.6"/>
          <path class="pen" d="M596 130 C600 132 603 137 602 141" stroke-width="8"/>
        </g>
        <g mask="url(#ink-fly)"><path class="dots" d="${FLIGHT}" style="stroke-width:3.4;stroke-dasharray:.1 12"/></g>
        <g class="plane" style="stroke-width:2">${PLANE}</g>
      </svg>`);
    const line = grid.querySelector(".dots"), plane = grid.querySelector(".plane"), full = line.getTotalLength();
    const place = (at) => {
      const p = line.getPointAtLength(full * at);
      const a = line.getPointAtLength(Math.max(0, full * at - 18)), b = line.getPointAtLength(Math.min(full, full * at + 18));
      const turn = Math.atan2(b.y - a.y, b.x - a.x) * 57.3;
      plane.setAttribute("transform", `translate(${p.x} ${p.y}) rotate(${turn}) scale(1.35)`);
    };
    if (still) place(1);
    else {
      plane.style.opacity = 0;
      const fly = grid.querySelector(".fly");
      const follow = () => {
        const left = parseFloat(getComputedStyle(fly).strokeDashoffset) || 0;
        plane.style.opacity = left < 0.995 ? 1 : 0;
        place(1 - left);
        if (left > 0.0005) requestAnimationFrame(follow);
      };
      requestAnimationFrame(follow);
    }
  }

  // 2. The paper plane that flies from project to project as you scroll.
  const section = document.querySelector(".page-home .home-work");
  if (!section || !section.querySelector(".card-media")) return;
  section.insertAdjacentHTML("afterbegin", `<svg class="ink ink--trail" aria-hidden="true"></svg>`);
  const svg = section.querySelector(".ink--trail");
  let plane, length;

  const build = () => {
    const W = section.clientWidth, H = section.offsetHeight, box = section.getBoundingClientRect(), phone = W < 760;
    const r = phone ? 15 : Math.min(W * 0.022, 30);
    const stops = [...section.querySelectorAll(".card-media")].map((el) => {
      const b = el.getBoundingClientRect();
      return { l: b.left - box.left, r: b.right - box.left, t: b.top - box.top, h: b.height, x: b.left - box.left + b.width / 2 };
    });
    if (!stops.length) return;
    const a = stops[0], turn = Math.min(a.t + a.h * 0.26, stops[1] ? stops[1].t - r * 1.5 : 1e9);
    const sx = W * 0.72;
    let d = phone
      ? `M${W * 0.88} 10 C${W * 0.9} ${a.t * 0.8} ${W * 0.95} ${a.t + a.h * 0.3} ${a.x} ${a.t + a.h * 0.3}`
      : `M${sx} 30 C${sx + 2 * r} ${turn * 0.5} ${sx} ${turn} ${sx - 3 * r} ${turn}` +
        ` C${sx - 5 * r} ${turn} ${sx - 5 * r} ${turn - 2.2 * r} ${sx - 3.4 * r} ${turn - 2.2 * r}` +
        ` C${sx - 1.8 * r} ${turn - 2.2 * r} ${sx - 2 * r} ${turn} ${sx - 4.4 * r} ${turn + 3}` +
        ` C${sx - 6.8 * r} ${turn + 6} ${a.r + 20} ${turn + r} ${a.x} ${turn + r}`;
    stops.push({ l: W * 0.8, r: W * 0.8, t: H - (phone ? 50 : 90), h: 0, x: W * 0.8 });

    // Leave each picture by its side, loop once in the empty space, slip behind the next.
    for (let i = 0; i < stops.length - 1; i++) {
      const c = stops[i], n = stops[i + 1], s = n.x > c.x ? 1 : -1;
      const ex = s > 0 ? c.r : c.l, face = s > 0 ? n.l : n.r, ey = c.t + c.h * (phone ? 0.7 : 0.55);
      const wide = (face - ex) * s > r * 3;
      const mid = wide ? (ex + face) / 2 : phone ? (s > 0 ? (ex + W) / 2 : ex / 2) : ex + s * r * 2;
      const x = mid - s * r * 0.8, top = !n.h || (mid > n.l && mid < n.r);
      const nx = top && n.h ? mid : n.x, ny = top ? n.t + (n.h ? 40 : 0) : Math.min(n.t + n.h * 0.9, Math.max(n.t + n.h * 0.3, ey + r * 8));
      const y = (ey + ny) / 2;
      d += ` L${c.x} ${ey} L${ex} ${ey} C${ex + (x - ex) * 0.75} ${ey} ${x} ${ey + (y - 1.6 * r - ey) * 0.35} ${x} ${y - 1.6 * r}` +
        ` C${x} ${y} ${x} ${y + r} ${x + s * r} ${y + r}` +
        ` C${x + s * 2.4 * r} ${y + r} ${x + s * 2.4 * r} ${y - r} ${x + s * r} ${y - r}` +
        ` C${x - s * 0.5 * r} ${y - r} ${x - s * 0.4 * r} ${y + r} ${x} ${y + 2 * r}` +
        (!n.h ? ` C${x + s * 0.4 * r} ${y + 4 * r} ${nx - 4 * r} ${ny + r} ${nx} ${ny}`
          : top ? ` C${x + s * 0.4 * r} ${y + 3 * r} ${nx} ${ny - r} ${nx} ${ny}`
          : ` C${x + s * 0.2 * r} ${(y + 2 * r + ny) / 2 + r * 0.6} ${face - s * r * 1.4} ${ny} ${face} ${ny} L${nx} ${ny}`);
    }
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    svg.innerHTML = `<g class="trail-dots"></g><g class="plane">${PLANE}</g>`;
    const first = !plane;
    plane = svg.querySelector(".plane");
    points = walk(d);
    length = (points.length - 1) * STEP;
    // Each dot is its own shape, so moving the plane repaints only the dots that change.
    const layer = svg.querySelector(".trail-dots");
    layer.innerHTML = points.filter((_, i) => i % 2 === 0).map((p) => `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="1.2"/>`).join("");
    dots = [...layer.children];
    shown = dots.length;

    // How far along the line the plane should be at each height. Loops and sideways stretches gain
    // distance without gaining height, so the raw numbers jump there; averaging spreads each jump out.
    const raw = [];
    let at = 0, low = 0;
    for (let y = 0; y <= H; y += ROW) {
      while (at < points.length - 1 && (low = Math.max(low, points[at].y)) <= y) at++;
      raw.push(Math.min(length, at * STEP));
    }
    const reach = Math.round(Math.min(innerHeight * 0.35, 320) / ROW);
    const blur = (list) => {
      const sums = [0];
      for (const n of list) sums.push(sums[sums.length - 1] + n);
      return list.map((_, k) => {
        const half = Math.min(reach, k, list.length - 1 - k);
        return (sums[k + half + 1] - sums[k - half]) / (2 * half + 1);
      });
    };
    marks = blur(blur(raw));
    // A redraw partway through a flight must not move the plane.
    if (first || still) { now = goal(); angle = heading(); }
    now = Math.min(length, now);
    draw();
    start();
  };

  // Points every STEP along the line, worked out here because asking the browser for each one is slow.
  const walk = (d) => {
    const out = [];
    let x = 0, y = 0, left = 0;
    const to = (nx, ny) => {
      const far = Math.hypot(nx - x, ny - y);
      let done = left;
      for (; done <= far && far > 0; done += STEP) out.push({ x: x + (nx - x) * done / far, y: y + (ny - y) * done / far });
      if (far > 0) left = done - far;
      x = nx; y = ny;
    };
    for (const [, kind, rest] of d.matchAll(/([MLC])([^MLC]*)/g)) {
      const n = rest.trim().split(/\s+/).map(Number);
      if (kind === "M") [x, y] = n;
      else if (kind === "L") to(n[0], n[1]);
      else {
        const x0 = x, y0 = y;
        for (let k = 1; k <= 60; k++) {
          const t = k / 60, u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, e = t * t * t;
          to(a * x0 + b * n[0] + c * n[2] + e * n[4], a * y0 + b * n[1] + c * n[3] + e * n[5]);
        }
      }
    }
    return out;
  };

  const STEP = 4.25, ROW = 8, EDGE = 60;
  let points = [], dots = [], shown = 0, marks = [], now = 0, speed = 0, angle = 0, last = 0, moving = false;
  const goal = () => {
    if (still || scrollY + innerHeight > document.documentElement.scrollHeight - 4) return length;
    const row = (innerHeight * 0.62 - section.getBoundingClientRect().top) / ROW;
    const k = Math.max(0, Math.min(marks.length - 1, row)), i = Math.floor(k);
    return marks[i] + ((marks[i + 1] ?? marks[i]) - marks[i]) * (k - i);
  };
  const spot = (at) => {
    const k = Math.max(0, Math.min(length, at)) / STEP, i = Math.floor(k), a = points[i], b = points[i + 1] || a;
    return { x: a.x + (b.x - a.x) * (k - i), y: a.y + (b.y - a.y) * (k - i) };
  };
  // Look a little behind and ahead, so small bends don't twitch the plane.
  const heading = () => {
    const a = spot(now - 16), b = spot(now + 16);
    return Math.atan2(b.y - a.y, b.x - a.x) * 57.3;
  };
  const draw = () => {
    const p = spot(now), count = Math.max(0, Math.min(dots.length, Math.floor((now - 14) / (STEP * 2)) + 1));
    for (; shown > count; shown--) dots[shown - 1].style.visibility = "hidden";
    for (; shown < count; shown++) dots[shown].style.visibility = "";
    plane.setAttribute("transform", `translate(${p.x.toFixed(2)} ${p.y.toFixed(2)}) rotate(${angle.toFixed(2)})`);
    svg.style.opacity = still || scrollY > 40 ? 1 : 0;
  };
  // A soft spring: speeds up gently, settles without overshooting, and runs the same on any screen.
  const glide = (time) => {
    const dt = Math.min(0.034, Math.max(0.001, (time - last) / 1000));
    last = time;
    // Once it's out of sight, wait at the edge of the screen instead of racing through the page.
    const top0 = section.getBoundingClientRect().top, target = goal();
    let i = Math.round(now / STEP);
    const from = i;
    while (target > now && i * STEP < target && i < points.length - 1 && points[i].y + top0 < -EDGE) i++;
    while (target < now && i * STEP > target && i > 0 && points[i].y + top0 > innerHeight + EDGE) i--;
    if (i !== from) { now = Math.min(length, i * STEP); angle = heading(); }
    const gap = target - now;
    // An easy cruising speed. Only a long way behind, after a fast scroll, does it hurry.
    const top = 520 + Math.max(0, Math.abs(gap) - 500) * 0.7;
    speed += (gap * PULL * PULL - 2 * PULL * speed) * dt;
    speed = Math.max(-top, Math.min(top, speed));
    now = Math.max(0, Math.min(length, now + speed * dt));
    const turn = ((heading() - angle + 900) % 360) - 180;
    angle = (angle + turn * (1 - Math.exp(-dt * 9))) % 360;
    draw();
    if (Math.abs(gap) < 0.5 && Math.abs(speed) < 4 && Math.abs(turn) < 0.5) { speed = 0; moving = false; return; }
    requestAnimationFrame(glide);
  };
  const PULL = 2.6;
  const start = () => {
    if (!plane || moving || still) return;
    moving = true;
    last = performance.now();
    requestAnimationFrame(glide);
  };
  addEventListener("scroll", start, { passive: true });
  new ResizeObserver(build).observe(section);
})();
