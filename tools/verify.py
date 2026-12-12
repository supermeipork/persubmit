#!/usr/bin/env python3
"""校验 blobs 与 manifests 的一致性（必须用二进制读，避免换行符转换）"""
import json,os,hashlib,glob,sys
root=sys.argv[1] if len(sys.argv)>1 else '.'
bad=miss=ok=0; used=set()
for mf in glob.glob(os.path.join(root,'problems/*/manifests/*.json')):
    m=json.load(open(mf))
    for f in m['files']:
        b=f.get('blob')
        if not b: continue
        used.add(b)
        p=os.path.join(root,'blobs',b)
        if not os.path.exists(p): miss+=1; continue
        c=open(p,'rb').read().decode('utf-8')
        if hashlib.sha256(c.encode('utf-8')).hexdigest()[:16]!=b: bad+=1
        else: ok+=1
allb=set(os.listdir(os.path.join(root,'blobs')))
print('ok=%d bad=%d missing=%d 引用blob=%d 磁盘blob=%d 孤儿=%d'%(
    ok,bad,miss,len(used),len(allb),len(allb-used)))
