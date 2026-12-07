"""Find the hexagons with the most tests, the IDT date range, and the WiFi share inside the
'Cellular' (-1) district layer. Usage: python3 -I anubhav_outliers.py <tile dir>"""
import sys, os, datetime, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv_saved = list(sys.argv); d = sys.argv[1]
import importlib.util
spec = importlib.util.spec_from_file_location('st', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anubhav_stats_lib.py'))
st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
for name in ['myspeed_hex_data_-2-download','myspeed_hex_data_-1-download']:
    cells = st.load(d, name, 'h3')
    top = sorted((p for p in cells.values() if isinstance(p.get('h3'),str)), key=lambda p: -p.get('c',0))
    print(f'## {name}: top cells by test count (all resolutions)')
    for p in top[:12]: print(' ', {k: p.get(k) for k in ['h3','c','district_id','lsa_code','dl_ALL','dl_ALL_p50','minzoom','maxzoom']})
    tot = st.load(d, name.replace('hex','lsa'), 'lsa_code'); T = sum(p.get('c',0) for p in tot.values())
    r8 = [p for p in top if p['h3'][1]=='8']
    print(f'  national tests (LSA layer) {T}; top res-8 cell holds {r8[0]["c"]} = {r8[0]["c"]/T:.1%}')
idt = [p for path in sorted(__import__('glob').glob(os.path.join(d,'idt_data_-1-5G-coverage__*.pbf'))) for p in st.features(path)]
dk = [k for k in idt[0] if 'Date' in k][0]
ds = sorted(datetime.datetime.strptime(p[dk].strip("'")[:10], '%d-%m-%Y').date() for p in idt)
print(f'## IDT 5G coverage samples: {len(idt)}; earliest {ds[0]}; latest {ds[-1]}; by month:', sorted(collections.Counter(x.strftime('%Y-%m') for x in ds).items()))
print('  keys:', list(idt[0].keys()))
dist = st.load(d, 'myspeed_district_data_-1-download', 'district_id')
w = sum(p.get('c_WIFI',0) or 0 for p in dist.values()); a = sum(p.get('c_ALL',0) or 0 for p in dist.values())
print(f'## Cellular (-1) district layer: c_WIFI {w} of c_ALL {a} = {w/a:.1%}')
