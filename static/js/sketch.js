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
      const p = line.getPointAtLength(full * at), q = line.getPointAtLength(Math.max(0, full * at - 6));
      const turn = at < 0.02 ? -35 : Math.atan2(p.y - q.y, p.x - q.x) * 57.3;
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
  let reveal, plane, length;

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
        ` S${a.r + 20} ${turn + r} ${a.x} ${turn + r}`;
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
    svg.innerHTML = `<mask id="ink-trail" maskUnits="userSpaceOnUse" x="0" y="-20" width="${W}" height="${H + 40}">
        <path d="${d}" stroke="#fff" stroke-width="9"/></mask>
      <g mask="url(#ink-trail)"><path class="dots" d="${d}"/></g><g class="plane">${PLANE}</g>`;
    reveal = svg.querySelector("mask path");
    plane = svg.querySelector(".plane");
    length = reveal.getTotalLength();
    // How far along the line the plane is at each height, so it stays in view.
    marks = [];
    let low = 0;
    for (let at = 0; at <= length; at += 12) marks.push([(low = Math.max(low, reveal.getPointAtLength(at).y)), at]);
    now = goal();
    draw();
  };

  let marks = [], now = 0, moving = false;
  const goal = () => {
    if (still) return length;
    const line = innerHeight * 0.62 - section.getBoundingClientRect().top;
    if (scrollY + innerHeight > document.documentElement.scrollHeight - 4) return length;
    let at = 0;
    for (const [y, l] of marks) { if (y > line) break; at = l; }
    return at;
  };
  const draw = () => {
    reveal.setAttribute("stroke-dasharray", `${Math.max(0, now - 14)} ${length + 20}`);
    const p = reveal.getPointAtLength(now), q = reveal.getPointAtLength(Math.max(0, now - 8)), z = now < 8 ? 70 : Math.atan2(p.y - q.y, p.x - q.x) * 57.3;
    plane.setAttribute("transform", `translate(${p.x} ${p.y}) rotate(${z})`);
    svg.style.opacity = still || scrollY > 40 ? 1 : 0;
  };
  const glide = () => {
    const gap = goal() - now;
    if (Math.abs(gap) < 0.5) { moving = false; return; }
    now += gap * 0.09;
    draw();
    requestAnimationFrame(glide);
  };
  addEventListener("scroll", () => { if (reveal && !moving && !still) { moving = true; requestAnimationFrame(glide); } }, { passive: true });
  new ResizeObserver(build).observe(section);
})();
