import sys, gzip, struct, collections, json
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
        elif w==2:
            l,i=varint(b,i); v=b[i:i+l]; i+=l
        else: raise ValueError(w)
        yield f,w,v
def val(b):
    for f,w,v in fields(b):
        if f==1: return v.decode()
        if f==2: return struct.unpack('<f',v)[0]
        if f==3: return struct.unpack('<d',v)[0]
        if f in(4,5): return v
        if f==6: return (v>>1)^-(v&1)
        if f==7: return bool(v)
data=open(sys.argv[1],'rb').read()
if data[:2]==b'\x1f\x8b': data=gzip.decompress(data)
for f,w,layer in fields(data):
    if f!=3: continue
    name=None; keys=[]; vals=[]; feats=[]; ext=None
    for lf,lw,lv in fields(layer):
        if lf==1: name=lv.decode()
        elif lf==3: keys.append(lv.decode())
        elif lf==4: vals.append(val(lv))
        elif lf==2: feats.append(lv)
        elif lf==5: ext=lv
    props=[]
    for ft in feats:
        p={}
        for ff,fw,fv in fields(ft):
            if ff==2:
                t=[];j=0
                while j<len(fv):
                    x,j=varint(fv,j); t.append(x)
                for a in range(0,len(t),2): p[keys[t[a]]]=vals[t[a+1]]
        props.append(p)
    print('LAYER',name,'features',len(feats),'extent',ext,'keys',keys)
    for p in props[:5]: print(json.dumps(p))
    if props and len(sys.argv)>2:
        k=sys.argv[2]
        xs=[p[k] for p in props if k in p and isinstance(p[k],(int,float))]
        if xs:
            xs.sort(); n=len(xs); print(k,'n',n,'min',xs[0],'p10',xs[n//10],'p50',xs[n//2],'p90',xs[9*n//10],'max',xs[-1])
