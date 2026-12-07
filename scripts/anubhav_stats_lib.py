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

