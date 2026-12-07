"""Summary statistics over the Network Anubhav tiles fetched by fetch_tiles.sh.
Usage: python3 -I anubhav_stats.py <tile dir>
Decodes Mapbox Vector Tiles with mvt_dump.py's decoder (same folder), dedupes
features by their id field (h3 / district_id / lsa_code), and prints:
  1. test counts per hexagon, by H3 resolution (cellular download, cellular coverage, fixed download)
  2. totals by LSA (licensed service area) and the headline (P80/P90) vs median gap
  3. tests per district
  4. drive-test (IDT) samples: count, dates, phone models
H3 resolution = second hex digit of the cell id. Average cell areas (km^2) are
from the H3 documentation table (h3geo.org/docs/core-library/restable)."""
import sys, os, glob, json, collections, statistics, gzip, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
H3_AREA_KM2 = {3:12393.4, 4:1770.3, 5:252.9, 6:36.13, 7:5.16, 8:0.737, 9:0.105, 10:0.0150}

def varint(b,i):
    r=s=0
    while True:
        c=b[i]; i+=1; r|=(c&0x7f)<<s; s+=7
        if c<0x80: return r,i
def fields(b):
    i=0
    while i<len(b):
        k,i=varint(b,i); f,w=k>>3,k&7
        if w==0: v,i=varint(b,i)
        elif w==1: v=b[i:i+8]; i+=8
        elif w==5: v=b[i:i+4]; i+=4
        elif w==2: l,i=varint(b,i); v=b[i:i+l]; i+=l
        else: raise ValueError(w)
        yield f,w,v
def val(b):
    for f,w,v in fields(b):
        if f==1: return v.decode()
        if f==2: return struct.unpack('<f',v)[0]
        if f==3: return struct.unpack('<d',v)[0]
        if f in (4,5): return v
        if f==6: return (v>>1)^-(v&1)
        if f==7: return bool(v)
def features(path):
    data=open(path,'rb').read()
    if not data: return
    if data[:2]==b'\x1f\x8b': data=gzip.decompress(data)
    for f,w,layer in fields(data):
        if f!=3: continue
        keys=[];vals=[];feats=[]
        for lf,lw,lv in fields(layer):
            if lf==3: keys.append(lv.decode())
            elif lf==4: vals.append(val(lv))
            elif lf==2: feats.append(lv)
        for ft in feats:
            p={}
            for ff,fw,fv in fields(ft):
                if ff==2:
                    t=[];j=0
                    while j<len(fv): x,j=varint(fv,j); t.append(x)
                    for a in range(0,len(t),2): p[keys[t[a]]]=vals[t[a+1]]
            yield p
def load(d, prefix, idkey):
    out={}
    for path in sorted(glob.glob(os.path.join(d, prefix+'__*.pbf'))):
        for p in features(path):
            k=p.get(idkey) if idkey else len(out)
            if k is not None and k not in out: out[k]=p
    return out
def pct(xs, q): xs=sorted(xs); return xs[min(len(xs)-1,int(q*len(xs)))]

d=sys.argv[1]
print('# 1. Tests per hexagon (unique H3 cells)')
for name in ['myspeed_hex_data_-1-download','myspeed_hex_data_-1-coverage','myspeed_hex_data_-2-download']:
    cells=load(d,name,'h3')
    by=collections.defaultdict(list)
    bad=[h for h in cells if not isinstance(h,str)]
    for h,p in cells.items():
        if isinstance(h,str): by[int(h[1],16)].append(p.get('c',0))
    if bad: print(f'non-string h3 ids skipped: {len(bad)} (e.g. {bad[:3]})')
    print(f'\n## {name}: {len(cells)} cells')
    print('res | avg km2 | cells | c=1 | c<5 | c<30 | median c | p90 c | max c | tests in res')
    for r in sorted(by):
        xs=by[r]; m=len(xs)
        print(f"{r} | {H3_AREA_KM2.get(r)} | {m} | {sum(x==1 for x in xs)/m:.1%} | {sum(x<5 for x in xs)/m:.1%} | {sum(x<30 for x in xs)/m:.1%} | {statistics.median(xs)} | {pct(xs,.9)} | {max(xs)} | {sum(xs)}")
    # one-test cells: does headline value equal the median?
    m=[k for k in cells.values() if k.get('c')==1]
    head=[k for k in m[0] if k.endswith('_ALL') and not k.startswith('c_')] if m else []
    if head:
        hk=head[0]; same=sum(1 for k in m if k.get(hk)==k.get(hk+'_p50'))
        print(f"one-test cells where {hk} == {hk}_p50: {same} of {len(m)}")
print('\n# 2. Totals by LSA')
for name,head in [('myspeed_lsa_data_-1-download','dl_ALL'),('myspeed_lsa_data_-2-download','dl_ALL')]:
    l=load(d,name,'lsa_code'); tot=sum(p.get('c',0) for p in l.values())
    print(f'\n## {name}: {len(l)} LSAs, total tests c = {tot}')
    print('lsa | c | headline | median | headline/median')
    for k,p in sorted(l.items(), key=lambda kv:-kv[1].get('c',0)):
        h,m=p.get(head),p.get(head+'_p50')
        ratio=f"{h/m:.2f}" if isinstance(h,(int,float)) and isinstance(m,(int,float)) and m else 'NA'
        print(f"{p.get('lsa')} | {p.get('c')} | {h} | {m} | {ratio}")
    keys=sorted({k for p in l.values() for k in p if k.startswith('c_')})
    print('tests by technology:', {k: sum(p.get(k,0) or 0 for p in l.values()) for k in keys})
print('\n# 3. Tests per district')
for name in ['myspeed_district_data_-1-download','myspeed_district_data_-2-download']:
    ds=load(d,name,'district_id'); xs=[p.get('c',0) for p in ds.values()]
    print(f'## {name}: {len(ds)} districts; total {sum(xs)}; median {statistics.median(xs)}; <30: {sum(x<30 for x in xs)}; <100: {sum(x<100 for x in xs)}; p10 {pct(xs,.1)}; max {max(xs)}')
print('\n# 4. Drive-test samples (IDT, 5G coverage layer)')
idt=[p for path in sorted(glob.glob(os.path.join(d,'idt_data_-1-5G-coverage__*.pbf'))) for p in features(path)]
dk=[k for k in (idt[0] if idt else {}) if 'Date' in k]
dates=sorted({p[dk[0]].strip("'")[:10] for p in idt}) if dk else []
print(f"samples {len(idt)} (not deduped across tiles); distinct dates {len(dates)}; first/last as dd-mm-yyyy strings: {dates[:3]} ... {dates[-3:]}")
print('models:', collections.Counter(p.get('model') for p in idt).most_common(8))
print('cities:', collections.Counter(p.get('City') for p in idt).most_common(12))
