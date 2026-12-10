#!/usr/bin/env python3
"""从平台拉取每次提交的官方存档源码 + 完整结果"""
import json,os,subprocess,time,sys
ACC={'m':'/tmp/c12.txt','n':'/tmp/c9.txt','l':'/tmp/c.txt'}
def get(sid):
    for who,ckf in ACC.items():
        ck=open(ckf).read().strip()
        r=subprocess.run(['curl','-sk','-m','25','-b',f'cannjudge_auth={ck}',
            f'https://cannjudge.cn/api/submissions/{sid}'],capture_output=True,text=True)
        try: d=json.loads(r.stdout)
        except: continue
        if 'message' not in d and '_id' in d:
            return who,d
    return None,None
if __name__=='__main__':
    L=json.load(open('/tmp/gp/data/submissions_all.json'))
    outdir='/tmp/sub_archive'; os.makedirs(outdir,exist_ok=True)
    have=set(f[:-5] for f in os.listdir(outdir) if f.endswith('.json'))
    todo=[x for x in L if x['sid'] not in have]
    print(f'账本 {len(L)} 条，已有 {len(have)} 条，待拉 {len(todo)} 条')
    ok=0; fail=0
    for i,x in enumerate(todo):
        sid=x['sid']
        who,d=get(sid)
        if d is None:
            fail+=1
            if fail<=5: print(f'  [{i+1}] {sid} 失败')
            continue
        d['_ledger']=x; d['_account']=who
        json.dump(d,open(f'{outdir}/{sid}.json','w'),ensure_ascii=False)
        ok+=1
        if (i+1)%50==0: print(f'  进度 {i+1}/{len(todo)}  ok={ok} fail={fail}',flush=True)
        time.sleep(0.05)
    print(f'完成 ok={ok} fail={fail}')
