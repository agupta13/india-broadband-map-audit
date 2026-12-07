import sys,re
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
pat=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 250; mx=int(sys.argv[4]) if len(sys.argv)>4 else 10
for i,m in enumerate(re.finditer(pat,t)):
    if i>=mx: break
    print('>>>',t[max(0,m.start()-w):m.end()+w].replace('\n',' ')); print()
