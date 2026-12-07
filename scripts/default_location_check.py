"""Check whether MySpeed web's hard-coded default location (28.5658, 77.197; see
js_evidence/myspeed_web_page-4ba3fc34d895c112.js, getStandardizedLocation) falls in the
hexagons that hold the most fixed-broadband tests. Needs the h3 package (pip install 'h3>=4,<5').
Usage: python anubhav... default_location_check.py <tile dir>"""
import sys, os, h3, importlib.util
spec = importlib.util.spec_from_file_location('st', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anubhav_stats_lib.py'))
st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
lat, lng = 28.5658, 77.197
for name in ['myspeed_hex_data_-2-download', 'myspeed_hex_data_-1-download', 'myspeed_hex_data_-1-coverage']:
    cells = st.load(sys.argv[1], name, 'h3')
    print('##', name)
    for res in range(3, 11):
        c = h3.latlng_to_cell(lat, lng, res); p = cells.get(c, {})
        print(f'  res {res}: cell {c} area {h3.cell_area(c, "km^2"):.3f} km2  tests c={p.get("c")}  headline={p.get("dl_ALL", p.get("sig_ALL"))} median={p.get("dl_ALL_p50", p.get("sig_ALL_p50"))}')
