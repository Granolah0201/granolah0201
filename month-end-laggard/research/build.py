import json,glob,os,numpy as np,pandas as pd
F={k:{} for k in('open','high','low','close','adj','vol')}
for p in sorted(glob.glob('raw/*.json')):
    s=os.path.basename(p)[:-5]
    try:
        j=json.load(open(p))['chart']['result'][0]; q=j['indicators']['quote'][0]
        a=j['indicators'].get('adjclose',[{}])[0].get('adjclose') or q['close']
        ix=pd.to_datetime(np.array(j['timestamp'])+(0 if s.endswith('-USD') else j['meta']['gmtoffset']),unit='s').normalize()
    except Exception as e: print('FAIL',s,str(e)[:60]); continue
    for k,v in dict(open=q['open'],high=q['high'],low=q['low'],close=q['close'],adj=a,vol=q['volume']).items():
        x=pd.Series(v,index=ix,dtype=float); F[k][s]=x[~x.index.duplicated(keep='last')]
F={k:pd.DataFrame(v).sort_index() for k,v in F.items()}
bad=(F['adj']<=0); F['adj']=F['adj'].mask(bad)
for k,v in F.items():
    v=v[v.index<'2026-12-29']
    v[(v.index>='2003-01-01')&(v.index<'2017-01-01')].to_pickle(f'train/{k}.pkl')
    v[(v.index<'2003-01-01')].to_pickle(f'sealed/old_{k}.pkl'); v[v.index>='2002-01-01'].to_pickle(f'sealed/new_{k}.pkl')
A=F['adj']; info=pd.DataFrame(dict(first=[A[c].first_valid_index() for c in A],last=[A[c].last_valid_index() for c in A],maxabs=[A[c].dropna().pct_change().abs().max() for c in A]),index=A.columns)
print(info.assign(first=info['first'].dt.date,last=info['last'].dt.date).round(2).to_string())
