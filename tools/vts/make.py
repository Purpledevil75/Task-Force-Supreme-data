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
def dms(s):   # "34 37 17.7N 135 03 54.7E" -> [lon, lat]
    a = re.match(r'\s*(\d+) (\d+) ([\d.]+)([NS]) (\d+) (\d+) ([\d.]+)([EW])', s).groups()
    lat = (int(a[0]) + int(a[1]) / 60 + float(a[2]) / 3600) * (1 if a[3] == 'N' else -1)
    lon = (int(a[4]) + int(a[5]) / 60 + float(a[6]) / 3600) * (1 if a[7] == 'E' else -1)
    return [round(lon, 5), round(lat, 5)]
def box(s, n, w, e): return {'box': [ll('%s %s' % (s, w))[0], ll('%s %s' % (s, w))[1], ll('%s %s' % (n, e))[0], ll('%s %s' % (n, e))[1]]}
CFR = 'https://www.ecfr.gov/current/title-33/chapter-I/subchapter-P/part-161/subpart-A/section-161.12'
V = [
 # United States: 33 CFR 161.12(c) table (VTS call signs, designated frequencies, monitoring areas)
 dict(id='us-berwick', name='VTS Berwick Bay', country='US', call='Berwick Traffic', vhf=['Ch 11'], src=CFR,
      area=box('29 37.00N', '29 45.00N', '091 18.00W', '091 10.00W'), at=None),
 dict(id='us-buzzards', ports=['USNBD'], name='VTS Buzzards Bay (VMRS)', country='US', call='Buzzards Bay Control', vhf=['Ch 11'], src=CFR,
      area=None, at=ll('41 23.48N 071 02.50W'), note='Buzzards Bay east and north of the line to Buzzards Bay Entrance Light and Cuttyhunk, incl. Cape Cod Canal'),
 dict(id='us-houston', name='VTS Houston-Galveston', country='US', call='Houston Traffic', vhf=['Ch 11 north of Exxon Dock 1', 'Ch 12 south of it', 'Ch 5A sailing plans'], src=CFR,
      area=box('29 00.00N', '29 49.00N', '095 20.00W', '094 20.00W'), at=None),
 dict(id='us-lalb', name='VTS Los Angeles-Long Beach (VMRS)', country='US', call='San Pedro Traffic', vhf=['Ch 14'], src=CFR,
      area={'circle': [ll('33 42.30N 118 17.60W'), 25]}, at=None, note='within 25 NM of Point Fermin Light'),
 dict(id='us-louisville', name='VTS Louisville', country='US', call='Louisville Traffic', vhf=['Ch 13'], src=CFR, area=None, at=None,
      note='Ohio River, McAlpine Locks (mile 606) - Twelve Mile Island (mile 593), only at McAlpine upper pool 13.0 ft or higher'),
 dict(id='us-lmr', name='VTS Lower Mississippi River', country='US', call='New Orleans Traffic', vhf=['Ch 11 below Saxonholm Light (86.0 AHP) to SW Pass + 12 NM round SW Pass Entrance Light', 'Ch 12 between 86.0 and 109.0 AHP', 'Ch 5A 109.0 to 254.5 AHP'], src=CFR,
      area={'circle': [ll('28 54.30N 089 25.70W'), 12]}, at=None, note='circle = the sea approach only; river sectors by mile'),
 dict(id='us-newyork', ports=['USNYC','USEWR'], name='VTS New York', country='US', call='New York Traffic', vhf=['Ch 14 Lower/Upper Bay, Hudson to Holland Tunnel, Kill Van Kull', 'Ch 12 Raritan Bay, Arthur Kill, East River above Brooklyn Bridge; at anchor', 'Ch 11 sailing plans'], src=CFR,
      area=None, at=ll('40 43.70N 074 01.60W'), note='point = Holland Tunnel ventilator shaft (in the rule); Lower New York Bay and connected waters to Throgs Neck Bridge'),
 dict(id='us-portarthur', ports=['USPOA','USBPT','USORG','USSAB','USLCH'], name='VTS Port Arthur', country='US', call='Port Arthur Traffic', vhf=['Ch 1A Sabine Pass, Sabine Bank and Outer Bar channels, offshore fairway', 'Ch 65A Neches / Sabine rivers', 'Ch 73 Calcasieu (monitoring not required)'], src=CFR,
      area=None, at=None, note='Sabine-Neches waterway and approaches'),
 dict(id='us-pws', name='VTS Prince William Sound', country='US', call='Valdez Traffic', vhf=['Ch 13'], src=CFR,
      area=box('60 00.00N', '61 05.00N', '147 20.00W', '146 30.00W'), at=None, note='plus all navigable waters of Port Valdez'),
 dict(id='us-pugetsound', ports=['USSEA','USTIW'], name='VTS Puget Sound (Cooperative VTS)', country='US', call='Seattle Traffic', vhf=['Ch 14 Puget Sound south of Admiralty Inlet', 'Ch 5A Strait of Juan de Fuca east of 124 40W, San Juan Islands'], src=CFR,
      area=None, at=ll('48 17.88N 123 14.10W'), note='point = a boundary corner in the rule; with Victoria Traffic (Ch 11, Haro Strait, Boundary Pass, Strait of Georgia) and Prince Rupert Traffic (Ch 74, west of 124 40W)'),
 dict(id='us-sf', name='VTS San Francisco', country='US', call='San Francisco Traffic', vhf=['Ch 14 Offshore Precautionary Area, Golden Gate, the Bay', 'Ch 12 within 38 NM of Mt Tamalpais outside it'], src=CFR,
      area={'circle': [ll('37 55.80N 122 34.60W'), 38]}, at=None),
 dict(id='us-stmarys', name='VTS St. Marys River', country='US', call='Soo Traffic', vhf=['Ch 12'], src=CFR,
      area=None, at=None, note='De Tour Reef Light (45 57.0N) to Ile Parisienne Light (46 38.7N), not St. Marys Falls Canal'),
 # Canada: Radio Aids to Marine Navigation 2026, Part 3 (incorporated by the VTS Zones Regulations, SOR/2025-275)
 dict(id='ca-victoria', ports=['CAVAN','CAVIC','CANWE'], name='MCTS Victoria (VTS zones)', country='CA', call='Victoria Traffic', vhf=['Ch 11 Haro Strait, Boundary Pass, Strait of Georgia (sector 1)', 'Ch 74 Fraser River (sector 2)', 'Ch 12 Vancouver, Howe Sound, Burrard Inlet (sector 3)', 'Ch 71 north of Ballenas - Cottam Point to Cape Caution (sector 4)'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html',
      area=None, at=None, note='Seattle Traffic Ch 5A in Juan de Fuca (Cooperative VTS)'),
 dict(id='ca-princerupert', ports=['CAPRR'], name='MCTS Prince Rupert (VTS zones)', country='CA', call='Prince Rupert Traffic', vhf=['Ch 74 west coast of Vancouver Island and Juan de Fuca approaches (124 40W - 125 15W, north of 48 00N)', 'Ch 11 Cape Caution - Cape Scott - Triangle Island', 'Ch 71 Bareside Point - Dixon Entrance'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None),
 dict(id='ca-placentia', ports=['CACBC'], name='VTS Placentia Bay', country='CA', call='Placentia Traffic', vhf=['Ch 14 outer bay (sector 1)', 'Ch 12 inner bay (sector 2)'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None),
 dict(id='ca-stjohns', ports=['CASJF'], name="VTS St. John's", country='CA', call="St. John's Traffic", vhf=['Ch 11'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None, note="Cape St. Francis to Bull Head, incl. the port of St. John's"),
 dict(id='ca-portauxbasques', ports=['CAPBQ'], name='VTS Port aux Basques', country='CA', call='Port aux Basques Traffic', vhf=['Ch 11'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None, note='Cape Ray to Rose Blanche Point'),
 dict(id='ca-halifax', ports=['CAHAL'], name='VTS Halifax Harbour and Approaches', country='CA', call='Halifax Traffic', vhf=['Ch 14 approaches (sector 1)', 'Ch 12 inner harbour and Bedford Basin (sector 2)'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None),
 dict(id='ca-canso', ports=['CAPTU','CAPHW'], name='VTS Strait of Canso and Eastern Approaches', country='CA', call='Canso Traffic', vhf=['Ch 14'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None, note='Canso Canal north lock to Cape Canso'),
 dict(id='ca-northumberland', ports=['CACHA'], name='VTS Northumberland Strait (AIS only)', country='CA', call='Northumberland Traffic', vhf=['Ch 12'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None),
 dict(id='ca-fundy', ports=['CASJB'], name='VTS Bay of Fundy', country='CA', call='Fundy Traffic', vhf=['Ch 14 outer zone Chebogue Point - Canada/US boundary (sector 1)', 'Ch 12 central Fundy and Saint John (sector 2)', 'Ch 71 upper Fundy (sector 3)'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None),
 dict(id='ca-escoumins', ports=['CABCO','CASAG'], name='MCTS Les Escoumins (St. Lawrence)', country='CA', call='Escoumins Traffic', vhf=['Ch 14 66 00W to Pointe Manicouagan (sector 1)', 'Ch 9 Pointe Manicouagan to Ile Blanche, Saguenay (sector 2)'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None),
 dict(id='ca-quebec', ports=['CAQUE','CATRR','CASOR','CAMTR'], name='MCTS Quebec (St. Lawrence)', country='CA', call='Quebec Traffic', vhf=['Ch 12 Ile Blanche to St-Nicolas (sector 3)', 'Ch 13 St-Nicolas to Tracy (sector 4)', 'Ch 10 Tracy to the port of Montreal (sector 5)'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None),
 dict(id='ca-belleisle', name='VTS Strait of Belle Isle (voluntary, AIS only)', country='CA', call='Belle Isle Traffic', vhf=['Ch 14'], src='https://www.canada.ca/en/canadian-coast-guard/corporate/publications/radio-aids-marine-navigation/vessel-traffic-services.html', area=None, at=None),
 # Netherlands / Belgium: Staatscourant 2026-8272 (Rotterdam VHF procedure, 18 May 2026), Rijkswaterstaat, Port of Amsterdam
 # VTS directive 2.0 (2025), Netherlands Hydrographic Service BaZ planning chart (Belgian coast)
 dict(id='nl-rotterdam', ports=['NLRTM'], name='VTS Rotterdam (Hoek van Holland)', country='NL', call='Maas Approach / Pilot Maas / Maas Entrance', vhf=['Ch 1 Maas Approach (from sea, TSS Maas West Outer, Eurogeul, Maas Northwest)', 'Ch 2 Pilot Maas', 'Ch 3 Maas Entrance', 'Ch 11 Harbour Coordination Centre'], src='https://zoek.officielebekendmakingen.nl/stcrt-2026-8272-n1.odt',
      area=None, at=None, note='report on arrival from sea on Ch 1; English primary in the three sea sectors'),
 dict(id='nl-ijmuiden', ports=['NLIJM','NLAMS'], name='VTS IJmuiden / North Sea Canal', country='NL', call='IJmuiden Approach', vhf=['Ch 7 IJmuiden Approaches', 'Ch 22 IJmuiden locks', 'Ch 68 traffic information', 'Ch 4 Westhaven, Ch 5 Stad (Amsterdam)'], src='https://www.portofamsterdam.com/en/shipping/vhf-channels',
      area=None, at=None),
 dict(id='nl-denhelder', ports=['NLDHR'], name='VTS Den Helder / Off Texel', country='NL', call='Den Helder Traffic / Off Texel', vhf=['Ch 62 VTS Den Helder', 'Ch 63 VTS Off Texel'], src='https://www.rijkswaterstaat.nl/over-ons/onze-organisatie/organisatiestructuur/verkeer-en-watermanagement/verkeerscentrale-den-helder',
      area=None, at=None),
 dict(id='be-coast', ports=['BEZEE','BEOST'], name='VTS Belgian coast and Scheldt approaches', country='BE', call='Traffic Centre Wandelaar / Zeebrugge / Steenbank', vhf=['Ch 65 Wandelaar', 'Ch 69 Zeebrugge', 'Ch 64 Steenbank', 'WETREP Ch 16/67'], src='Netherlands Hydrographic Service, BaZ planning chart; OSM calling-in points',
      area=None, at=None, note='check against the Belgian Maritime Notices before use'),
 # Norway: Kystverket, Contact the VTS service; areas defined in Kystverket's charts (Kystinfo), not copied here
 dict(id='no-horten', ports=['NOOSL'], name='Horten VTS (Oslofjord)', country='NO', call='Horten VTS', vhf=['Ch 19 inner Oslofjord', 'Ch 18 outer Oslofjord'], src='https://kystverket.no/en/navigation-and-monitoring/vts---vessel-traffic-service/contact-the-vts-service', area=None, at=None, note='Faerder to Oslo'),
 dict(id='no-brevik', ports=['NOBVK','NOPOR'], name='Brevik VTS (Grenland)', country='NO', call='Brevik VTS', vhf=['Ch 80'], src='https://kystverket.no/en/navigation-and-monitoring/vts---vessel-traffic-service/contact-the-vts-service', area=None, at=None),
 dict(id='no-kvitsoy', ports=['NOSVG'], name='Kvitsoy VTS (Rogaland)', country='NO', call='Kvitsoy VTS', vhf=['Ch 19 area north', 'Ch 18 area south'], src='https://kystverket.no/en/navigation-and-monitoring/vts---vessel-traffic-service/contact-the-vts-service', area=None, at=None, note='Bomlafjord to the Jaeren shoal'),
 dict(id='no-fedje', ports=['NOBGO','NOMON'], name='Fedje VTS (Bergen approaches)', country='NO', call='Fedje VTS', vhf=['Ch 80 area north', 'Ch 71 area south'], src='https://kystverket.no/en/navigation-and-monitoring/vts---vessel-traffic-service/contact-the-vts-service', area=None, at=None, note='Sognesjoen to Marstein'),
 dict(id='no-kinn', ports=['NOFRO','NOMAY'], name='Kinn VTS area (Floro - Maloy)', country='NO', call='Kinn VTS', vhf=['Ch 18'], src='https://kystverket.no/en/navigation-and-monitoring/vts---vessel-traffic-service/contact-the-vts-service', area=None, at=None),
 dict(id='no-nor', name='NOR VTS (Vardo; routeing outside the coast, tankers and risk ships)', country='NO', call='NOR VTS', vhf=['Ch 16'], src='https://kystverket.no/en/navigation-and-monitoring/vts---vessel-traffic-service/contact-the-vts-service', area=None, at=None),
 # Sweden: Sjofartsverket (Goteborg list of radio signals; Sound VTS contact page)
 dict(id='se-goteborg', ports=['SEGOT'], name='VTS Goteborg', country='SE', call='VTS Goteborg', vhf=['Ch 13'], src='https://www-n.sjofartsverket.se/globalassets/tjanster/lotsning/lo-goteborg/list-of-radiosignals-got.pdf',
      area=None, at=None, note='mandatory, all ships over 300 GT; departure from berth or anchorage only with VTS permission; Gota alv north of the bridge Ch 9'),
 dict(id='se-sound', srs='soundrep', name='Sound VTS (Oresund, SOUNDREP)', country='SE', call='Sound VTS', vhf=['Ch 73 sector 1 (north)', 'Ch 71 sector 2 (south)'], src='https://sjofartsverket.se/en/services/maritime-traffic-information/soundrep/contact/',
      area=None, at=None, note='joint Swedish / Danish VTS; area = SOUNDREP in the reporting systems'),
 # Finland: Fintraffic Masters' Guide
 dict(id='fi-helsinki', ports=['FIHEL','FIINK','FIKNT','FISKV'], name='Helsinki VTS', country='FI', call='Helsinki VTS', vhf=['Ch 71 sector 1 (Helsinki)', 'Ch 9 sector 2 (Porkkala, Inkoo, Kantvik)'], src='https://mastersguide.fintraffic.fi/en/print/pdf/node/62',
      area=None, at=None, note='Helsinki Traffic = GOFREP (international waters), see reporting systems'),
 dict(id='fi-archipelago', ports=['FITKU','FINLI','FIMHQ','FIUKI'], name='Archipelago VTS (Turku, Naantali, Aland approaches)', country='FI', call='Archipelago VTS', vhf=['Ch 71'], src='https://mastersguide.fintraffic.fi/en/print/pdf/node/65',
      area=None, at=None),
 # Sweden: Transportstyrelsen TSFS 2026:60 (VTS areas, call signs, VHF; boundaries in the regulation, not copied here)
 dict(id='se-lulea', ports=['SELLA'], name='VTS Lulea', country='SE', call='VTS Lulea', vhf=['Ch 14'], src='https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf',
      area=None, at=ll('65 22.68N 022 30.90E'), note='point = racon Grillklippan (arc centre in the regulation); Lulea approaches'),
 dict(id='se-oregrund', ports=['SEFOR'], name='VTS area Oregrund', country='SE', call='VTS Stockholm', vhf=['Ch 73'], src='https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf',
      area=None, at=None, note='Oregrundsgrepen; Forsmark is a boundary point in the regulation'),
 dict(id='se-stockholm', ports=['SESTO'], name='VTS area Stockholm', country='SE', call='VTS Stockholm', vhf=['Ch 73'], src='https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf',
      area=None, at=None, note='Stockholm archipelago fairways to Hammarbyslussen / Strommen'),
 dict(id='se-landsort', ports=['SENYN'], name='VTS area Landsort', country='SE', call='VTS Sodertalje', vhf=['Ch 68'], src='https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf',
      area=None, at=None, note='Landsort approach and Nynashamn'),
 dict(id='se-malaren', ports=['SESOE','SEVST','SEKOG'], name='VTS area Malaren (Sodertalje canal and Lake Malaren)', country='SE', call='VTS Sodertalje', vhf=['Ch 68'], src='https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf',
      area=None, at=None),
 dict(id='se-braviken', ports=['SENRK','SEOXE'], name='VTS area Braviken (Oxelosund, Norrkoping)', country='SE', call='VTS Oxelosund', vhf=['Ch 9'], src='https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf',
      area=None, at=None),
 dict(id='se-marstrand', ports=['SEUDD'], name='VTS area Marstrand', country='SE', call='VTS Marstrand', vhf=['Ch 14'], src='https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf',
      area=None, at=None, note='Marstrand, Hakefjorden / Askerofjorden to Uddevalla'),
 dict(id='se-lysekil', ports=['SELYS','SEBRO'], name='VTS area Lysekil', country='SE', call='VTS Lysekil', vhf=['Ch 14'], src='https://www.transportstyrelsen.se/TSFS/TSFS%202026_60.pdf',
      area=None, at=None, note='Lysekil, Brofjorden approach'),
 # Finland: Fintraffic Masters' Guide (six VTS areas on the coast + Saimaa)
 dict(id='fi-bothnia', ports=['FITOR','FIKEM','FIOUL','FIRAA','FIKOK','FIPRS','FIKJO'], name='Bothnia VTS (Bay of Bothnia, Ritgrund - Tornio)', country='FI', call='Bothnia VTS', vhf=['Ch 67'], src='https://mastersguide.fintraffic.fi/en/print/pdf/node/55',
      area=None, at=None, note='coast from Ritgrund lighthouse to Tornio incl. the merchant shipping lanes'),
 dict(id='fi-westcoast', ports=['FIKAS','FIOLK','FIPOR','FIRAU','FIVAA'], name='West Coast VTS (Sea of Bothnia, Hylkkari - Vaasa)', country='FI', call='West Coast VTS', vhf=['Ch 9'], src='https://mastersguide.fintraffic.fi/en/print/pdf/node/59',
      area=None, at=None, note='northbound ships report 20 min before Hylkkari to West Coast VTS Ch 9'),
 dict(id='fi-hanko', ports=['FIHKO'], name='Hanko VTS (Flackgrund - Jussaro)', country='FI', call='Hanko VTS', vhf=['Ch 67'], src='https://mastersguide.fintraffic.fi/en/print/pdf/node/64',
      area={'poly': [ll(x) for x in ['59 55.0N 022 53.0E','59 52.4N 022 50.2E','59 40.5N 022 50.2E','59 40.5N 023 22.3E','59 42.0N 023 33.0E','59 52.1N 023 33.0E']]}, at=None, note='area = corner points 1-6 of the source, closed along the coast; eastbound ships report 20 min before Flackgrund to Hanko VTS Ch 67'),
 dict(id='fi-kotka', ports=['FIKTK','FIHMN','FILOV','FIVKO'], name='Kotka VTS (Emasalo - Santio)', country='FI', call='Kotka VTS', vhf=['Ch 67'], src='https://mastersguide.fintraffic.fi/en/print/pdf/node/61',
      area=None, at=None),
 # Spain: ALRS entry sent by the user (17 Dec 2026)
 dict(id='es-gata', srs='gatrep', name='VTS Cabo de Gata (SASEMAR Almeria)', country='ES', call='Gata Trafico', vhf=['Ch 16', 'Ch 11'], src='ALRS; https://www.salvamentomaritimo.es/conocenos/nuestra-actividad/controlamos-el-trafico-maritimo',
      area=None, at=ll('36 43.00N 002 12.00W'), note='voluntary GATREP for ships using the Cabo de Gata TSS; report 3 NM before entering'),
    # Bulgaria: Vessel Traffic Management and Information System (vtmis.bg), Burgas and Varna; NAVWARN 775/26 (Bulgarian NAVWARN, 30 Oct 2026)
    dict(id='bg-burgas', ports=['BGBOJ','BGNES','BGPOM','BGSOZ','BGAKH'], name='VTS Burgas', country='BG', checked='2026-12-26', call='Burgas Traffic', vhf=['Ch 16 calling', 'Ch 11 working (or as the operator says)'],
         src='https://www.vtmis.bg/en/structure/management-and-information-provision-of-vessel-traffic-burgas/fairways/information', area=None, at=None,
         note='Mandatory for GT 300+, 12+ passengers, dangerous or polluting cargo, over 24 m: report crossing Reporting Line 1 (in/out) and Line 2, on arrival at port or anchorage; sailing permission 5 min before leaving berth/anchorage (vtmis.bg VTS Burgas regulations). '
              'NAVWARN 775/26: all ships planning to pass through the Bulgarian territorial sea report by e-mail to sp@vtmis.bg at least 2 h before entering it (name, IMO, flag, call sign; entry point and time UTC; last and next port; cargo incl. dangerous goods; persons on board; fuel and lube oil, deficiencies, ISM manager e-mail and GSM) - check the current warning (vtmis.bg/wx/wx_eng.htm).'),
    dict(id='bg-varna', ports=['BGVAR','BGBAL','BGDVN'], name='VTS Varna', country='BG', checked='2026-12-26', call='Varna Traffic', vhf=['Ch 16 calling', 'Ch 11 working (or as the operator says)'],
         src='https://www.vtmis.bg/en/structure/management-and-information-provision-of-vessel-traffic-varna/fairways/information', area=None, at=None,
         note='NAVWARN 775/26: all ships planning to pass through the Bulgarian territorial sea report by e-mail to sp@vtmis.bg at least 2 h before entering it (name, IMO, flag, call sign; entry point and time UTC; last and next port; cargo incl. dangerous goods; persons on board; fuel and lube oil, deficiencies, ISM manager e-mail and GSM) - check the current warning (vtmis.bg/wx/wx_eng.htm).'),
    # Denmark: Great Belt VTS / BELTREP, Executive Order no. 1171 of 3 Oct 2013 (retsinformation.dk), Annex 1 limits and Annex 3 channels
    dict(id='dk-greatbelt', srs='beltrep', ports=['DKNBG', 'DKKRR', 'DKKAL', 'DKSIT', 'DKGFH', 'DKSSK', 'DKSVE'], name='Great Belt VTS (BELTREP)', country='DK', checked='2026-12-27', call='Belt Traffic',
         vhf=['Ch 74 sector 1 North', 'Ch 11 sector 2 South', 'Ch 10 spare / broadcasts', 'Ch 16 watch'], src='https://www.retsinformation.dk/eli/lta/2013/1171/pdf',
         area={'poly': [ll(x) for x in ['55 36.00N 010 38.00E', '55 47.00N 010 38.00E', '56 00.00N 010 56.00E', '56 00.00N 011 17.00E', '55 12.00N 011 15.40E',
                                        '55 08.40N 011 09.00E', '55 05.00N 011 09.00E', '55 05.00N 010 56.10E', '55 00.00N 010 48.70E', '55 01.20N 010 44.00E']]},
         areaSrc='BELTREP limits (Annex 1 points 1-10); the polygon joins them straight across Zealand, Langeland and Fyn, where the real limit is the coast',
         sectors=[{'n': '1 North (N of 55 35N)', 'call': 'Belt Traffic', 'vhf': 'Ch 74'}, {'n': '2 South (S of 55 35N)', 'call': 'Belt Traffic', 'vhf': 'Ch 11'}],
         lines=[{'g': [[10.62, 55.5833], [11.18, 55.5833]], 'l': '1 North (N of 55 35N)', 'r': '2 South (S of 55 35N)'}], at=None,
         note='Mandatory BELTREP reports to Great Belt VTS on VHF when entering the area (ships of 50 m and over, all ships with dangerous or polluting cargo and ships needing the bridges\' clearance; check the order for the full list). Tel +45 5837 6868, vts@beltrep.org.'),
    # Estonia: Regulation on VTS / GOFREP radio call signs and channels (Riigi Teataja I, 21.10.2025, 10); the area limits are in the act (not machine-readable here)
    dict(id='ee-tallinn', srs='gofrep', ports=['EETLL', 'EEMUG', 'EEVAN', 'EEPAS', 'EEPLN', 'EEPLS', 'EEKND', 'EESLM'], name='Estonian VTS (Tallinn, West and East areas)', country='EE', checked='2026-12-27', call='Tallinn VTS',
         vhf=['Ch 13 Tallinn VTS (Tallinn area)', 'Ch 61 Tallinn Traffic (West and East areas, GOFREP)', 'Ch 81 alternative'], src='https://www.riigiteataja.ee/akt/121102025010',
         area=None, at=None, sectors=[{'n': 'Tallinn', 'call': 'Tallinn VTS', 'vhf': 'Ch 13'}, {'n': 'West', 'call': 'Tallinn Traffic', 'vhf': 'Ch 61'}, {'n': 'East', 'call': 'Tallinn Traffic', 'vhf': 'Ch 61'}],
         note='The East area is the part of the VTS area east of the Tallinn area. Outside the VTS areas in the Gulf of Finland GOFREP applies (Tallinn Traffic Ch 61/81, gofrep@transpordiamet.ee).'),
    dict(id='es-vigo', ports=['ESVGO'], name='Vigo Traffic (STM Vigo, Salvamento Maritimo CCS Vigo)', country='ES', checked='2026-12-27', call='Vigo Trafico',
         vhf=['Ch 10'], src='https://www.apvigo.es/ficheros/anuncios/239.ca20200424..pto.14..ficha.20.suspension.stm.vigo..instruccion.explotacion.n..8.pdf', area=None, at=None,
         note='Port of Vigo maritime traffic service (Vigo Trafico / CCS Vigo) on VHF Ch 10; when it is suspended, reports go to the Port Control Centre (Centro de Control Puerto Vigo) on the same channel.'),
    # Hong Kong: Marine Department VTC pamphlet (VHF sectors and channels) and the Ma Wan page (call sign MARDEP)
    dict(id='hk-hongkong', ports=['HKHKG'], name='Hong Kong VTS (Vessel Traffic Centre, Marine Department)', country='HK', checked='2026-12-28', call='MARDEP',
         vhf=['Ch 12 Eastern Approaches', 'Ch 02 Harbour East', 'Ch 14 Harbour', 'Ch 67 Western Approaches', 'Ch 63 Lantau South', 'Ch 74 Kwai Chung Control Station'],
         src='https://www.mardep.gov.hk/en/publication/materials/pdf/vtc_pamphlet.pdf', area=None, at=None,
         sectors=[{'n': 'Eastern Approaches', 'call': 'MARDEP', 'vhf': 'Ch 12'}, {'n': 'Harbour East', 'call': 'MARDEP', 'vhf': 'Ch 02'}, {'n': 'Harbour', 'call': 'MARDEP', 'vhf': 'Ch 14'},
                  {'n': 'Western Approaches', 'call': 'MARDEP', 'vhf': 'Ch 67'}, {'n': 'Lantau South', 'call': 'MARDEP', 'vhf': 'Ch 63'}, {'n': 'Kwai Chung Control Station', 'call': 'MARDEP', 'vhf': 'Ch 74'}],
         note='Report to the Vessel Traffic Centre on the channel of the VHF sector the ship is in (initial report before entering Hong Kong waters, then at the calling-in points: Waglan, Tathong Channel Separation Buoy No. 1, Lei Yue Mun, Sha Chau, Castle Peak No. 1 Buoy, Fan Lau Kok, Cheung Chau Buoy and others). VTC tel +852 2233 7801. Ma Wan Marine Traffic Control: Ch 14.'),
    # Australia: Reef VTS (Great Barrier Reef and Torres Strait), Australian NtM 1020/2020 and 632/2011 (hydro.gov.au)
    dict(id='au-reefvts', srs='reefrep', ports=['AUTIS', 'AUWEI', 'AUCNS', 'AUTSV', 'AUABP', 'AUMKY', 'AUGLT'], name='Great Barrier Reef and Torres Strait VTS (Reef VTS, REEFREP)', country='AU', checked='2026-12-28', call='REEFVTS',
         vhf=['Ch 14 Torres Strait - Cape York, Lucinda - Abbot Point and south', 'Ch 11 Cape Flattery - Mourilyan (Grafton Passage)'], src='https://www.hydro.gov.au/n2m/2020/pub-blocks/pub_1020_2020.pdf', area=None, at=None,
         note='Within REEFREP call REEFVTS on VHF Ch 11 or 14 depending on position (entry/exit points: Bramble, Booby, Endeavour, Palm Passage, Blossom, Swain, Sandy Cape on Ch 14; Grafton Passage on Ch 11), or report by Inmarsat C. See AMSA Marine Order 63.'),
    # United Kingdom ports, from the harbour authorities' own notices (Dec 2026)
    dict(id='gb-milfordhaven', ports=['GBMLF', 'GBPED', 'GBPEM', 'GBNYD', 'GBDOS'], name='Milford Haven VTS', country='GB', checked='2026-12-28', call='Milford Haven VTS',
         vhf=['Ch 12', 'watch also Ch 11, 14, 16'], src='https://www.mhpa.co.uk/notice-to-mariners/annual-notice-to-mariners-no-06-of-2026-general-navigation/', area=None, at=None,
         note='Contact Milford Haven VTS on Ch 12 within one hour of St Ann\'s Head and keep watch on Ch 12 in the Haven; passage plans mandatory for reporting vessels over 50 m. vts@mhpa.co.uk.'),
    dict(id='gb-mersey', ports=['GBLIV', 'GBSEF', 'GBBRK', 'GBBOE', 'GBTRA', 'GBEAM', 'GBGTN', 'GBCSN', 'GBBHK'], name='Mersey VTS (Port of Liverpool)', country='GB', checked='2026-12-28', call='Mersey VTS',
         vhf=['Ch 12', 'Ch 07 Eastham Locks (docking)', 'Ch 20 Garston (docking)'], src='https://WWW.PEELPORTS.COM/media/bgohlmun/lntm-2024-08-reduced-radar-coverage.pdf', area=None, at=None,
         note='Ships over 50 GT keep a continuous watch on Ch 12 and report to Mersey VTS when passing Brombro Buoy (inward or outward) and on arrival at or departure from a lock, berth, stage or anchorage. Eastham Ch 7 and Garston Ch 20 are for locking and docking only.'),
    dict(id='gb-tees', ports=['GBTEE', 'GBMID', 'GBHTP', 'GBRER', 'GBPOC', 'GBXSS', 'GBBHW'], name='Tees VTS (River Tees and Hartlepool)', country='GB', checked='2026-12-28', call='Tees VTS',
         vhf=['Ch 14', 'Ch 09 Tees Bay Pilots'], src='https://pdports.co.uk/wp-content/uploads/2024/06/River-Tees-Passage-Plan-v4-.pdf', area=None, at=None,
         note='VTS controlled vessels (20 m and over) give Tees VTS 2 hours\' notice of arrival at Reporting Point Romeo or the anchorage, and get permission to enter the VTS area when passing Romeo. Tel +44 1642 277205, tees.vts@pdports.co.uk.'),
    dict(id='gb-forth', ports=['GBGRG', 'GBLEI', 'GBROY', 'GBBTL', 'GBHPT', 'GBBFB', 'GBMMR', 'GBGRN', 'GBINK', 'GBBON', 'GBKDE'], name='Forth & Tay Navigation Service (Forth VTS)', country='GB', checked='2026-12-28', call='Forth Navigation',
         vhf=['Ch 71 reporting', 'Ch 20 primary working', 'Ch 12 secondary working', 'Ch 14 Grangemouth Harbour', 'Ch 12 Leith Harbour', 'Ch 72 Forth Pilots'],
         src='https://www.forthports.co.uk/wp-content/uploads/2026/01/General-Directions-2026.pdf.pdf', area=None, at=None,
         note='Ships of 50 GT and over keep a listening watch on Ch 71 when navigating or at anchor in the port; inbound ships call Forth Navigation on Ch 71 with ETA at the pilot boarding position or anchorage. Reporting at Buoy No. 19, Dhu Craig Buoy, Oxcars Lighthouse and Crombie Pier (passage plan).'),
    # Japan: Tokyo Wan Vessel Traffic Service Center user manual (Japan Coast Guard)
    dict(id='jp-tokyomartis', ports=['JPTYO', 'JPYOK', 'JPKWS', 'JPCHB', 'JPYOS', 'JPKZU', 'JPFNB', 'JPICH', 'JPSDU', 'JPKMT', 'JPHNN', 'JPURG', 'JPOPA', 'JPKRH', 'JPFTS', 'JPANE', 'JPSHG', 'JPOMA', 'JPARI', 'JPSBU', 'JPHIO'],
         name='Tokyo Wan Vessel Traffic Service Center (Tokyo MARTIS)', country='JP', checked='2026-12-28', call='Tokyo MARTIS',
         vhf=['Ch 16 / 13 calling', 'Ch 12, 13, 14, 66, 69 working', '1665 kHz (Japanese) / 2019 kHz (English) broadcasts'], src='https://www6.kaiho.mlit.go.jp/tokyowan/info/tab/Tokyowantebiki_e.pdf', area=None, at=None,
         note='Ships of 50 m and over in Tokyo Bay (Maritime Traffic Safety Act) and 500 GT and over in Chiba and Keihin ports must listen to Tokyo MARTIS; inbound entry notification at the line Tsurugizaki lighthouse - Sunosaki lighthouse. Calls: "Tokyo MARTIS" (add Chiba / Tokyo / Kawasaki / Yokohama for port information).'),
    # Japan Coast Guard vessel traffic service centres (MARTIS user manuals, English)
    dict(id='jp-isewan', ports=['JPNGO', 'JPYKK', 'JPKNU', 'JPMKW', 'JPGAM', 'JPTXN', 'JPHDA', 'JPTKT', 'JPHKN', 'JPCTA', 'JPTSU', 'JPIRK', 'JPKNA', 'JPTKA'],
         name='Ise Wan Vessel Traffic Service Center (Ise Wan MARTIS, Irago Suido)', country='JP', checked='2026-12-28', call='Ise-Wan MARTIS',
         vhf=['Ch 16 calling', 'Ch 13 calling / working', 'Ch 14, 66 working'], src='https://www6.kaiho.mlit.go.jp/isewan/info/tab/Ise_Wan_Martis_User_Manual(EN)_2.pdf', area=None, at=None,
         note='Keep watch on Ch 16 and 13 in the service area (Irago Suido and approaches). Pre-entry and position reports tel 0531-34-2443 (spare 2445 / 2446). Irago Suido traffic signal station 34 34 50N 137 01 00E.'),
    dict(id='jp-osakawan', ports=['JPOSA', 'JPUKB', 'JPSBK', 'JPAMA', 'JPNYA', 'JPNKO', 'JPRKO', 'JPAKA', 'JPKDA', 'JPHAN', 'JPIZS', 'JPCYZ', 'JPOJO'],
         name='Osaka Wan Vessel Traffic Service Center (Osaka MARTIS, Akashi Kaikyo and Hanshin port passages)', country='JP', checked='2026-12-28', call='Osaka MARTIS',
         vhf=['Ch 16 calling', 'Ch 13 calling / working', 'Ch 14, 66 working'], src='https://www6.kaiho.mlit.go.jp/osakawan/info/tab/08_users-manual(English).pdf', area=None, at=None,
         reportLines=[{'g': [dms(a), dms(b)], 'note': 'Osaka MARTIS position reporting line ' + n} for n, a, b in [
             ('ON', '34 37 17.7N 135 03 54.7E', '34 37 17.7N 135 20 31.9E'), ('AE', '34 38 53.8N 135 10 04.8E', '34 37 17.7N 135 10 04.8E'),
             ('SN', '34 37 17.7N 135 20 31.9E', '34 33 49.3N 135 17 54.5E'), ('SS', '34 33 49.3N 135 17 54.5E', '34 31 13.4N 135 21 39.0E'),
             ('KN', '34 31 13.4N 135 21 39.0E', '34 27 18.9N 135 14 29.8E'), ('KS', '34 25 41.2N 135 12 04.3E', '34 22 36.6N 135 15 04.9E'),
             ('OS', '34 19 52.5N 135 09 12.8E', '34 27 33.1N 135 00 17.5E'), ('AS', '34 27 33.1N 135 00 17.5E', '34 27 33.1N 134 56 26.0E'),
             ('AH', '34 40 23.6N 134 54 38.3E', '34 38 25.8N 134 49 03.1E'), ('AW', '34 31 31.4N 134 52 40.9E', '34 38 25.8N 134 49 03.1E')]],
         note='Keep watch on Ch 16 and 13 in the service area (Akashi Kaikyo and the north of Osaka Bay). Pre-entry reports tel +81 78-302-7611 / 7612 (7612 position reports); Hanshin passages: Nanko 7613, Sakai and Hamadera 7614, Kobe-Chuo 7615.'),
    dict(id='jp-bisanseto', ports=['JPMIZ', 'JPSKD', 'JPMAR', 'JPUNO', 'JPTAM', 'JPUTZ', 'JPTAD', 'JPSTI', 'JPKJN', 'JPTKM'],
         name='Bisan Seto Vessel Traffic Service Center (Bisan MARTIS)', country='JP', checked='2026-12-28', call='BISAN MARTIS',
         vhf=['Ch 16 calling', 'Ch 13 calling / working', 'Ch 14, 66 working', '1651 kHz (Japanese) / 2019 kHz (English) broadcasts'], src='https://www6.kaiho.mlit.go.jp/bisan/info/tab/tebik_pdf/u-manual_e202301_1-honbun.pdf', area=None, at=None,
         note='Pre-entry reports tel 0877-49-2220 / 2221; centre 0877-49-3366. Mizushima seaway signal stations: Nishi-no-saki 34 26 09N 133 47 12E, Mitsuko-shima 34 22 19N 133 49 23E.'),
    dict(id='jp-kurushima', ports=['JPIMB', 'JPKRS', 'JPHAS', 'JPNIT', 'JPOMS'],
         name='Kurushima Kaikyo Vessel Traffic Service Center (Kurushima MARTIS)', country='JP', checked='2026-12-28', call='KURUSHIMA MARTIS',
         vhf=['Ch 16 calling', 'Ch 13 calling / working', 'Ch 14, 66 working'], src='https://www6.kaiho.mlit.go.jp/kurushima/info/tab/riyou/eng1.pdf', area=None, at=None,
         note='Kurushima Kaikyo: the current decides the route (Naka Suido / Nishi Suido, the switch with the tide). Pre-entry and position reports tel 0898-31-9000; weather 0898-31-8177.'),
    dict(id='jp-kanmon', ports=['JPMOJ', 'JPSHS', 'JPKOK', 'JPTBT', 'JPWAM', 'JPHIA', 'JPYWT', 'JPHIS', 'JPCHF', 'JPTNU', 'JPMTR', 'JPHBK', 'JPKSK', 'JPMAK'],
         name='Kanmon Kaikyo Vessel Traffic Service Center (Kanmon MARTIS)', country='JP', checked='2026-12-28', call='Kanmon MARTIS',
         vhf=['Ch 16 calling (advance reports: call "Moji Hoan" and ask for the Center)', 'Ch 12 working', '1651 kHz (Japanese) / 2019 kHz (English) broadcasts'],
         src='https://www.kaiho.mlit.go.jp/syoukai/soshiki/toudai/navigation-safety/en/shido_english/HTML/index34.html', area=None, at=None,
         note='Advance report ("Kanmon Kaikyo" and the items) and position reports at the reporting lines (JCG Navigation Safety Guidance, 7th Regional Coast Guard HQ). Tel 093-372-0090 / 0099, fax 093-381-4499; information tel 093-381-3399.'),
    # Panama Canal: ACP OP Notice to Shipping N-2 Harbor Operations
    dict(id='pa-flamenco', ports=['PABLB', 'PAPSA', 'PAROD', 'PATBG', 'PAVAC', 'PAPTY'], name='Panama Canal Pacific entrance (Flamenco Signal Station)', country='PA', checked='2026-12-28', call='Flamenco Signal Station',
         vhf=['Ch 12', 'Ch 16', 'Ch 13 in the Canal (transits)'], src='https://pancanal.com/wp-content/uploads/2021/08/N02-2025-Harbor-Operations.pdf', area=None, at=None,
         note='Notify Flamenco Signal Station on Ch 12 at 12 NM from the Pacific Sea Buoy (11 NM from Flamenco Island); keep watch on Ch 12 and 16 at anchor. Port Entry Coordinator for anchorage moves.'),
    dict(id='pa-cristobal', ports=['PACTB', 'PAONX', 'PACFZ', 'PACSO', 'PAMNP', 'PAPBM'], name='Panama Canal Atlantic entrance (Cristobal Signal Station)', country='PA', checked='2026-12-28', call='Cristobal Signal Station',
         vhf=['Ch 12', 'Ch 16', 'Ch 13 in the Canal (transits)'], src='https://pancanal.com/wp-content/uploads/2022/03/N02-2022.pdf', area=None, at=None,
         note='Notify Cristobal Signal Station on Ch 12 at 8 NM from the Atlantic breakwater; Cristobal arranges the order of entry and exit at the breakwater (one-way traffic).'),
    # Mediterranean / Black Sea, from the national administrations' own pages (Dec 2026)
    dict(id='si-koper', ports=['SIKOP'], name='Koper VTS (Slovenian inland and territorial waters)', country='SI', checked='2026-12-26', call='Koper VTS',
         vhf=['Ch 69 primary', 'Ch 72 backup', 'Ch 07 MSI broadcasts'], src='https://www.gov.si/en/registries/services/koper-vts/', area=None, at=None,
         note='Mandatory for GT 300+, and fishing vessels, traditional ships and recreational craft 45 m and over: call Koper VTS 1 h before entering the VTS area; listening watch on Ch 69 in the area and at anchor. Tel +386 5 66 32 106 / 107, kp.promet@gov.si.'),
    dict(id='mt-malta', ports=['MTMAR', 'MTMLA'], name='Malta VTS (territorial waters, outside the Valletta and Marsaxlokk VTS areas)', country='MT', checked='2026-12-26', call='Malta VTS',
         vhf=['Ch 69', 'Ch 16 distress'], src='https://www.transport.gov.mt/The-role-of-Malta-VTS.pdf-f8814', area=None, at=None,
         note='Operated by the Armed Forces of Malta; area = territorial waters (12 NM) excluding Valletta VTS, Marsaxlokk VTS and other VTS areas.'),
    dict(id='ro-constanta', ports=['ROCND', 'ROMID', 'ROAGI', 'ROMAG'], name='Constanta VTS (Romanian Naval Authority VTMIS)', country='RO', checked='2026-12-26', call='Constanta VTS', vhf=[],
         src='https://portal.rna.ro/english/Pagini/Maritime%20Coordination%20Centre.aspx', area={'circle': [[28.66, 44.17], 12]}, at=None,
         note='VTS area: 12 NM radius from the VTS centre 44 10.20N 028 39.60E (Constanta port approach, port and roadstead). Working channel not given on the RNA page - check ALRS Vol 6.'),
    # German Bight: VTS centres of the German Bight reporting system (Netherlands Hydrographic Office, BaZ 46/2020, 7.3.4)
    dict(id='de-germanbight', ports=[], name='VTS German Bight (TSS and approaches)', country='DE', checked='2026-12-26', call='German Bight Traffic', vhf=['Ch 80 / Ch 79'],
         src='https://english.defensie.nl/binaries/defensie/verzamelingen/berichten-aan-zeevarenden/2020/4/blck_c1970_y2020_baz46.pdf', area=None, at=[7.4587, 54.1797], note='Point = light vessel German Bight (GB) 54 10.78N 007 27.52E. Sailing plan for ships to the Ems, Jade, Weser and Elbe if not given to the river VTS.'),
    dict(id='de-elbe', ports=['DECUX', 'DEBRB', 'DESTA', 'DEHAM'], name='VTS Cuxhaven (Elbe approach)', country='DE', checked='2026-12-26', call='Cuxhaven Elbe Traffic', vhf=['Ch 71 (Elbe approach)'],
         src='https://english.defensie.nl/binaries/defensie/verzamelingen/berichten-aan-zeevarenden/2020/4/blck_c1970_y2020_baz46.pdf', area=None, at=None, note='Further up the Elbe and in the Kiel Canal other VTS sectors and channels apply (Brunsbuettel, Hamburg) - check the VTS Guide Germany.'),
    dict(id='de-weser', ports=['DEBRV', 'DEBRE', 'DENHA'], name='VTS Bremerhaven (Weser)', country='DE', checked='2026-12-26', call='Bremerhaven Weser Traffic', vhf=['Ch 22 (approach)'],
         src='https://english.defensie.nl/binaries/defensie/verzamelingen/berichten-aan-zeevarenden/2020/4/blck_c1970_y2020_baz46.pdf', area=None, at=None, note='Sailing plan for ships 50 m and over and laden or uncleaned tankers before entering the VTS area; information broadcast every hour at :20 (VTS Guide Germany, BSH).'),
    dict(id='de-jade', ports=['DEWVN', 'DEBUT'], name='VTS Wilhelmshaven (Jade)', country='DE', checked='2026-12-26', call='Jade Traffic', vhf=['Ch 63'], src='https://english.defensie.nl/binaries/defensie/verzamelingen/berichten-aan-zeevarenden/2020/4/blck_c1970_y2020_baz46.pdf', area=None, at=None),
    dict(id='de-ems', ports=['DEEME'], name='VTS Ems', country='DE', checked='2026-12-26', call='Ems Traffic', vhf=['Ch 74'], src='https://english.defensie.nl/binaries/defensie/verzamelingen/berichten-aan-zeevarenden/2020/4/blck_c1970_y2020_baz46.pdf', area=None, at=None),
    # Straits of Malacca and Singapore: STRAITREP sectors and their VTS (MPA Singapore)
    dict(id='sg-vtis', srs='straitrep', ports=['SGSIN'], name='Singapore VTS (VTIS, STRAITREP sectors 7-9)', country='SG', checked='2026-12-26', call='VTIS West / Central / East',
         vhf=['Ch 73 VTIS West (sector 7)', 'Ch 14 VTIS Central (sector 8)', 'Ch 10 VTIS East (sector 9)'],
         src='https://www.mpa.gov.sg/port-marine-ops/operations/vessel-traffic-information-system/operational-areas', area=None, at=None,
         sectors=[{'n': '7', 'call': 'VTIS West', 'vhf': 'Ch 73'}, {'n': '8', 'call': 'VTIS Central', 'vhf': 'Ch 14'}, {'n': '9', 'call': 'VTIS East', 'vhf': 'Ch 10'}],
         note='From the east report to VTIS East (Ch 10) when Horsburgh Lt (01 19.814N 104 24.337E) is abeam; ships joining the TSS between 103 44.6E and 104 02.1E from the port or anchorages report to VTIS Central (Ch 14) (MPA, Vessels arriving in Singapore).'),
    dict(id='my-klang', srs='straitrep', ports=['MYPKG'], name='Klang VTS (STRAITREP sectors 1-5) and Johor VTS (sector 6)', country='MY', checked='2026-12-26', call='Klang VTS / Johor VTS',
         vhf=['Ch 66 sector 1', 'Ch 88 sector 2', 'Ch 84 sector 3', 'Ch 61 sector 4', 'Ch 88 sector 5', 'Ch 88 sector 6 (Johor VTS)'],
         src='https://www.mpa.gov.sg/port-marine-ops/operations/vessel-traffic-information-system/operational-areas', area=None, at=None,
         sectors=[{'n': '1', 'call': 'Klang VTS', 'vhf': 'Ch 66'}, {'n': '2', 'call': 'Klang VTS', 'vhf': 'Ch 88'}, {'n': '3', 'call': 'Klang VTS', 'vhf': 'Ch 84'}, {'n': '4', 'call': 'Klang VTS', 'vhf': 'Ch 61'}, {'n': '5', 'call': 'Klang VTS', 'vhf': 'Ch 88'}, {'n': '6', 'call': 'Johor VTS', 'vhf': 'Ch 88'}]),
    dict(id='lv-riga', ports=['LVRIX'], name='VTS Riga (Freeport of Riga)', country='LV', checked='2026-12-26', call='Riga Traffic', vhf=['Ch 09', 'Ch 16'],
         src='https://rop.lv/en/vessel-traffic-0', area=None, at=None, note='All vessels in the port of Riga keep a constant watch on VHF Ch 9 or 16. Tel +371 67082032 / 67082035.'),
    dict(id='mt-valletta', ports=['MTMLA'], name='Valletta VTS (Grand Harbour)', country='MT', checked='2026-12-26', call='Valletta VTS', vhf=['Ch 12'],
         src='https://www.transport.gov.mt/Communications-Valletta-VTS.pdf-f8825', area=None, at=None,
         note='All vessels within or bound for Valletta Grand Harbour, navigating or at anchor within territorial waters, keep a listening watch on Ch 12. Arrival, shifting and departure reported to VTS at least 2 h before (Transport Malta guidance notes). vts.tm@transport.gov.mt, +356 2555 4491.'),
    dict(id='ua-odesa', ports=['UAODS', 'UAILK', 'UACHO', 'UAYUZ'], name='VTS Odesa (Delta-Lotsman, USPA) - approach corridor to Chornomorsk, Odesa, Pivdennyi', country='UA', checked='2026-12-26',
         call='VTCP Odesa', vhf=['Ch 6 working (reserve Ch 8, 67)', 'Ch 69 between ships in the caravan (reserve Ch 73)'], src='https://www.uspa.gov.ua/?p=780', area=None, at=None,
         note='Martial law: entry and exit by the approach corridor under the USPA memorandum; the call application goes to the Odesa branch of SE USPA (uspa.gov.ua). Check the current USPA notices before the voyage.'),
    # Poland, Maritime Office Szczecin (port regulations / VTS guidance)
    dict(id='pl-swinoujscie', ports=['PLSWI'], name='VTS Swinoujscie (outer roads to buoy pair II on the Szczecin Lagoon)', country='PL', checked='2026-12-26', call='Swinoujscie Traffic',
         vhf=['Ch 12 main', 'Ch 70 DSC / working'], src='https://www.ums.gov.pl/nawigacyjne/poradnik/Port_regs_VTS_guidance_07082018.pdf', area=None, at=None, note='Tel +48 91 44 03 390, swinoujscietraffic@ums.gov.pl. Ferries Bieliki / Karsibor: call 1.5 km before on Ch 12.'),
    dict(id='pl-szczecin', ports=['PLSZZ', 'PLPCE'], name='VTS Szczecin (buoy pair II to the port of Szczecin)', country='PL', checked='2026-12-26', call='Szczecin Traffic',
         vhf=['Ch 69 main', 'Ch 20 working'], src='https://www.ums.gov.pl/nawigacyjne/poradnik/Port_regs_VTS_guidance_07082018.pdf', area=None, at=None, note='Tel +48 91 4403384, szczecintraffic@ums.gov.pl.'),
    dict(id='lt-klaipeda', ports=['LTKLJ'], name='Klaipeda VTS (Port Authority vessel traffic service)', country='LT', checked='2026-12-26', call='Klaipeda Radio-5', vhf=['Ch 09'],
         src='https://e-seimas.lrs.lt/rs/legalact/TAD/TAIS.327402/', area=None, at=None,
         note='Klaipeda State Seaport Shipping Rules: 2 h before arrival the master reports to the VTS on Ch 9 (call Klaipeda Radio-5) the ship name and fresh-water draught.'),
    # United Kingdom
    dict(id='gb-london', ports=['GBLON', 'GBTIL', 'GBLGP', 'GBPUR', 'GBDAG'], name='London VTS (tidal Thames, Teddington to the seaward limit)', country='GB', checked='2026-12-26', call='London VTS',
         vhf=['Ch 69 Sea Reach No 4 - seaward limit', 'Ch 68 Crayfordness - Sea Reach No 4', 'Ch 14 Teddington - Crayfordness'], src='https://pla.co.uk/vessel-traffic-services', area=None, at=None,
         sectors=[{'n': 'Outer', 'call': 'London VTS', 'vhf': 'Ch 69'}, {'n': 'Lower river', 'call': 'London VTS', 'vhf': 'Ch 68'}, {'n': 'Upper river', 'call': 'London VTS', 'vhf': 'Ch 14'}],
         note='Port Control Centre Gravesend (east of Crayfordness) +44 1474 562215; Thames Barrier Navigation Centre (west of it) +44 20 3260 7711. Pilotage and movement notices through PISCES 24 h ahead.'),
    dict(id='gb-humber', ports=['GBHUL', 'GBIMM', 'GBGOO', 'GBGSY'], name='VTS Humber (approaches, estuary, Ouse to Goole, Trent to Keadby)', country='GB', checked='2026-12-26', call='VTS Humber',
         vhf=['Ch 14 approaches to No 4A Clee Ness', 'Ch 12 Middle Humber to the Humber Bridge', 'Ch 15 Upper Humber, Ouse, Trent'], src='https://www.humber.com/Estuary_Information/Marine_Information/Vessel_Traffic_Services/VTS_Description', area=None, at=None,
         sectors=[{'n': 'Approaches', 'call': 'VTS Humber', 'vhf': 'Ch 14'}, {'n': 'Middle Humber', 'call': 'VTS Humber', 'vhf': 'Ch 12'}, {'n': 'Upper Humber', 'call': 'VTS Humber', 'vhf': 'Ch 15'}],
         note='Ships bound into the Humber give VTS Humber 2.5 h notice of arrival at the Papa Bravo One pilot station on Ch 14, then watch Ch 14 and 16. Broadcasts every 2 h from 0103 on Ch 12, 14, 15.'),
    dict(id='gb-southampton', ports=['GBSOU', 'GBPME'], name='Southampton VTS (Southampton Water, Central and East Solent)', country='GB', checked='2026-12-26', call='Southampton VTS', vhf=['Ch 12'],
         src='https://southamptonvts.co.uk/Port_Information/Navigation/VTS_Standard_Description', area=None, at=None,
         note='All vessels over 20 m LOA entering the East Solent report to Southampton VTS on Ch 12 when 10 NM from the Nab Tower; eastern limit 7 NM radius of the Nab Tower. KHM Portsmouth Ch 11.'),
    dict(id='gb-harwich', ports=['GBFXT', 'GBHRW', 'GBIPS'], name='Harwich VTS (Harwich Haven: Felixstowe, Harwich, Ipswich)', country='GB', checked='2026-12-26', call='Harwich VTS', vhf=['Ch 71', 'Ch 09, 11, 20'],
         src='https://hha.co.uk/operations/information-for-masters/', area=None, at=None,
         note='Report on Ch 71 passing N Shipwash Outer Approach 52 03.70N 001 42.00E, S Shipwash 51 52.00N 001 35.10E, HA Lt buoy 51 56.76N 001 30.65E, No 7 Lt buoy; permission to move from Harwich VTS (valid 15 min). Pilots board 2 NM ENE of HA buoy.'),
    # France, Seine bay (HAROPA PORT)
    dict(id='fr-baiedeseine', ports=['FRCFR', 'FROUI', 'FRURO', 'FRHON'], name='Baie de Seine Trafic (identification zone of the Seine bay)', country='FR', checked='2026-12-26', call='Baie de Seine Trafic', vhf=['Ch 22'],
         src='https://www.haropaport.com/sites/default/files/media/downloads/reglementation_de_la_circulation_des_navires_en_baie_de_seine_0.pdf', area=None, at=None,
         note='Ships over 50 m entering, leaving or inside the identification zone (to or from Caen-Ouistreham, the Seine / Rouen at buoys 11/12 of the Rouen channel, or a waiting area / anchorage) report on Ch 22; ships from Le Havre or Antifer are identified by the Le Havre port vigie. Then dual watch Ch 16 and the port or waiting-area channel.'),
    dict(id='fr-lehavre', ports=['FRLEH'], name='Le Havre port control (HAROPA PORT, vigie)', country='FR', checked='2026-12-26', call='Havre Port', vhf=['Ch 12'], src='https://www.haropaport.com/sites/default/files/media/downloads/guide_du_port_du_havre.pdf', area=None, at=None,
         note='Ships bound for Le Havre contact Havre Port on Ch 12 for entry or anchoring instructions; pilot order confirmed on Ch 12 3 h ahead. Antifer: Antifer Port Ch 22.'),
    dict(id='fr-rouen', ports=['FRURO', 'FRHON'], name='Rouen Port Control (Seine, Honfleur radar station)', country='FR', checked='2026-12-26', call='Rouen Port Control', vhf=['Ch 73'],
         src='https://www.haropaport.com/sites/default/files/media/downloads/notice_to_masters.pdf', area=None, at=None,
         note='A compulsory watch on Ch 73 between the roadstead and Rouen. Rouen harbour master +33 2 35525400, Honfleur radar +33 2 35529680.'),
    dict(id='es-barcelona', ports=['ESBCN'], name='Barcelona Traffic (port VTS)', country='ES', checked='2026-12-26', call='Barcelona Traffic', vhf=['Ch 10', 'Pilots Ch 14'],
         src='https://opendata.portdebarcelona.cat/dataset/755ff5ce-d893-43ad-9be9-761317c296ab/resource/c975b3df-641c-4c7b-b640-7ef770744ee1/download/approachesbcn.pdf', area=None, at=None,
         note='2 NM before the fairway buoy contact Barcelona Traffic on Ch 10 and Barcelona Pilots on Ch 14; listening watch on Ch 10 and 16 from 1 h before arrival to 2 NM from the fairway buoy and vice versa.'),
    # Croatia: VTS Croatia, sectors and manoeuvring sectors (Croatian Hydrographic Institute, Notices to Mariners 6/2025, coupon 1 to Radio service for mariners)
    dict(id='hr-croatia', ports=['HRRJK', 'HRBAK', 'HROMI', 'HRZAD', 'HRSIB', 'HRSPU', 'HRPLE', 'HRDBV', 'HRPUY'], name='VTS Croatia (sectors A and B, traffic sectors Rijeka - Dubrovnik)', country='HR', checked='2026-12-26',
         call='VTS CROATIA / VTS <sector>', vhf=['Sectors A, B: Ch 10, 60 (VTS CROATIA)', 'Rijeka Ch 14, 62', 'Zadar Ch 12, 60', 'Sibenik Ch 14, 60', 'Split Ch 12, 62', 'Ploce Ch 14', 'Dubrovnik Ch 12', 'Port manoeuvring: <port> TRAFFIC Ch 9'],
         src='https://www.hhi.hr/Portals/0/adam/HHI/Rcu-OjgrmEOiIdrVwnTj0Q/CouponFiles/ozp202506k1k2k3k4k5k6k7k8k9k10.pdf', area=None, at=None, sectors=[{'n': 'A', 'call': 'VTS CROATIA', 'vhf': 'Ch 10, 60'}, {'n': 'B', 'call': 'VTS CROATIA', 'vhf': 'Ch 10, 60'}, {'n': 'Rijeka', 'call': 'VTS RIJEKA', 'vhf': 'Ch 14, 62'}, {'n': 'Zadar', 'call': 'VTS ZADAR', 'vhf': 'Ch 12, 60'}, {'n': 'Sibenik', 'call': 'VTS SIBENIK', 'vhf': 'Ch 14, 60'}, {'n': 'Split', 'call': 'VTS SPLIT', 'vhf': 'Ch 12, 62'}, {'n': 'Ploce', 'call': 'VTS PLOCE', 'vhf': 'Ch 14'}, {'n': 'Dubrovnik', 'call': 'VTS DUBROVNIK', 'vhf': 'Ch 12'}],
         note='Sector B = territorial sea outside the traffic sectors (reports required); sector A = voluntary watch. Manoeuvring sectors Pula, Rijeka, Zadar, Sibenik, Split, Ploce, Dubrovnik: "<port> TRAFFIC" Ch 9. Sector limits: Narodne novine regulation on VTS.'),
    dict(id='mt-marsaxlokk', ports=['MTMAR'], name='Marsaxlokk VTS (Malta Freeport)', country='MT', checked='2026-12-26', call='Marsaxlokk VTS', vhf=['Ch 14'],
         src='https://www.transport.gov.mt/Legal-requirement-and-navigation-Guidance-Notes.pdf-f8776', area=None, at=None,
         note='Arrival, shifting and departure reported to the VTS at least 2 h before (Transport Malta guidance notes). Ch 11 weather and navigation warnings; Ch 09 pilotage.'),
    # Ireland
    dict(id='ie-dublin', ports=['IEDUB', 'IEDLG'], name='VTS Dublin (Dublin Port limits)', country='IE', checked='2026-12-26', call='VTS Dublin', vhf=['Ch 12 working', 'Ch 13 secondary', 'Ch 09 towage'],
         src='https://www.dublinport.ie/wp-content/uploads/2025/12/03-2026-VTS.pdf', area=None, at=None,
         note='All vessels in the port limits establish early contact with VTS and keep a listening watch on Ch 12 (Dublin Port Notice to Mariners 3/2026); arrivals and departures routed by North or South Burford.'),
    dict(id='ie-cork', ports=['IEORK'], name='Cork Harbour Radio (Port of Cork port operations)', country='IE', checked='2026-12-26', call='Cork Harbour Radio', vhf=['Ch 12 primary', 'Ch 14'],
         src='https://www.portofcork.ie/wp-content/uploads/2025/12/Notice-1-of-2026-REPORTING-PROCEDURES-PILOTAGE-INFORMATION-AND-PORT-INFORMATION-FOR-ALL-VESSELS.pdf', area=None, at=None,
         note='Watch on Ch 12 always kept in Cork Harbour; ETA re-confirmed with Cork Harbour Radio on Ch 12 or 14 when within VHF range (about 30 NM). Port operations +353 21 4811380.'),
]
for v in V: v.setdefault('checked', '2026-12-18')   # date the entries were checked against their sources; v.setdefault('note', '')
# Finnish VTS areas with their reporting lines (fi_fetch.py, Traficom open WFS, CC BY 4.0): one entry per area/sector
FIA = os.path.join(H, '..', '..', 'vts', 'fi_areas.json')
if os.path.exists(FIA):
    F_ = json.load(open(FIA))
    for a_ in F_['areas']:
        for k_, poly_ in enumerate(a_['polys']):
            if len(poly_) < 4: continue
            base_ = re.sub(r'\s*sector\s*\d+$', '', a_['name'], flags=re.I)
            V.append(dict(id='fi-a-%s-%d' % (re.sub(r'[^a-z0-9]+', '-', a_['name'].lower()).strip('-'), k_), name=a_['name'], country='FI', call=base_,
                          vhf=['Ch %s' % a_['vhf']] if a_['vhf'] else [], src='https://julkinen.traficom.fi/inspirepalvelu/avoin/wfs (Traficom VTSArea_A, CC BY 4.0)',
                          area={'poly': poly_}, at=None, note=a_['inform'], checked=time.strftime('%Y-%m-%d'),
                          reportLines=[{'g': l_['g'], 'note': l_['inform']} for l_ in F_['lines'] if (l_['inform'] or '').startswith(base_) and (not a_['vhf'] or re.search(r'VHF\s*0*%s\b' % a_['vhf'].lstrip('0'), l_['inform'] or ''))] if k_ == 0 else None))
    # the hand-made FI entries (call, channels from the national pages) give way to the official areas with the same call;
    # their descriptive name goes over to the area entry
    man_ = {v['call']: v for v in V if v.get('country') == 'FI' and not v['id'].startswith('fi-a-')}
    for v in V:
        if v['id'].startswith('fi-a-') and v['call'] in man_ and 'sector' not in v['name'].lower(): v['name'] = man_[v['call']]['name']
    cov_ = {v['call'] for v in V if v['id'].startswith('fi-a-')}
    V[:] = [v for v in V if not (v.get('country') == 'FI' and not v['id'].startswith('fi-a-') and v['call'] in cov_)]
# Norwegian VTS service areas (no_fetch.py, Kystverket WFS, NLOD 2.0): the area of each hand-made NO entry, matched by name
NOA = os.path.join(H, '..', '..', 'vts', 'no_areas.json')
if os.path.exists(NOA):
    fold_ = lambda t: t.lower().replace('ø', 'o').replace('å', 'a').replace('æ', 'ae')
    for a_ in json.load(open(NOA))['areas']:
        key_ = fold_(a_['name'].split()[0])
        for v in V:
            if v.get('country') == 'NO' and fold_(v['call']).startswith(key_) and len(a_['poly']) >= 4 and not v.get('area'):
                v['area'] = {'poly': a_['poly']}; v['areaSrc'] = 'Kystverket, VTS tjenesteomraade (%s, from %s), NLOD 2.0' % (a_.get('ref') or '', a_.get('from') or '')
# Swedish VTS areas (se_fetch.py, TSFS 2026:60 annexes): approximate outline and the reporting lines / points on the SE entries
SEA = os.path.join(H, '..', '..', 'vts', 'se_areas.json')
SE_ID = {1: 'se-lulea', 2: 'se-oregrund', 3: 'se-stockholm', 4: 'se-landsort', 5: 'se-malaren', 6: 'se-braviken', 7: 'se-goteborg', 8: 'se-marstrand', 9: 'se-lysekil'}
if os.path.exists(SEA):
    for a_ in json.load(open(SEA))['areas']:
        v = next((v for v in V if v['id'] == SE_ID.get(a_['annex'])), None)
        if not v: continue
        if a_.get('poly') and len(a_['poly']) >= 4 and not v.get('area'):
            v['area'] = {'poly': a_['poly']}; v['areaSrc'] = 'TSFS 2026:60 bilaga %d: outline through the boundary positions (approximate; the limits partly follow the shore)' % a_['annex']
        if a_.get('reports'): v['reportPoints'] = a_['reports']
# entries kept by hand in vts/extra.json (Turkish Straits VTS: sectors and their limits as lines, TSVTS User's Guide)
EXA = os.path.join(H, '..', '..', 'vts', 'extra.json')
if os.path.exists(EXA):
    have_ = {v['id'] for v in V}
    V.extend(v for v in json.load(open(EXA))['vts'] if v['id'] not in have_)
# Korean VTS areas (vts/kr_areas.json: boundary points from the annexed table on VTS areas and channels, law.go.kr)
KRA = os.path.join(H, '..', '..', 'vts', 'kr_areas.json')
if os.path.exists(KRA):
    K_ = json.load(open(KRA))
    for a_ in K_['areas']:
        V.append(dict(id=a_['id'], name=a_['name'], country='KR', call=a_['call'], vhf=[a_['vhf'], 'Ch 16 watch'], ports=a_['ports'], src=K_['src'],
                      area={'poly': a_['poly']}, at=None, checked='2026-12-28',
                      note='Area from the annexed table of the Korean VTS rules (WGS 84 points). Korea Coast Guard VTS: report on entering the area on the channel given.'))
# Dutch VTS sectors (nl_fetch.py, Rijkswaterstaat FIS-VNDS, CC-0): one entry per sector with its area and channel
NLS = os.path.join(H, '..', '..', 'vts', 'nl_sectors.json')
if os.path.exists(NLS):
    for s_ in json.load(open(NLS))['sectors']:
        if not s_.get('vhf') or len(s_['poly']) < 4: continue
        V.append(dict(id='nl-s-%s' % s_['id'], name=s_['name'] + ' (VTS sector)', country='NL', call=s_['name'], vhf=['Ch %s' % s_['vhf']],
                      src='https://data.overheid.nl/dataset/fis-vnds (Rijkswaterstaat FIS-VNDS, vts-deelsector, CC-0)', area={'poly': s_['poly']}, at=None,
                      note=s_.get('note') or None, checked=time.strftime('%Y-%m-%d')))
json.dump({'version': time.strftime('%Y-%m-%d'), 'about': 'Vessel Traffic Services: call sign, VHF, area where the source states one. Not for navigation.', 'vts': V},
          open(OUT, 'w'), indent=1, ensure_ascii=False)
print(len(V), 'VTS')
