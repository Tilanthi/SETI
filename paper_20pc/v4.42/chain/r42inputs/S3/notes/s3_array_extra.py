"""r42-S3: array of the HD 14055 blocks outside the main-sample window catalogue (added last, refresh), from the
primary-beam FWHM their extraction used: 12 m if FWHM x nu < 24 arcsec x 345 GHz (12 m ~17-18", 7 m ~29-31" at 345 GHz)."""
import json,hashlib,glob
out=[]
for d in ['HD14055_B7_EB_Xd526','HD14055_B7_EB_X25c5e','HD14055_B7_EB_X1663b','HD14055_B7_EB_X17039','HD14055_B7_EB_Xd46']:
    f=sorted(glob.glob('targets/%s/products/*_spw3_result.json'%d))[0]; b=open(f,'rb').read(); r=json.loads(b)
    x=r['primary_beam_fwhm_arcsec']*r['freq_lo_GHz']/345.0
    out.append(dict(eb=r['eb'], product='/data/work/astra-pa/SETI/'+f, sha256=hashlib.sha256(b).hexdigest(), pb_fwhm_arcsec=r['primary_beam_fwhm_arcsec'], nu_lo_GHz=r['freq_lo_GHz'], fwhm_at_345=x, array='12m' if x<24 else '7m'))
print(json.dumps(dict(doc=__doc__, rows=out), indent=1))
