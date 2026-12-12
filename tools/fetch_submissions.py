import json,os,sys,time,threading
import subprocess
from concurrent.futures import ThreadPoolExecutor
ACC={'meipork':'/tmp/c12.txt','nanmeless':'/tmp/c9.txt','lsssj':'/tmp/c.txt'}
UID={'meipork':'6a1ee55a05b7e333410f769f','nanmeless':'6ad1d3f6193e507d8efd770e','lsssj':'6ae546be1dac5d235b3a6c76'}
probs=json.load(open('/tmp/problems10.json'))
pid2no={p['pid']:(p['ID'],p['name'],p['title']) for p in probs}
subs=json.load(open('/tmp/subs_all_accounts.json'))
OUT='/tmp/psub_raw'
os.makedirs(OUT,exist_ok=True)
tasks=[]
seen=set()
for acct,rows in subs.items():
    for r in rows:
        pid=r.get('problem_id')
        if pid not in pid2no: continue
        sid=r['_id']
        if sid in seen: continue
        seen.add(sid)
        tasks.append((acct,sid,pid))
print('待拉取',len(tasks),flush=True)
lock=threading.Lock(); done=[0]
def work(t):
    acct,sid,pid=t
    d=os.path.join(OUT,str(pid2no[pid][0])); os.makedirs(d,exist_ok=True)
    fp=os.path.join(d,sid+'.json')
    if os.path.exists(fp) and os.path.getsize(fp)>200: 
        with lock: done[0]+=1
        return
    ck=open(ACC[acct]).read().strip()
    for _ in range(3):
        r=subprocess.run(['curl','-sk','-m','30','-b',f'cannjudge_auth={ck}',
            f'https://cannjudge.cn/api/submissions/{sid}'],capture_output=True,text=True).stdout
        try:
            d0=json.loads(r)
            if isinstance(d0,dict) and d0.get('_id'):
                json.dump(d0,open(fp,'w'),ensure_ascii=False); break
        except: time.sleep(1)
    with lock:
        done[0]+=1
        if done[0]%200==0: print('进度',done[0],'/',len(tasks),flush=True)
with ThreadPoolExecutor(max_workers=6) as ex:
    list(ex.map(work,tasks))
print('完成',done[0],flush=True)
