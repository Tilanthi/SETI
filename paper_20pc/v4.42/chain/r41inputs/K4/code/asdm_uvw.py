# T7 r39: reconstruct target-scan uvw tracks from ASDM metadata (Station/Antenna/Scan/Field XML) and evaluate the
# natural-weight dirty beam B(dl,dm) = mean cos(2 pi (u dl + v dm) nu/c).  Retained fraction of a point source at the
# star at the deposited extraction point (-l,-m) is B(2l,2m).
import numpy as np, re, os
C=299792458.0; AS=np.pi/180/3600
def rows(path):
    return re.findall(r'<row>(.*?)</row>', open(path).read(), re.S)
def tag(r,t):
    m=re.search(r'<%s>(.*?)</%s>'%(t,t), r, re.S); return m.group(1).strip() if m else None
def nums(s):
    return [float(x) for x in s.split()]
def load(d):
    st={tag(r,'stationId'):np.array(nums(tag(r,'position'))[2:5]) for r in rows(d+'/Station.xml')}
    ants=[]
    for r in rows(d+'/Antenna.xml'):
        ants.append((tag(r,'name'), st[tag(r,'stationId')], float(tag(r,'dishDiameter'))))
    scans=[]
    for r in rows(d+'/Scan.xml'):
        it=tag(r,'scanIntent'); 
        scans.append(dict(n=int(tag(r,'scanNumber')), t0=int(tag(r,'startTime'))*1e-9, t1=int(tag(r,'endTime'))*1e-9,
                          intent=it, src=tag(r,'sourceName'), fields=tag(r,'fieldName')))
    fields=[]
    for r in rows(d+'/Field.xml'):
        pdir=nums(tag(r,'phaseDir'))[3:5]; fields.append((tag(r,'fieldName'), np.array(pdir)))
    sub=[]
    if os.path.exists(d+'/Subscan.xml'):
        for r in rows(d+'/Subscan.xml'):
            sub.append(dict(n=int(tag(r,'scanNumber')), t0=int(tag(r,'startTime'))*1e-9, t1=int(tag(r,'endTime'))*1e-9,
                            field=tag(r,'fieldName'), intent=tag(r,'subscanIntent')))
    return ants, scans, fields, sub
def target_times(scans, sub, dt=20.0, field=None):
    ts=[]; tsc={s['n'] for s in scans if 'OBSERVE_TARGET' in (s['intent'] or '')}
    if sub:
        for s in sub:
            if s['n'] in tsc and (s['intent'] or '').startswith('ON_SOURCE') and (field is None or s['field']==field):
                n=max(1,int((s['t1']-s['t0'])/dt)); ts.extend(s['t0']+(np.arange(n)+0.5)*(s['t1']-s['t0'])/n)
    else:
        for s in scans:
            if s['n'] in tsc: n=max(1,int((s['t1']-s['t0'])/dt)); ts.extend(s['t0']+(np.arange(n)+0.5)*(s['t1']-s['t0'])/n)
    return np.array(ts)
def uvw_tracks(ants, ts_mjdsec, ra, dec, dish=None):
    from astropy.time import Time
    import astropy.units as u
    pos=np.array([a[1] for a in ants if dish is None or abs(a[2]-dish)<0.5])
    i,j=np.triu_indices(len(pos),1); B=pos[j]-pos[i]          # (nb,3) ITRF metres
    gast=Time(ts_mjdsec/86400.0, format='mjd', scale='utc').sidereal_time('apparent','greenwich').rad
    H=gast-ra                                                  # Greenwich hour angle
    sH,cH=np.sin(H)[:,None],np.cos(H)[:,None]; sd,cd=np.sin(dec),np.cos(dec)
    U=sH*B[:,0]+cH*B[:,1]
    V=-sd*cH*B[:,0]+sd*sH*B[:,1]+cd*B[:,2]
    W=cd*cH*B[:,0]-cd*sH*B[:,1]+sd*B[:,2]
    return U.ravel(),V.ravel(),W.ravel(), len(pos)
def beam(U,V,nu,dl_as,dm_as):
    return float(np.mean(np.cos(2*np.pi*(U*dl_as*AS+V*dm_as*AS)*nu/C)))
