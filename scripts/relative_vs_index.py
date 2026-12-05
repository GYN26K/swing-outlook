"""Do top-ranked stocks beat their own index, and do the weakest fall behind it? Gross of costs.
Run after `swingoutlook study`. Writes reports/relative_vs_index.csv."""
import json, numpy as np, pandas as pd
from swingoutlook import research as R, study
from swingoutlook.data import CACHE, load_cached
meta=pd.read_csv(CACHE.parent/"constituents.csv"); syms=sorted(set(meta.symbol))
u=R.build_universe(syms,load_cached,meta,CACHE.parent/"fundamentals")
model=json.load(open("reports/model.json"))
idxmap={"Nifty 100 (large caps)":"NIFTY50","Nifty Midcap 150":"NIFTYMIDCAP","Nifty Bank":"BANKNIFTY"}
rows=[]
for g,(lists,mv) in study.GROUPS.items():
    gs=sorted(set(meta.loc[meta["index"].isin(lists),"symbol"]))
    el=study.eligible_mask(u,gs,mv)
    ix=load_cached(idxmap[g]); ixf={}
    for h,d in study.HORIZONS.items():
        fwd=R.forward(u,d).where(el)
        ifwd=((ix["close"].shift(-d)/ix["open"].shift(-1)-1)*100).reindex(u.close.index)
        ex=fwd.sub(ifwd,axis=0)
        n=3 if g=="Nifty Bank" else 10
        scores={"first model":u.feats[f"tech_{h}"].where(el)}
        w=model["weights"][g].get(h)
        if w: scores["new model"]=R.composite(u,w,el)
        for name,sc in scores.items():
            for per,(a,b) in {"train 2012-24":study.TRAIN,"last 2 years":study.TEST}.items():
                dates=sc.loc[a:b].index[::d]
                top,bot,tb,bb,sp=[],[],[],[],[]
                for dt in dates:
                    s=sc.loc[dt].dropna(); e=ex.loc[dt]
                    if len(s)<2*n or e.dropna().empty: continue
                    t=e[s.nlargest(n).index].dropna(); bo=e[s.nsmallest(n).index].dropna()
                    if t.empty or bo.empty: continue
                    top.append(t.mean()); bot.append(bo.mean()); tb.append((t>0).mean()); bb.append((bo<0).mean()); sp.append(t.mean()-bo.mean())
                sp=np.array(sp); tst=sp.mean()/sp.std()*np.sqrt(len(sp)) if len(sp)>2 else np.nan
                rows.append(dict(group=g,horizon=h,model=name,period=per,periods=len(sp),
                  top_vs_index=round(np.mean(top),2),top_beat_pct=round(100*np.mean(tb),1),
                  bottom_vs_index=round(np.mean(bot),2),bottom_lag_pct=round(100*np.mean(bb),1),
                  spread=round(sp.mean(),2),spread_t=round(tst,2)))
df=pd.DataFrame(rows); pd.set_option("display.width",250); pd.set_option("display.max_columns",20)
print(df.to_string(index=False)); df.to_csv("reports/relative_vs_index.csv",index=False)
