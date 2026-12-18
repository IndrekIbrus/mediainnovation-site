/* The evolving wall on the home page.
   Column 0 is identical squares. Every later cell copies the cell to its left
   (sometimes a neighbour's row) with small errors. Rarely, a cell leaps: it takes
   a colour and a new form, and the cells after it inherit that. Pressing a cell
   makes it leap. Everything is redrawn from the same noise, so only descendants change. */
{
  const svg = document.getElementById('wall');
  if (svg) {
    const NS = 'http://www.w3.org/2000/svg';
    const COLOURS = ['#0038ff', '#ff2a1a', '#ffd500'];
    const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
    let cols, rows, noise, leaps, cells = [], seed = 11;

    const random = s => () => {
      s |= 0; s = s + 0x6d2b79f5 | 0;
      let t = Math.imul(s ^ s >>> 15, 1 | s);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };

    const leapForm = (n, colour) => {
      const forms = [
        { w: .94, h: .94, r: 1, a: 0 },    // disc
        { w: .94, h: .36, r: 0, a: 0 },    // bar
        { w: .36, h: .94, r: 1, a: 0 },    // pill
        { w: .68, h: .68, r: 0, a: 45 }    // diamond
      ];
      return { ...forms[Math.floor(n * forms.length) % forms.length], c: colour };
    };

    // Colour should stay occasional: keep only runs where it covers 9 to 20 per cent
    // of the wall and every colour leaves descendants.
    function setup() {
      for (let i = 0; i < 400; i++, seed++) {
        prepare();
        const n = COLOURS.map(c => grow().flat().filter(s => s.c === c).length);
        const share = (n[0] + n[1] + n[2]) / (cols * rows);
        if (share > .09 && share < .2 && Math.min(...n) > 3) break;
      }
      hang();
    }

    function prepare() {
      const narrow = svg.clientWidth < 620;
      cols = narrow ? 11 : 26; rows = narrow ? 11 : 8;
      const rnd = random(seed);
      noise = Array.from({ length: cols }, () => Array.from({ length: rows }, () =>
        Array.from({ length: 8 }, rnd)));
      leaps = new Map();
      // three leaps per run, one in each colour, early enough to leave descendants
      COLOURS.forEach((c, i) => {
        const x = 2 + Math.floor((i + rnd() * .8) * cols * .22);
        const y = Math.floor((i * rows / 3) + rnd() * rows / 3);
        leaps.set(x + ',' + y, leapForm(rnd(), c));
      });
    }

    function hang() {
      svg.setAttribute('viewBox', `0 0 ${cols * 10 - 1.4} ${rows * 10 - 1.4}`);
      svg.replaceChildren();
      cells = [];
      for (let x = 0; x < cols; x++) for (let y = 0; y < rows; y++) {
        const el = document.createElementNS(NS, 'rect');
        el.dataset.x = x; el.dataset.y = y;
        svg.append(el); cells.push(el);
      }
      draw();
    }

    function grow() {
      const g = [];
      for (let x = 0; x < cols; x++) {
        g[x] = [];
        for (let y = 0; y < rows; y++) {
          const leap = leaps.get(x + ',' + y);
          if (leap) { g[x][y] = leap; continue; }
          if (!x) { g[x][y] = { w: .86, h: .86, r: 0, a: 0, c: '#000' }; continue; }
          const n = noise[x][y];
          // mostly copy your own row, sometimes a neighbour's; a novelty is copied more readily
          const tint = r => g[x - 1][r] && g[x - 1][r].c !== '#000';
          const pull = r => tint(r) === tint(y) ? .15 : tint(r) ? .2 : .13;
          const from = n[0] < pull(y - 1) && y > 0 ? y - 1
            : n[0] > 1 - pull(y + 1) && y < rows - 1 ? y + 1 : y;
          const p = g[x - 1][from];
          g[x][y] = {
            w: clamp(p.w + (n[1] - .5) * .2, .24, .96),
            h: clamp(p.h + (n[2] - .5) * .2, .24, .96),
            r: clamp(p.r + (n[3] - .5) * .3, 0, 1),
            a: p.a + (n[4] - .5) * 9,
            c: p.c
          };
        }
      }
      return g;
    }

    function draw() {
      const g = grow();
      for (const el of cells) {
        const x = +el.dataset.x, y = +el.dataset.y, s = g[x][y];
        const w = s.w * 8.6, h = s.h * 8.6, cx = x * 10 + 4.3, cy = y * 10 + 4.3;
        el.setAttribute('x', (cx - w / 2).toFixed(2));
        el.setAttribute('y', (cy - h / 2).toFixed(2));
        el.setAttribute('width', w.toFixed(2));
        el.setAttribute('height', h.toFixed(2));
        el.setAttribute('rx', (s.r * Math.min(w, h) / 2).toFixed(2));
        el.setAttribute('transform', `rotate(${s.a.toFixed(1)} ${cx} ${cy})`);
        el.setAttribute('fill', s.c);
      }
    }

    svg.addEventListener('click', e => {
      const box = svg.getBoundingClientRect();
      const x = clamp(Math.floor((e.clientX - box.left) / box.width * cols), 0, cols - 1);
      const y = clamp(Math.floor((e.clientY - box.top) / box.height * rows), 0, rows - 1);
      const n = Math.random();
      // the next few in the row take it up, after that it has to survive by itself
      for (let k = 1; k < 7 && x + k < cols; k++) { noise[x + k][y][0] = .5; leaps.delete((x + k) + ',' + y); }
      leaps.set(x + ',' + y, leapForm(Math.random(), COLOURS[Math.floor(n * 3)]));
      draw();
    });
    document.getElementById('again').addEventListener('click', () => {
      seed = Math.floor(Math.random() * 1e9); setup();
    });
    setup();
    let wasNarrow = svg.clientWidth < 620;
    addEventListener('resize', () => {
      const n = svg.clientWidth < 620;
      if (svg.clientWidth && n !== wasNarrow) { wasNarrow = n; setup(); }
    });
  }

  /* Publications: filter by theme */
  const filter = document.getElementById('filter');
  if (filter) {
    const items = [...document.querySelectorAll('.publist li[data-th]')];
    const years = [...document.querySelectorAll('.publist .year')];
    const groups = [...document.querySelectorAll('.pubgroup')];
    const count = document.getElementById('count');
    filter.addEventListener('click', e => {
      const b = e.target.closest('button');
      if (!b) return;
      for (const o of filter.querySelectorAll('button')) o.setAttribute('aria-pressed', o === b);
      const th = b.dataset.th;
      let n = 0;
      for (const li of items) {
        const on = !th || li.dataset.th.split(' ').includes(th);
        li.hidden = !on; n += on;
      }
      for (const y of years) y.hidden = !y.querySelector('li[data-th]:not([hidden])');
      for (const g of groups) g.hidden = !g.nextElementSibling.querySelector('li[data-th]:not([hidden])');
      count.textContent = n + ' publications';
    });
  }
}
