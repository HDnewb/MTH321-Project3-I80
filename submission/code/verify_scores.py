"""Independent checks computed directly from per-cell predictions and flux balances."""
from pathlib import Path
import pandas as pd
import numpy as np

def main():
    p=Path(__file__).resolve().parent/'outputs'
    x=pd.read_csv(p/'cells.csv.gz')
    score=(x.observed-x.predicted).abs()
    assert np.allclose(score,x.error)
    assert not x.duplicated(['support','width','issue','horizon','cell','method']).any()
    assert x.groupby(['issue','horizon','cell']).size().eq(72).all()
    x['score']=score
    keys=['support','width','horizon']
    pooled=x.groupby(keys+['method']).score.mean().unstack()
    ref=pd.read_csv(p/'pooled.csv').set_index(keys)
    assert np.allclose(pooled,ref.loc[pooled.index,pooled.columns])
    for h in (10,30,60):
        r=pooled.loc[20,25,h]
        print(h,r.idxmin(),r.min(),100*(1-r.min()/r.Persistence))
    a=x.query("width==25 and support==20 and horizon==60")
    assert len(a)==147*8
    for t in sorted(a.issue.unique()):
        e=a[a.issue!=t].groupby('method').score.mean()
        diff=e.Rusanov-e.Upwind
        assert (diff<0)==(t in (660,720))
        print('Omit',t,'Rusanov minus Upwind',diff)
    for cap in (180,540):
        b=pd.read_csv(p/f'ledger_{cap}.csv')
        err=b.road_veh+b.ramp_queue_veh-b.road_veh.iloc[0]-b.mainline_in_veh-540*b.time_s/3600+b.exit_veh
        assert err.abs().max()<1e-8
    for c in (.9,1.1):
        mode=(-1.)**np.arange(100)
        after=(1-c)*mode+c*np.roll(mode,1)
        assert np.allclose(after,(1-2*c)*mode)
        print('First-step amplitude',c,abs(after[0]))
    print('Forecast, mass and linearised stability checks passed.')

if __name__=='__main__':
    main()
