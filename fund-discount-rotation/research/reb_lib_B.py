import pickle,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
D='/tmp/claude-0/s/619873087952/scratchpad/lab/r2/'; P=pickle.load(open(D+'reb_B/panel.pkl','rb')); START='2015-06-01'
def nw(y,X,L=5):
    X=np.c_[np.ones(len(y)),X]; c=np.linalg.lstsq(X,y,rcond=None)[0]; u=y-X@c; Z=X*u[:,None]; S=Z.T@Z
    for l in range(1,L+1): G=Z[l:].T@Z[:-l]; S+=(1-l/(L+1))*(G+G.T)
    I=np.linalg.inv(X.T@X); V=I@S@I; return 25200*c[0],c[0]/V[0,0]**.5,c[1:]
class M:
    def __init__(s,start=START,volmin=3e5,drop=(),end='2026-11-30'):
        cal=P['close'].index; s.cal=cal=cal[(cal>=start)&(cal<=end)]; g=lambda k:P[k].reindex(cal); s.C=g('close'); s.raw=g('nav'); s.N=s.raw.ffill(limit=5); s.div=g('div').fillna(0)
        s.R=(s.C+s.div)/s.C.shift(1)-1; s.big=s.R.abs()>.5; s.R=s.R.mask(s.big); d=s.C/s.N-1; s.d=d.where((d>-.6)&(d<1.5)&~(s.N.pct_change(fill_method=None).abs()>.4))
        s.dv=(s.C*g('vol')).rolling(60,min_periods=40).median(); s.liq=s.dv>volmin; s.liq[[x for x in drop if x in s.liq]]=False
        s.z=(s.d-s.d.rolling(126,min_periods=100).mean())/s.d.rolling(126,min_periods=100).std(); s.f=(P['B'].IRX.reindex(cal).ffill()/25200).shift(1).fillna(0); b=P['B'].reindex(cal); s.spy=b.SPY.pct_change(fill_method=None).fillna(0); s.ief=b.IEF.pct_change(fill_method=None).fillna(0)
        wk=[(a.isocalendar()[0],a.isocalendar()[1]) for a in cal]; s.sig=[i for i in range(len(cal)) if i+1==len(cal) or wk[i]!=wk[i+1]]
        e=np.zeros(s.C.shape); cur=np.zeros(s.C.shape[1]); S=set(s.sig); L=s.liq.values
        for i in range(len(cal)):
            e[i]=cur       # held during day i
            # signal day i -> fills close i+1 -> earns from i+2
            if i-1 in S: q=L[i-1].astype(float); cur=q/q.sum() if q.sum() else q*0
        s.We=e; s.ew=pd.Series((e*s.R.fillna(0).values).sum(1),index=cal)
    def picks(s,z=None,sig=None,n=10,keep=40):
        z=(s.z if z is None else z).where(s.liq).values; cols=np.array(s.C.columns); held=[]; out={}
        for i in(sig or s.sig):
            v=z[i]; ok=np.where(~np.isnan(v))[0]
            if len(ok)<20: out[i]=[]; continue
            o=ok[np.argsort(v[ok],kind='stable')]; top=set(o[:keep]); k=[h for h in held if h in top]; held=(k+[x for x in o if x not in k])[:n]; out[i]=list(held)
        return out
    def weights(s,pk,lag=1):
        w=np.zeros(s.C.shape); cur=np.zeros(s.C.shape[1]); n=len(s.cal)
        for i in range(n):
            w[i]=cur
            if i-lag in pk: cur=np.zeros(s.C.shape[1]); cur[pk[i-lag]]=.1
        return w
    def net(s,w,cost=.0015):
        R=s.R.fillna(0).values; t=np.abs(np.diff(np.vstack([np.zeros(w.shape[1]),w]),axis=0)).sum(1); return pd.Series((w*R).sum(1)+(1-w.sum(1))*s.f.values-t*cost,index=s.cal)
    def alpha(s,r,a='2017-01-01',b='2026-11-30',ew=None,extra=None,mask=None,only=None):
        X=pd.DataFrame(dict(ew=s.ew if ew is None else ew,spy=s.spy,ief=s.ief)); X=X[only] if only else X
        m=(s.cal>=a)&(s.cal<=b); m=m&mask if mask is not None else m; return nw((r-s.f)[m].values,X[m].sub(s.f[m],axis=0).values)
def trades(s,pk):
    cols=list(s.C.columns); cum=(1+s.R.fillna(0)).cumprod().values; E=(1+s.ew).cumprod().values; op={}; T=[]
    for i in sorted(pk):
        new=set(pk[i])
        for h in list(op):
            if h not in new: a=op.pop(h); T.append((cols[h],a,i))
        for h in new:
            if h not in op: op[h]=i
    n=len(s.cal); L=[]
    for u,a,b in T:
        if b+1>=n: continue
        k=cols.index(u); L.append((u,s.cal[a],s.cal[b],a+1,b+1,100*(cum[b+1,k]/cum[a+1,k]-1)-.3,100*(E[b+1]/E[a+1]-1)))
    return pd.DataFrame(L,columns='fund entry exit ia ib ret avg'.split())
