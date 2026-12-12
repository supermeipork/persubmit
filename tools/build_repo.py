import json,os,hashlib,shutil
from collections import defaultdict
RAW='/tmp/psub_raw'; REPO='/tmp/psub'
probs=json.load(open('/tmp/problems10.json'))
probs=sorted(probs,key=lambda p:p['ID'])
BLOBS=os.path.join(REPO,'blobs'); os.makedirs(BLOBS,exist_ok=True)

def blob_of(content):
    h=hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]
    fp=os.path.join(BLOBS,h)
    if not os.path.exists(fp): open(fp,'w').write(content)
    return h

stats=defaultdict(lambda:{'subs':0,'uniq_payload':0,'files':0,'blobs':set()})
payload_seen={}   # payload_hash -> sid
dup=0; total=0
for p in probs:
    no=p['ID']; nm=p['name']
    d=os.path.join(RAW,str(no))
    if not os.path.isdir(d): 
        print('skip',no,'no data'); continue
    mdir=os.path.join(REPO,'problems','%d_%s'%(no,nm),'manifests')
    os.makedirs(mdir,exist_ok=True)
    index=[]
    for fn in sorted(os.listdir(d)):
        if not fn.endswith('.json'): continue
        try: rec=json.load(open(os.path.join(d,fn)))
        except: continue
        sid=rec.get('_id') or fn[:-5]
        files=rec.get('files') or []
        payload=[]
        for f in files:
            c=f.get('content') or ''
            b=blob_of(c) if c else None
            payload.append({'path':f.get('path'),'blob':b,'size':len(c)})
            if b: stats[no]['blobs'].add(b)
            stats[no]['files']+=1
        ph=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()[:16]
        if ph in payload_seen:
            dup+=1
        else:
            payload_seen[ph]=sid; stats[no]['uniq_payload']+=1
        man={'sid':sid,'problem':{'no':no,'name':nm,'pid':p['pid']},
             'user':rec.get('user_id'),'created':rec.get('create_time'),
             'status':rec.get('status'),'payload_hash':ph,
             'files':payload,
             'result':rec.get('result')}
        json.dump(man,open(os.path.join(mdir,sid+'.json'),'w'),ensure_ascii=False)
        res=rec.get('result') or []
        vis=[x.get('time') for x in res[:5] if isinstance(x,dict)]
        index.append({'sid':sid,'user':rec.get('user_id'),'created':rec.get('create_time'),
                      'status':rec.get('status'),'payload_hash':ph,'nfiles':len(files),
                      'vis_time':vis})
        stats[no]['subs']+=1; total+=1
    index.sort(key=lambda x:x.get('created') or '')
    json.dump(index,open(os.path.join(REPO,'problems','%d_%s'%(no,nm),'index.json'),'w'),
              ensure_ascii=False,indent=1)
    print('%d %-26s subs=%-5d uniq=%-5d blobs=%d'%(no,nm,stats[no]['subs'],
          stats[no]['uniq_payload'],len(stats[no]['blobs'])))
print('总计提交',total,'重复载荷',dup)
json.dump({str(k):{'subs':v['subs'],'uniq_payload':v['uniq_payload'],
                   'files':v['files'],'blobs':len(v['blobs'])} for k,v in stats.items()},
          open('/tmp/build_stats.json','w'),indent=1)
