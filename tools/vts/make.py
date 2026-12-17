#!/usr/bin/env python3
"""Vessel Traffic Services -> vts/vts.json: call sign, VHF channels, area, source, date checked.
Only facts from official public sources (rules, national VTS pages, the ALRS entries the user sent); an area is given
only where the source states it (box, circle, polygon); otherwise 'at' = the VTS centre / sector reference point and
'area': null; 'at' only where the source names a point. Not for navigation."""
import json, os, re, time
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, '..', '..', 'vts', 'vts.json')
def ll(s):   # "29 45.00N 091 10.00W" -> [lon, lat]
    la, lah, lo, loh = re.match(r'\s*(\d+ [\d.]+)\s*([NS])\s+(\d+ [\d.]+)\s*([EW])', s).groups()
    d, m = la.split(); lat = (int(d) + float(m) / 60) * (1 if lah == 'N' else -1)
    d, m = lo.split(); lon = (int(d) + float(m) / 60) * (1 if loh == 'E' else -1)
    return [round(lon, 5), round(lat, 5)]
def box(s, n, w, e): return {'box': [ll('%s %s' % (s, w))[0], ll('%s %s' % (s, w))[1], ll('%s %s' % (n, e))[0], ll('%s %s' % (n, e))[1]]}
CFR = 'https://www.ecfr.gov/current/title-33/chapter-I/subchapter-P/part-161/subpart-A/section-161.12'
V = [
 # United States: 33 CFR 161.12(c) table (VTS call signs, designated frequencies, monitoring areas)
 dict(id='us-berwick', name='VTS Berwick Bay', country='US', call='Berwick Traffic', vhf=['Ch 11'], src=CFR,
      area=box('29 37.00N', '29 45.00N', '091 18.00W', '091 10.00W'), at=None),
 dict(id='us-buzzards', name='VTS Buzzards Bay (VMRS)', country='US', call='Buzzards Bay Control', vhf=['Ch 11'], src=CFR,
      area=None, at=ll('41 23.48N 071 02.50W'), note='Buzzards Bay east and north of the line to Buzzards Bay Entrance Light and Cuttyhunk, incl. Cape Cod Canal'),
 dict(id='us-houston', name='VTS Houston-Galveston', country='US', call='Houston Traffic', vhf=['Ch 11 north of Exxon Dock 1', 'Ch 12 south of it', 'Ch 5A sailing plans'], src=CFR,
      area=box('29 00.00N', '29 49.00N', '095 20.00W', '094 20.00W'), at=None),
 dict(id='us-lalb', name='VTS Los Angeles-Long Beach (VMRS)', country='US', call='San Pedro Traffic', vhf=['Ch 14'], src=CFR,
      area={'circle': [ll('33 42.30N 118 17.60W'), 25]}, at=None, note='within 25 NM of Point Fermin Light'),
 dict(id='us-louisville', name='VTS Louisville', country='US', call='Louisville Traffic', vhf=['Ch 13'], src=CFR, area=None, at=None,
      note='Ohio River, McAlpine Locks (mile 606) - Twelve Mile Island (mile 593), only at McAlpine upper pool 13.0 ft or higher'),
 dict(id='us-lmr', name='VTS Lower Mississippi River', country='US', call='New Orleans Traffic', vhf=['Ch 11 below Saxonholm Light (86.0 AHP) to SW Pass + 12 NM round SW Pass Entrance Light', 'Ch 12 between 86.0 and 109.0 AHP', 'Ch 5A 109.0 to 254.5 AHP'], src=CFR,
      area={'circle': [ll('28 54.30N 089 25.70W'), 12]}, at=None, note='circle = the sea approach only; river sectors by mile'),
 dict(id='us-newyork', name='VTS New York', country='US', call='New York Traffic', vhf=['Ch 14 Lower/Upper Bay, Hudson to Holland Tunnel, Kill Van Kull', 'Ch 12 Raritan Bay, Arthur Kill, East River above Brooklyn Bridge; at anchor', 'Ch 11 sailing plans'], src=CFR,
      area=None, at=ll('40 43.70N 074 01.60W'), note='point = Holland Tunnel ventilator shaft (in the rule); Lower New York Bay and connected waters to Throgs Neck Bridge'),
 dict(id='us-portarthur', name='VTS Port Arthur', country='US', call='Port Arthur Traffic', vhf=['Ch 1A Sabine Pass, Sabine Bank and Outer Bar channels, offshore fairway', 'Ch 65A Neches / Sabine rivers', 'Ch 73 Calcasieu (monitoring not required)'], src=CFR,
      area=None, at=None, note='Sabine-Neches waterway and approaches'),
 dict(id='us-pws', name='VTS Prince William Sound', country='US', call='Valdez Traffic', vhf=['Ch 13'], src=CFR,
      area=box('60 00.00N', '61 05.00N', '147 20.00W', '146 30.00W'), at=None, note='plus all navigable waters of Port Valdez'),
 dict(id='us-pugetsound', name='VTS Puget Sound (Cooperative VTS)', country='US', call='Seattle Traffic', vhf=['Ch 14 Puget Sound south of Admiralty Inlet', 'Ch 5A Strait of Juan de Fuca east of 124 40W, San Juan Islands'], src=CFR,
      area=None, at=ll('48 17.88N 123 14.10W'), note='point = a boundary corner in the rule; with Victoria Traffic (Ch 11, Haro Strait, Boundary Pass, Strait of Georgia) and Prince Rupert Traffic (Ch 74, west of 124 40W)'),
 dict(id='us-sf', name='VTS San Francisco', country='US', call='San Francisco Traffic', vhf=['Ch 14 Offshore Precautionary Area, Golden Gate, the Bay', 'Ch 12 within 38 NM of Mt Tamalpais outside it'], src=CFR,
      area={'circle': [ll('37 55.80N 122 34.60W'), 38]}, at=None),
 dict(id='us-stmarys', name='VTS St. Marys River', country='US', call='Soo Traffic', vhf=['Ch 12'], src=CFR,
      area=None, at=None, note='De Tour Reef Light (45 57.0N) to Ile Parisienne Light (46 38.7N), not St. Marys Falls Canal'),
 # Spain: ALRS entry sent by the user (17 Dec 2026)
 dict(id='es-gata', name='VTS Cabo de Gata (SASEMAR Almeria)', country='ES', call='Gata Trafico', vhf=['Ch 16', 'Ch 11'], src='ALRS; https://www.salvamentomaritimo.es/conocenos/nuestra-actividad/controlamos-el-trafico-maritimo',
      area=None, at=ll('36 43.00N 002 12.00W'), note='voluntary GATREP for ships using the Cabo de Gata TSS; report 3 NM before entering'),
]
for v in V: v.setdefault('checked', time.strftime('%Y-%m-%d')); v.setdefault('note', '')
json.dump({'version': time.strftime('%Y-%m-%d'), 'about': 'Vessel Traffic Services: call sign, VHF, area where the source states one. Not for navigation.', 'vts': V},
          open(OUT, 'w'), indent=1, ensure_ascii=False)
print(len(V), 'VTS')
