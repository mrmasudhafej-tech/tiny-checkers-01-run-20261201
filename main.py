import json,os,urllib.request
class Abort(Exception):pass
U=os.environ["MAKEFUN_ENV_URL"]
NM=["abcdefgh"[(i%4)*2+(i//4)%2]+str(i//4+1)for i in range(32)]
TR=bytes.maketrans(b".bBwW",b"\x00\x01\x02\x03\x04")
N=[[(lambda a,b:b*4+a//2 if 0<=a<8 and 0<=b<8 else-1)(x+dx,y+dy)for dx,dy in((-1,-1),(1,-1),(-1,1),(1,1))]for i in range(32)for x,y in[((i%4)*2+(i//4)%2,i//4)]]
MN = (-2,7,3,7,1,1,1,-1,1,7,7,3,6,10,10,4,8,14,14,10,15,19,19,13,19,21,21,21,0,0,0,-2)
KG = (-3,1,3,-1,1,5,3,-1,1,5,7,3,5,9,7,3,3,7,9,5,3,7,5,1,-1,3,5,1,-1,3,1,-3)


def dfs(a,s,k,b,sd,tk,out,path):
    any=False
    ds=range(4)if k else(2,3)if sd>0 else(0,1)
    for d in ds:
        m=N[s][d]
        if m<0 or(t:=N[m][d])<0:
            continue
        q=b[m]
        if not q or(q<3)==(sd>0)or tk>>m&1:
            continue
        if b[t]and not tk>>t&1 and t not in path:
            continue
        any=True
        nk=tk|1<<m
        if not k and(t//4==7 if sd>0 else t//4==0):
            out.append((a,t,nk,path+(t,),True))
        else:
            dfs(a,t,k,b,sd,nk,out,path+(t,))
    if not any and tk:
        out.append((a,s,tk,path,False))


def gen(b,sd):
    out=[];us=(1,2)if sd>0 else(3,4)
    for s,p in enumerate(b):
        if p in us:
            dfs(s,s,p%2==0,b,sd,0,out,(s,))
    if out:
        return out
    for s,p in enumerate(b):
        if p in us:
            k=p%2==0
            for d in(range(4)if k else(2,3)if sd>0 else(0,1)):
                if(t:=N[s][d])>=0 and not b[t]:
                    out.append((s,t,0,(s,t),not k and(t//4==7 if sd>0 else t//4==0)))
    return out


def apply(b,mv):
    s,e,tk,path,cr=mv
    a=bytearray(b);p=a[s];a[s]=0
    while tk:
        l=tk&-tk;a[l.bit_length()-1]=0;tk^=l
    a[e]=p+1 if cr else p
    return bytes(a)


def ev(b):
    s=n=0
    for i,p in enumerate(b):
        if p:
            n+=1;j=i if p<3 else 31-i;v=(100+MN[j])if p%2 else(160+KG[j]);s+=v if p<3 else-v
    return s+int(s*(24-n)/80)


NN=[0];LIM=12000;TT={};INF=10**9


def srch(b,sd,d,al,be):
    NN[0]+=1
    if NN[0]>LIM:raise Abort
    mv=gen(b,sd)
    if not mv:return -99999
    if d<=0:
        mv=[m for m in mv if m[2]]
        if not mv:return ev(b)*sd
    a0=al;e=None if d<=0 else TT.get((b,sd));bm=None
    if e and e[0]>=d:
        bm=e[3];f=e[2]
        if f==0 or(f==1 and e[1]>=be)or(f==-1 and e[1]<=al):return e[1]
    mv.sort(key=lambda m:(m!=bm,-m[2].bit_count(),not m[4]))
    best=-INF
    for m in mv:
        sc=-srch(apply(b,m),-sd,d-1,-be,-al)
        if sc>best:best=sc;bm=m
        if best>al:al=best
        if al>=be:break
    if d>0:TT[(b,sd)]=(d,best,0 if a0<best<be else(1 if best>=be else-1),bm)
    return best


def choose(b,sd):
    mv=gen(b,sd)
    if len(mv)==1:return mv[0]
    NN[0]=0;TT.clear();best=mv[0]
    try:
        for d in range(1,13):
            mv.sort(key=lambda m:(m!=best,-m[2].bit_count(),not m[4]))
            al=-INF
            for m in mv:
                sc=-srch(apply(b,m),-sd,d-1,-INF,-al)
                if sc>al:al=sc;best=m
    except Abort:
        pass
    return best


def post(p,body):
    req=urllib.request.Request(U+p,data=json.dumps(body).encode())
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)
    except Exception:
        return{"status":"bad"}


def main():
    while 1:
        g=post("/game",{})
        if g.get("status")=="done":
            break
        while g.get("status")=="your_move":
            m=choose(g["position"].split()[0].encode().translate(TR),1 if g["colour"]=="black" else-1)
            h=post("/move",{"game":g["game"],"move":"".join(NM[s] for s in m[3])})
            g=h if h.get("status")in("your_move","over")else post("/game",{})


if __name__=="__main__":main()
