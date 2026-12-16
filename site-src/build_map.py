#!/usr/bin/env python3
"""Build the two static street maps (map-ocean.svg, map-creek.svg) from
OpenStreetMap data (Overpass API). Needs only the standard library + requests.

    python site-src/build_map.py [cache_dir]

Map data (c) OpenStreetMap contributors, ODbL.
"""
import json, math, os, sys, tempfile, time
import requests

BBOX = (37.575, -122.520, 37.608, -122.465)  # S, W, N, E
ENDPOINTS = ["https://overpass-api.de/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter"]
HW = "motorway|motorway_link|trunk|trunk_link|primary|primary_link|secondary|secondary_link|tertiary|tertiary_link|unclassified|residential"
B = "%s,%s,%s,%s" % BBOX
QUERY = f'''[out:json][timeout:90];(
way["natural"="coastline"]({B});
way["natural"="beach"]({B});
way["waterway"~"^(stream|river)$"]({B});
way["highway"~"^({HW})$"]({B});
way["leisure"="park"]({B});
way["natural"="water"]({B});
);out geom;'''

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs", "assets")
W, H = 320, 220

# ---- projections ----------------------------------------------------------
def proj_ocean(lat, lon):
    return (lon + 122.508853) * 23301, (37.600545 - lat) * 29410

# map-creek: x scale 8400 kept; y = x-scale / cos(37.59 deg); origin chosen to
# centre the five required points with >= 22 units margin.
KX = 8400.0
KY = KX / math.cos(math.radians(37.59))
CREEK_PTS = [(37.597587, -122.504712), (37.59658, -122.506038),
             (37.58852, -122.4993), (37.58687, -122.4949), (37.58151, -122.4787)]
def _creek_origin():
    lons = [p[1] for p in CREEK_PTS]; lats = [p[0] for p in CREEK_PTS]
    wx = (max(lons) - min(lons)) * KX; hy = (max(lats) - min(lats)) * KY
    lon0 = min(lons) - ((W - wx) / 2) / KX
    lat0 = max(lats) + ((H - hy) / 2) / KY
    return round(lon0, 5), round(lat0, 5)
LON0, LAT0 = _creek_origin()
def proj_creek(lat, lon):
    return (lon - LON0) * KX, (LAT0 - lat) * KY

# ---- data -------------------------------------------------------------------
def fetch(cache):
    if os.path.exists(cache):
        return json.load(open(cache))
    last = None
    for attempt in range(12):
        url = ENDPOINTS[attempt % 2]
        try:
            r = requests.post(url, data={"data": QUERY}, timeout=150,
                              headers={"User-Agent": "osm-static-map-script/1.0"})
            if r.status_code == 200:
                d = r.json()  # raises if the server sent an HTML error page
                if d.get("elements"):
                    json.dump(d, open(cache, "w"))
                    return d
            last = r.status_code
        except Exception as e:
            last = e
        time.sleep(min(60, 10 * (attempt + 1)))
    raise SystemExit("Overpass failed: %s" % (last,))

def pts(way, proj):
    return [proj(g["lat"], g["lon"]) for g in way["geometry"]]

def visible(p, pad=6):
    if not p:
        return False
    xs = [q[0] for q in p]; ys = [q[1] for q in p]
    return max(xs) >= -pad and min(xs) <= W + pad and max(ys) >= -pad and min(ys) <= H + pad

def path(p, close=False):
    s = "M" + " ".join("%.1f %.1f" % q for q in p)
    return s + ("Z" if close else "")

def trim(p, pad=30):
    """Drop points that are far outside the frame (keep the neighbours of
    visible points so lines still leave the frame)."""
    ins = [-pad <= x <= W + pad and -pad <= y <= H + pad for x, y in p]
    keep = [ins[i] or (i > 0 and ins[i - 1]) or (i < len(p) - 1 and ins[i + 1]) for i in range(len(p))]
    return [q for q, k in zip(p, keep) if k]

def dedupe(p, do_trim=True):
    if do_trim:
        p = trim(p)
    if not p:
        return []
    out = [p[0]]
    for q in p[1:]:
        if abs(q[0] - out[-1][0]) >= 0.05 or abs(q[1] - out[-1][1]) >= 0.05:
            out.append(q)
    return out

def stitch(ways):
    """Join coastline ways end to end (all oriented land-on-left, so the coast
    runs north to south here). Gaps where the way leaves the query box are
    bridged with a straight segment."""
    chains = sorted(([list(w) for w in ways]), key=lambda c: c[0][1])
    out = []
    for c in chains:
        if out and (abs(out[-1][-1][0] - c[0][0]) + abs(out[-1][-1][1] - c[0][1]) < 0.01):
            out[-1].extend(c[1:])
        elif out and out[-1][-1][1] < c[0][1] + 1e5 and abs(out[-1][-1][1] - c[0][1]) < 400 * 4:
            out[-1].extend(c)
        else:
            out.append(c)
    return out

def ocean_polygon(coast_ways, proj):
    """Ocean lies to the right of the coastline direction; close the chain
    around the west/north-west/south-west outside of the frame."""
    chains = stitch([pts(w, proj) for w in coast_ways])
    chains = [c for c in chains if visible(trim(c, 400), 400)]
    polys = []
    for c in chains:
        s, e = c[0], c[-1]
        # Ocean on the right of travel. Walk from end to start around the far
        # west side (x = -400) : valid because the coast runs roughly N-S with
        # water to the west.
        c = trim(c, 30)
        s, e = c[0], c[-1]
        poly = c + [(-400, e[1]), (-400, s[1])]
        polys.append(poly)
    return polys

# ---- drawing -------------------------------------------------------------
def build(name, proj, cfg, data):
    els = data["elements"]
    coast = [e for e in els if e["tags"].get("natural") == "coastline"]
    beaches = [e for e in els if e["tags"].get("natural") == "beach"]
    parks = [e for e in els if e["tags"].get("leisure") == "park"]
    lakes = [e for e in els if e["tags"].get("natural") == "water"]
    ways = [e for e in els if e["tags"].get("waterway") in ("stream", "river")]
    roads = [e for e in els if "highway" in e["tags"]]

    o = []
    o.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-labelledby="t">' % (W, H))
    o.append('<title id="t">%s</title>' % cfg["title"])
    o.append('<!-- Map data (c) OpenStreetMap contributors, ODbL -->')
    o.append('<defs><clipPath id="f"><rect width="%d" height="%d"/></clipPath></defs>' % (W, H))
    o.append('<rect width="%d" height="%d" fill="#F3F4F2"/>' % (W, H))
    o.append('<g clip-path="url(#f)">')

    for e in parks:
        p = dedupe(pts(e, proj))
        if len(p) > 2 and visible(p):
            o.append('<path d="%s" fill="#E9EFE4"/>' % path(p, True))
    for e in beaches:
        p = dedupe(pts(e, proj))
        if len(p) > 2 and visible(p):
            o.append('<path d="%s" fill="#EFE8D8"/>' % path(p, e["geometry"][0] == e["geometry"][-1]))
    for poly in ocean_polygon(coast, proj):
        o.append('<path d="%s" fill="#D3E3EC"/>' % path(dedupe([q for q in poly], False), True))

    # roads: casing then fill
    main_names = {"Linda Mar Boulevard", "California State Route 1", "California 1", "State Route 1", "Cabrillo Highway"}
    def is_main(t):
        return t.get("highway") in ("motorway", "trunk", "primary", "motorway_link", "trunk_link") or \
               t.get("name") in main_names or t.get("ref") in ("CA 1", "SR 1")
    minor, major = [], []
    for e in roads:
        p = dedupe(pts(e, proj))
        if len(p) < 2 or not visible(p): continue
        t = e["tags"]
        if t["highway"] in cfg.get("skip_hw", ()): continue
        (major if is_main(t) else minor).append((e, p))
    for group, cw, fw, cc, fc in ((minor, cfg["minor_c"], cfg["minor_w"], "#D9DEE1", "#FFFFFF"),
                                   (major, cfg["major_c"], cfg["major_w"], "#C9CFD3", "#F4F5F5")):
        d = " ".join(path(p) for _, p in group)
        if d:
            o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (d, cc, cw))
            o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (d, fc, fw))

    # creek
    main_creek, tribs = [], []
    for e in ways:
        p = dedupe(pts(e, proj))
        if len(p) < 2 or not visible(p): continue
        # main stem: mouth to Linda Mar Bridge (not the forks upstream of it)
        stem = e["tags"].get("name") in ("San Pedro Creek", "San Pedro Creek Middle Fork") and \
               min(g["lon"] for g in e["geometry"]) < -122.4786
        (main_creek if stem else tribs).append((e, p))
    if tribs and cfg["tribs"]:
        o.append('<path d="%s" fill="none" stroke="#A9CADD" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>'
                 % (" ".join(path(p) for _, p in tribs), cfg["trib_w"]))
    if main_creek:
        o.append('<path id="creek" d="%s" fill="none" stroke="#7FB0CC" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>'
                 % (" ".join(path(p) for _, p in main_creek), cfg["creek_w"]))
    o.append('</g>')

    # labels
    o.append('<g font-family="Inter, system-ui, sans-serif" font-size="%s" fill="#5B6B75" stroke="#F3F4F2" stroke-width="2.4" stroke-linejoin="round" paint-order="stroke">' % cfg["fs"])
    for l in cfg["labels"]:
        extra = ' font-style="italic" letter-spacing="1"' if l.get("italic") else ""
        if "path" in l:
            o.append('<defs><path id="%s" d="%s"/></defs>' % (l["id"], l["path"]))
            o.append('<text%s dy="%s"><textPath href="#%s" startOffset="50%%" text-anchor="middle">%s</textPath></text>' % (extra, l.get("dy", 2.8), l["id"], l["text"]))
        else:
            o.append('<text x="%.1f" y="%.1f"%s%s>%s</text>' % (l["x"], l["y"], extra,
                     ' text-anchor="%s"' % l["anchor"] if "anchor" in l else "", l["text"]))
    o.append('</g>')
    o.append('</svg>')
    svg = "\n".join(o)
    fn = os.path.join(OUT, name)
    open(fn, "w").write(svg)
    print(name, len(svg), "bytes;", len(main_creek), "creek ways,", len(tribs), "tribs,",
          len(minor), "minor,", len(major), "major roads")

def L(proj, *latlon):
    return "M" + " ".join("%.1f %.1f" % proj(la, lo) for la, lo in latlon)

def configs():
    ocean = dict(
        title="Street map of Linda Mar beach, Pacifica: Highway 1, Linda Mar Boulevard and the mouth of San Pedro Creek",
        minor_c=1.9, minor_w=1.1, major_c=3.8, major_w=2.6, creek_w=1.6, trib_w=0.8, tribs=True, fs=8,
        skip_hw=(), labels=LABELS_OCEAN)
    creek = dict(
        title="Street map of the lower San Pedro Creek valley, Pacifica, from Linda Mar Bridge to the beach",
        minor_c=1.9, minor_w=1.1, major_c=3.8, major_w=2.6, creek_w=2, trib_w=1.0, tribs=True, fs=8,
        skip_hw=("residential", "unclassified"), labels=LABELS_CREEK)
    return ocean, creek

# Label positions are in each map's own viewBox units (placed by eye against
# the rendered map; paths follow the road / creek they name).
LABELS_OCEAN = [
    dict(text="Pacific Ocean", x=48, y=34, anchor="middle", italic=True),
    dict(id="l1", text="Highway 1", path="M170 72 L198 37 L226 4"),
    dict(id="l2", text="Linda Mar Blvd", path="M124 142 L172 190"),
    dict(id="l3", text="San Pedro Creek", path="M80 133 L84 160 L86 196", dy=-4.5),
]
LABELS_CREEK = [
    dict(text="Pacific Ocean", x=36, y=14, anchor="middle", italic=True),
    dict(id="l1", text="Highway 1", path="M60 106 L52 125 L47 145 L45 158"),
    dict(id="l2", text="Linda Mar Blvd", path="M112 90 L145 110 L165 130 L175 145"),
]

def main():
    cache_dir = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="osm-")
    os.makedirs(cache_dir, exist_ok=True)
    data = fetch(os.path.join(cache_dir, "overpass.json"))
    co, cc = configs()
    build("map-ocean.svg", proj_ocean, co, data)
    build("map-creek.svg", proj_creek, cc, data)
    print("map-creek: x = (lon - %.5f) * %g ; y = (%.5f - lat) * %.6g" % (LON0, KX, LAT0, KY))
    for p in CREEK_PTS:
        print(p, "-> (%.1f, %.1f)" % proj_creek(*p))

if __name__ == "__main__":
    main()
