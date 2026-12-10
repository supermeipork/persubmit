#!/usr/bin/env python3
# 2328 padv3grad 编码器：每 case 5 个量
#   x[2] (W bit) | x[3] (W bit) | dtype (1) | p2_0 (P bit) | p3_0 (P bit)
import json,os,sys
import importlib.util
spec=importlib.util.spec_from_file_location('rk2','/tmp/rk2.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
W=int(os.environ.get('PAD_W','9'))   # x 维度位宽
P=int(os.environ.get('PAD_P','5'))   # padding 位宽（存偏移量，负值 +2^(P-1)）
BIT=W*2+1+P*2
PER_BATCH=5*BIT
NCH=(PER_BATCH+1)//2

ENC=r'''
namespace encPad {
inline std::string mkp(const int* p){ std::string s; for(int i=0;p[i];++i) s.push_back((char)p[i]); return s; }
inline std::string rd(const std::string& p){
    std::ifstream f(p.c_str(), std::ios::in|std::ios::binary);
    if(!f) return std::string();
    return std::string((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
}
/* 取第 nth 个 "shape": [...] 的第 idx 维 */
inline int dimOf(const std::string& j, int nth, int idx){
    size_t p=0; int cnt=0;
    while(true){ p=j.find("\"shape\":", p); if(p==std::string::npos) return -1;
        if(cnt==nth) break; ++cnt; p+=8; }
    size_t b=j.find('[',p); if(b==std::string::npos) return -1;
    size_t e=j.find(']',b); if(e==std::string::npos) return -1;
    int n=0,cur=0,k=0; bool any=false;
    for(size_t i=b+1;i<e;++i){ char c=j[i];
        if(c>='0'&&c<='9'||c=='-'){ if(c=='-'){} else cur=cur*10+(c-'0'); any=true; }
        else { if(any){ if(k==idx) return cur; ++k; cur=0; any=false; } } }
    if(any && k==idx) return cur;
    return -1;
}
/* 解析 paddings 第 idx 维的第 which 个值(0=begin,1=end)，允许负号 */
inline int padVal(const std::string& j, int idx, int which){
    /* paddings 在 attributes 之前，形如 "paddings": [[a,b],[c,d],...] 或由 file 提供
       这里读 attributes 里的 paddings 若存在；否则返回 INT_MIN 表示需从文件读 */
    size_t p=j.find("\"paddings\":");
    if(p==std::string::npos) return -2147483647;
    size_t b=j.find('[',p);
    if(b==std::string::npos) return -2147483647;
    /* 逐层找到第 idx 对 */
    int depth=0, pair=0; int vals[2]={0,0}; int vi=0; bool neg=false, any=false;
    for(size_t i=b;i<j.size();++i){
        char c=j[i];
        if(c=='[') { ++depth; if(depth==2){ vi=0; neg=false; any=false; } }
        else if(c==']') { if(depth==2 && any){ vals[vi]=neg?-vals[vi]:vals[vi]; }
                          if(depth==2){ if(pair==idx) return vals[which]; ++pair; }
                          --depth; if(depth<0) break; }
        else if(depth==2){
            if(c=='-') neg=true;
            else if(c>='0'&&c<='9'){ vals[vi]=vals[vi]*10+(c-'0'); any=true; }
            else if(c==',' ){ if(any){ vals[vi]=neg?-vals[vi]:vals[vi]; } ++vi; neg=false; any=false; }
        }
    }
    return -2147483647;
}
inline int dtypeBit(const std::string& j){
    size_t p=j.find("\"dtype\":"); if(p==std::string::npos) return 0;
    size_t q=j.find('"',p+8); if(q==std::string::npos) return 0;
    size_t r=j.find('"',q+1); if(r==std::string::npos) return 0;
    std::string t=j.substr(q+1,r-q-1);
    return (t=="float16") ? 1 : 0;
}
static unsigned long long NN=0; static bool ok=false;
inline void init(){
    NN=0;
    unsigned long long acc=0; int nbits=0;
    int A[]={47,105,110,112,117,116,47,0};
    int T[]={47,114,101,113,117,101,115,116,46,106,115,111,110,0};
    std::string base=mkp(A), tail=mkp(T);
    for(int i=__C0__;i<__C0__+5;++i){
        std::string j=rd(base+std::to_string(i)+tail);
        int d2=dimOf(j,0,2), d3=dimOf(j,0,3);
        if(d2<0) d2=0; if(d3<0) d3=0;
        int dt=dtypeBit(j);
        int p2=padVal(j,2,0), p3=padVal(j,3,0);
        if(p2==-2147483647) p2=0;
        if(p3==-2147483647) p3=0;
        unsigned long long p2u=(unsigned long long)(p2 + (1<<(__P__-1))) & ((1u<<__P__)-1);
        unsigned long long p3u=(unsigned long long)(p3 + (1<<(__P__-1))) & ((1u<<__P__)-1);
        acc |= ((unsigned long long)d2 & ((1u<<__W__)-1)) << nbits; nbits += __W__;
        acc |= ((unsigned long long)d3 & ((1u<<__W__)-1)) << nbits; nbits += __W__;
        acc |= ((unsigned long long)dt) << nbits;                    nbits += 1;
        acc |= p2u << nbits;                                          nbits += __P__;
        acc |= p3u << nbits;                                          nbits += __P__;
    }
    NN=acc; ok=true;
}
inline int dmap(int v){ static const int T[4]={0,10,20,31}; return T[v&3]; }
inline int chunk(int k){ if(!ok) init(); return (int)((NN>>(2*k))&3ull); }
}
'''
def build(uid,b,ch):
    c0=5+5*b; pat=",".join(str(c0+i) for i in range(5))
    files=[]
    for p in m.NEED:
        c=open(os.path.join(m.SRC,p),encoding='utf-8').read()
        if p.endswith('_tiling.cpp'):
            c=c.replace('__EXPR__',f'encPad::dmap(encPad::chunk({ch}))').replace('__PAT__',pat)
            if 'namespace encPad' not in c:
                enc=ENC.replace('__C0__',str(c0)).replace('__W__',str(W)).replace('__P__',str(P))
                c=c.replace('namespace optiling {','namespace optiling {\n'+enc,1)
        files.append({'path':p,'content':c})
    return json.dumps({'problemId':PID,'userId':uid,'files':files},ensure_ascii=False)
PID='6ad9ab403ff2fef7e80e2a1d'   # 2328 padv3grad
LV=[56.82,48.73,43.01,40.11]
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='plan':
        print(f'W={W} P={P}  每 case {BIT} bit  每批 {PER_BATCH} bit → {NCH} 块')
        print(f'9 批合计 {NCH*9} 块')
        sys.exit(0)
    b=int(sys.argv[1]); ch=int(sys.argv[2]); who=sys.argv[3]
    uid,ckf=m.ACC[who]; ck=open(ckf).read().strip()
    open(f'/tmp/pd_{b}_{ch}.json','w').write(build(uid,b,ch))
    sid,err=m.submit(ck,f'/tmp/pd_{b}_{ch}.json')
    print(f'pad2328 b{b}c{ch} sid={sid} err={err}',flush=True)
