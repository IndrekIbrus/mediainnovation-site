"""The four wall pieces. Each one draws the argument of a research theme."""
import math

def evolution():
    # Every new form contains the older ones.
    s, out, black = 300, [], True
    r = 300.0
    for i in range(9):
        col = '#000' if black else '#fff'
        if i % 2 == 0:
            out.append(f'<circle cx="300" cy="300" r="{r:.1f}" fill="{col}"/>')
            r = r * 0.97
        else:
            half = r * math.sqrt(.5)
            out.append(f'<rect x="{300-half:.1f}" y="{300-half:.1f}" width="{2*half:.1f}" height="{2*half:.1f}" fill="{col}"/>')
            r = half * .97
        black = not black
    return ('0 0 600 600', ''.join(out))

def data():
    # Unlike things, aligned on one shared line.
    h, y, out, x = 420, 210, [], 0
    def disc(r):  return lambda x: (f'<circle cx="{x+r}" cy="{y}" r="{r}"/>', 2*r)
    def sq(w, hh): return lambda x: (f'<rect x="{x}" y="{y-hh/2}" width="{w}" height="{hh}"/>', w)
    def tri(w, hh): return lambda x: (f'<path d="M{x} {y+hh/2}L{x+w/2} {y-hh/2}L{x+w} {y+hh/2}Z"/>', w)
    def half(r): return lambda x: (f'<path d="M{x} {y-r}A{r} {r} 0 0 1 {x} {y+r}Z"/>', r)
    def dia(r): return lambda x: (f'<path d="M{x} {y}L{x+r} {y-r}L{x+2*r} {y}L{x+r} {y+r}Z"/>', 2*r)
    for f in [sq(34,400), disc(84), tri(150,220), sq(120,120), half(150), sq(22,260), dia(96), disc(30), sq(170,60), tri(96,360), disc(112), sq(48,190)]:
        s, w = f(x); out.append(s); x += w + 22
    w = x - 22
    return (f'0 0 {w} {h}', ''.join(out) + f'<rect x="0" y="{y-6}" width="{w}" height="12" fill="#0038ff"/>')

made = 0
def value():
    global made; made += 1; u = f'v{made}'  # ids must differ when pictures share a page
    # Value appears only where parties meet.
    R = 170; c = [(170, 170), (390, 170), (280, 360)]
    p = ''.join(f'<clipPath id="{u}-{i}"><circle cx="{x}" cy="{y}" r="{R}"/></clipPath>' for i, (x, y) in enumerate(c))
    b = ''.join(f'<circle cx="{x}" cy="{y}" r="{R}"/>' for x, y in c)
    k = ''
    for i, j in ((0, 1), (1, 2), (2, 0)):
        k += f'<circle cx="{c[i][0]}" cy="{c[i][1]}" r="{R}" clip-path="url(#{u}-{j})" fill="#ffd500"/>'
    return ('0 0 560 530', f'<defs>{p}</defs>{b}{k}')

def decentral():
    # Everyone linked to everyone. No centre.
    n, R, cx = 13, 270, 300
    pts = [(cx + R*math.cos(2*math.pi*i/n - math.pi/2), cx + R*math.sin(2*math.pi*i/n - math.pi/2)) for i in range(n)]
    l = ''.join(f'M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}' for i, a in enumerate(pts) for b in pts[i+1:])
    d = ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="26"/>' for x, y in pts)
    return ('0 0 600 600', f'<path d="{l}" stroke="#ff2a1a" stroke-width="2.4" fill="none"/>{d}')

def meet():
    # A market and a meaning. Only where they overlap is coloured.
    global made; made += 1; u = f'm{made}'
    sq = '<rect x="0" y="60" width="380" height="380"/>'
    ci = '<circle cx="430" cy="250" r="230"/>'
    return ('0 0 660 500', f'<defs><clipPath id="{u}">{sq}</clipPath></defs>{sq}{ci}'
            f'<circle cx="430" cy="250" r="230" clip-path="url(#{u})" fill="#0038ff"/>')

def crossmedia():
    # Forms multiply outward along a spiral, and one line keeps them connected.
    import math
    cx = cy = 300
    a, b, turns = 8, 13.5, 3.1
    T = turns * 2 * math.pi
    pts = [(cx + (a + b*t) * math.cos(t), cy + (a + b*t) * math.sin(t)) for t in [T*i/600 for i in range(601)]]
    line = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    out = [f'<path d="{line}" fill="none" stroke="#00a651" stroke-width="4"/>', f'<circle cx="{cx}" cy="{cy}" r="9"/>']
    n = 13
    for k in range(1, n + 1):
        t = T * (k / n) ** 0.8
        x, y = cx + (a + b*t) * math.cos(t), cy + (a + b*t) * math.sin(t)
        r = 7 + 3.1 * k
        kind = k % 6
        if kind == 0: out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>')
        elif kind == 1: out.append(f'<rect x="{x-r:.1f}" y="{y-r:.1f}" width="{2*r:.1f}" height="{2*r:.1f}"/>')
        elif kind == 2: out.append(f'<path d="M{x-r:.1f} {y+r*.87:.1f}L{x:.1f} {y-r:.1f}L{x+r:.1f} {y+r*.87:.1f}Z"/>')
        elif kind == 3: out.append(f'<path d="M{x:.1f} {y-r*1.15:.1f}L{x+r*1.15:.1f} {y:.1f}L{x:.1f} {y+r*1.15:.1f}L{x-r*1.15:.1f} {y:.1f}Z"/>')
        elif kind == 4: out.append(f'<path d="M{x:.1f} {y-r:.1f}A{r:.1f} {r:.1f} 0 0 1 {x:.1f} {y+r:.1f}Z"/><path d="M{x:.1f} {y-r:.1f}A{r:.1f} {r:.1f} 0 0 0 {x:.1f} {y+r:.1f}" fill="none" stroke="#000" stroke-width="3"/>')
        else: out.append(f'<rect x="{x-r*1.3:.1f}" y="{y-r*.42:.1f}" width="{2.6*r:.1f}" height="{.84*r:.1f}"/>')
    return ('-10 -10 620 620', ''.join(out))

ALT = {
 'crossmedia': 'A green line spiralling outward from a small dot. Thirteen black shapes of different kinds sit on it, growing larger towards the edge.',
 'meet': 'A black square and a black circle overlapping. Only the area where they overlap is blue.',
 'evolution': 'Black and white circles and squares nested inside one another.',
 'data': 'Twelve different black shapes standing in a row, all crossed by one straight blue line.',
 'value': 'Three black circles. The areas where they overlap are yellow.',
 'decentral': 'Thirteen black dots in a ring. Red lines join every dot to every other dot.',
}
def svg(name):
    vb, body = globals()[name]()
    return f'<svg viewBox="{vb}" role="img" aria-label="{ALT[name]}">{body}</svg>'
