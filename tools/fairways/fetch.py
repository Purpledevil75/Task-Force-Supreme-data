#!/usr/bin/env python3
"""Fairway centre lines for the route network.
Norway: Kystverket "Hovedled og biled" (main and secondary fairways, NLOD 2.0), the GML in EPSG:4258.
USA (+ Canadian connecting waters): USACE / BTS National Waterway Network, inland and harbour channels (geo class I) of
  commercial use with a controlling depth of 20 ft or more (public domain).
Baltic: HELCOM deep water route and recommended route centre lines, digitised from the Mariners' Routeing Guide for the
  Baltic Sea (free use, source cited).
Writes fairways/fairways.json: {source, license, lines:[{s:'NO'|'US'|'HELCOM', t, d?, c:[[lon,lat],...]}]} simplified to ~100 m."""
import io, json, os, re, sys, zipfile, urllib.request, math, datetime
import xml.etree.ElementTree as ET, subprocess, glob, tempfile, urllib.parse
UA = 'TaskForceSupreme-data/1.0 (+https://github.com/Purpledevil75/Task-Force-Supreme-data)'
NO_URL = 'https://nedlasting.geonorge.no/geonorge/Samferdsel/HovedledBiled/GML/Samferdsel_0000_Norge_4258_HovedledBiled_GML.zip'

def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=300) as r: return r.read()

def dp(pts, tol):
    if len(pts) < 3: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop(); (ax, ay), (bx, by) = pts[a], pts[b]; c = math.cos(math.radians((ay + by) / 2))
        dx, dy = (bx - ax) * c, by - ay; L = math.hypot(dx, dy); best, bi = -1, -1
        for i in range(a + 1, b):
            px, py = (pts[i][0] - ax) * c, pts[i][1] - ay
            d = abs(px * dy - py * dx) / L if L > 0 else math.hypot(px, py)
            if d > best: best, bi = d, i
        if best > tol: keep[bi] = True; st += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]

def norway():
    z = zipfile.ZipFile(io.BytesIO(get(NO_URL))); names = z.namelist(); print('zip', names)
    lines, kinds = [], {}
    for n in names:
        if not n.lower().endswith('.gml'): continue
        cur_t = None
        for ev, el in ET.iterparse(io.BytesIO(z.read(n)), events=('end',)):
            tag = el.tag.split('}')[-1]
            if tag.lower() in ('farledtype', 'ledtype', 'type') and el.text: cur_t = el.text.strip()
            if tag == 'posList' and el.text:
                v = [float(x) for x in el.text.split()]
                pts = list(zip(v[0::2], v[1::2]))
                if pts and pts[0][0] > 50 and pts[0][1] < 40: pts = [(b, a) for a, b in pts]   # EPSG:4258 in GML: lat, lon
                el.attrib['_pts'] = '1'; lines.append([pts, None])
            if tag in ('featureMember', 'member') or tag.endswith('Farled') or tag in ('Hovedled', 'Biled'):
                for L in lines:
                    if L[1] is None: L[1] = cur_t
                cur_t = None; el.clear()
    out = []
    for pts, t in lines:
        s = dp(pts, 0.0009)   # ~100 m
        if len(s) < 2: continue
        k = 'H' if t and t.lower().startswith('hoved') else 'B'
        kinds[k] = kinds.get(k, 0) + 1
        out.append({'s': 'NO', 't': k, 'c': [[round(x, 5), round(y, 5)] for x, y in s]})
    print('norway lines', len(out), kinds, 'points', sum(len(l['c']) for l in out))
    return out

NWN = 'https://services5.arcgis.com/HDRa0B57OVrv2E1q/ArcGIS/rest/services/Navigable_Waterway_Network_Lines/FeatureServer/0/query'
NWN_MIN_FT = 20

def usa():
    where = "geo_class='I' AND ctrl_depth>=%d AND func_class IN ('S','B','D')" % NWN_MIN_FT
    out, off = [], 0
    while True:
        q = urllib.parse.urlencode({'where': where, 'outFields': 'linkname,ctrl_depth,wtwy_type', 'outSR': 4326, 'f': 'geojson',
                                    'resultOffset': off, 'resultRecordCount': 1000, 'orderByFields': 'objectid'})
        F = json.loads(get(NWN + '?' + q)).get('features', [])
        for f in F:
            g = f.get('geometry') or {}; a = f['properties']
            parts = g.get('coordinates', []) if g.get('type') == 'MultiLineString' else [g.get('coordinates', [])]
            for pts in parts:
                s = dp([tuple(p[:2]) for p in pts], 0.0009)
                if len(s) >= 2:
                    out.append({'s': 'US', 't': 'W%s' % a.get('wtwy_type'), 'd': round(a['ctrl_depth'] * 0.3048, 1), 'n': (a.get('linkname') or '').strip()[:40],
                                'c': [[round(x, 5), round(y, 5)] for x, y in s]})
        if len(F) < 1000: break
        off += 1000
    print('usa lines', len(out), 'points', sum(len(l['c']) for l in out))
    return out

# downloaded by hand from https://maps.helcom.fi/website/MADS/download/?id=c10d49f9-142d-46af-bb65-0a5291d7939f
# (the page asks to accept the conditions of use) and kept in the repository
HELCOM_ZIP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs', 'helcom_deepwater.zip')

def helcom():
    import shapefile
    from pyproj import CRS, Transformer
    if not os.path.exists(HELCOM_ZIP): print('helcom: no', HELCOM_ZIP, '- skipped'); return []
    z = zipfile.ZipFile(HELCOM_ZIP); d = tempfile.mkdtemp(); z.extractall(d)
    out = []
    for shp in glob.glob(d + '/**/*.shp', recursive=True):
        prj = shp[:-4] + '.prj'
        tr = Transformer.from_crs(CRS.from_wkt(open(prj).read()), 4326, always_xy=True) if os.path.exists(prj) else None
        r = shapefile.Reader(shp); names = [f[0] for f in r.fields[1:]]; print('helcom', os.path.basename(shp), names, len(r))
        for sr in r.iterShapeRecords():
            a = dict(zip(names, sr.record)); zt = a.get('ZONE_TYPE', a.get('Zone_type'))
            if zt not in (1, 4, '1', '4'): continue      # 1 deep water route centre line, 4 recommended route centre
            pts = sr.shape.points; ps = list(sr.shape.parts) + [len(pts)]
            for i in range(len(ps) - 1):
                seg = pts[ps[i]:ps[i + 1]]
                if tr: seg = [tr.transform(x, y) for x, y in seg]
                s = dp(seg, 0.0009)
                if len(s) >= 2: out.append({'s': 'HELCOM', 't': 'DW' if int(zt) == 1 else 'RR', 'c': [[round(x, 5), round(y, 5)] for x, y in s]})
    print('helcom lines', len(out))
    return out

FI_WFS = 'https://avoinapi.vaylapilvi.fi/vaylatiedot/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=vesivaylatiedot:vesivaylat_vl%d&outputFormat=application/json&srsName=EPSG:4326'
def finland():
    """Finland: merchant fairways of the Finnish Transport Infrastructure Agency (Väylävirasto) fairway register, classes
    VL1 (main) and VL2 (2nd class), CC BY 4.0. The open WFS answers 500 to cloud runners, so the GeoJSON is kept in
    fairways/fi/ (downloaded from the WFS on 2026-12-23) and the live service is tried first."""
    out = []
    for k in (1, 2):
        d = None
        try: d = json.loads(get(FI_WFS % k))
        except Exception as e: print('FI live', k, repr(e)[:120])
        if not d or not d.get('features'): d = json.load(open('fairways/fi/vesivaylat_vl%d.json' % k))
        for f in d['features']:
            g, p = f.get('geometry'), f.get('properties') or {}
            if not g: continue
            L = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']] if g['type'] == 'LineString' else []
            dep = p.get('mitoitussyvays')
            try: dep = float(str(dep).replace(',', '.')) if dep not in (None, '') else None
            except ValueError: dep = None
            for c in L:
                s = dp(c, 0.0009)
                if len(s) >= 2:
                    o = {'s': 'FI', 't': 'VL%d' % k, 'n': (p.get('nimifi') or '')[:40], 'c': [[round(x, 5), round(y, 5)] for x, y in s]}
                    if dep: o['d'] = dep
                    out.append(o)
    print('finland lines', len(out))
    return out

EE_WFS = ('https://inspire.geoportaal.ee/geoserver/TN_veetransport/wfs?service=WFS&version=2.0.0&request=GetFeature&srsName=EPSG:4326'
          '&outputFormat=application/json&typeNames=TN_veetransport:TN.WaterTransportNetwork.WaterwayLink&count=1000&startIndex=%d')

def estonia():
    """Estonia: waterway links of the Estonian aids-to-navigation register (Transpordiamet, INSPIRE TN-W, Maa- ja
    Ruumiamet). The register gives no class or depth, so the raw lines are kept in fairways/ee/waterwaylink.json and the
    merchant ones are picked with GEBCO depth along each line (fairways/ee/merchant.json, made where GEBCO is at hand)."""
    feats, i = [], 0
    try:
        while True:
            d = json.loads(get(EE_WFS % i)); f = d.get('features') or []; feats += f
            if len(f) < 1000: break
            i += 1000
        if feats:
            os.makedirs('fairways/ee', exist_ok=True)
            json.dump({'type': 'FeatureCollection', 'source': 'Transpordiamet, Eesti navigatsioonimärkide andmekogu (INSPIRE TN-W, Maa- ja Ruumiamet)',
                       'fetched': datetime.date.today().isoformat(), 'features': feats}, open('fairways/ee/waterwaylink.json', 'w'), separators=(',', ':'))
    except Exception as e: print('EE live', repr(e)[:160])
    print('estonia raw', len(feats))
    try: return json.load(open('fairways/ee/merchant.json'))['lines']
    except Exception: return []

NL_FIS = 'https://geo.rijkswaterstaat.nl/arcgis/rest/services/GDR/fis_vnds/MapServer/54/query?where=1%%3D1&outFields=name,minimaldepthlowerlimit,referencelevel&outSR=4326&f=geojson&resultOffset=%d&resultRecordCount=1000'
def netherlands():
    """Netherlands: fairway depths of the Rijkswaterstaat Fairway Information Services network (FIS-VNDS, layer
    'vaarwegdiepte', CC-0). Each line is a fairway section with its least maintained depth; the sections of 6 m and more
    are the seagoing ones (Nieuwe Waterweg, Noordzeekanaal, Westerschelde, Eems...), the barge network stays out."""
    out, off = [], 0
    while True:
        d = json.loads(get(NL_FIS % off)); F = d.get('features') or []
        for f in F:
            g, p = f.get('geometry'), f.get('properties') or {}
            dep = p.get('minimaldepthlowerlimit')
            if not g or dep is None or dep < 6: continue
            L = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']] if g['type'] == 'LineString' else []
            for c in L:
                sc = dp(c, 0.0009)
                if len(sc) >= 2: out.append({'s': 'NL', 't': 'FIS', 'n': (p.get('name') or '')[:40], 'd': round(dep, 1), 'c': [[round(x, 5), round(y, 5)] for x, y in sc]})
        if len(F) < 1000: break
        off += 1000
    print('netherlands lines', len(out))
    return out

FR_WFS = ('https://services.data.shom.fr/INSPIRE/wfs?service=WFS&version=2.0.0&request=GetFeature&srsName=EPSG:4326&outputFormat=application/json'
          '&typeNames=REGLEMENTATION_NAVIGATION_BDD_WFS:%s&count=1000&startIndex=%d&sortBy=pgid')   # paging needs a sort order
def france():
    """France: recommended tracks (RECTRC) and navigation / leading lines (NAVLNE) of the Shom product
    'Reglementation - Navigation' (S-57 objects, Licence Ouverte 2.0 Etalab; source: Shom). The tracks of port
    approaches and channels the charts show, French EEZ including overseas."""
    out = []
    for layer, t in (('rectrc_line', 'RT'), ('navlne_line', 'NL')):
        i = 0
        while True:
            d = json.loads(get(FR_WFS % (layer, i))); F = d.get('features') or []
            for f in F:
                g, p = f.get('geometry'), f.get('properties') or {}
                if not g: continue
                L = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']] if g['type'] == 'LineString' else []
                for c in L:
                    if len(c) >= 2:
                        o = {'s': 'FR', 't': t, 'c': [[round(x, 5), round(y, 5)] for x, y in c]}
                        if p.get('objnam'): o['n'] = p['objnam'][:40]
                        if p.get('drval1'): o['d'] = p['drval1']
                        out.append(o)
            if len(F) < 1000: break
            i += 1000
    print('france lines', len(out))
    return out

if __name__ == '__main__':
    L = norway()
    for f in (usa, helcom, finland, estonia, france):   # netherlands(): the FIS network is the inland one (5 m at most), not used
        try: L += f()
        except Exception as e: print('FAILED', f.__name__, repr(e))
    os.makedirs('fairways', exist_ok=True)
    json.dump({'source': 'NO: Kystverket, Hovedled og biled; US: USACE / BTS National Waterway Network (NTAD); HELCOM: deep water and recommended routes (Mariners Routeing Guide for the Baltic Sea); FI: Väylävirasto fairway register, merchant fairways VL1/VL2; FR: Shom recommended tracks and leading lines; EE: Transpordiamet aids-to-navigation register waterway links, merchant ones picked by GEBCO depth',
               'license': 'NO: NLOD 2.0; US: public domain; HELCOM: free use with source cited; FI: CC BY 4.0 (Väylävirasto); EE: Transpordiamet / Maa- ja Ruumiamet open data, source cited; FR: Shom, Reglementation - Navigation, Licence Ouverte 2.0', 'built': datetime.date.today().isoformat(), 'lines': L},
              open('fairways/fairways.json', 'w'), separators=(',', ':'))
    print('size', os.path.getsize('fairways/fairways.json'))
