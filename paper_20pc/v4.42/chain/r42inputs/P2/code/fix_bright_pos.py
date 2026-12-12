"""tier-3 bright stars: use the record bright-star products' read positions (t1_ra/t1_dec at the block epoch) instead of
a linear Hipparcos propagation (binary orbits: alpha Cen A, Sirius A off by 2-5 arcsec)."""
import json, glob, os
fix = {"A002_X85dcf7_X69d": (219.87036208264402, -60.8327197894319, 0.001), "A002_Xcc626d_X579": (101.28327699279089, -16.72250111732557, 378.9),
       "A002_Xb83979_X761": (279.2359314353861, 38.78501764753383, 130.23), "A002_X828760_Xe46": (344.4142061118552, -29.622895584979084, 0.001)}
J = {j["eb"]: j for j in json.load(open("code/p2_jobs_tier3.json"))}
for eb, (ra, dec, plx) in fix.items():
    j = dict(J[eb]); j.update(np=4, batch_gb=4, cap_GB=16, mirror="https://almascience.nao.ac.jp")
    j["gaia"] = dict(ra=ra, dec=dec, pmra=0.0, pmdec=0.0, parallax=plx, radial_velocity=0.0,
                     source="record bright-star product read position (t1_ra/t1_dec at the block epoch; parallax 0.001 = barycentric convention)")
    J[eb] = j
    for q in glob.glob("queue/*_%s.json" % eb):
        os.remove(q)
    json.dump(j, open("queue/%03d_%s.json" % (j["order"], eb), "w"), indent=1)
    print("queued", eb)
json.dump(list(J.values()), open("code/p2_jobs_tier3.json", "w"), indent=1)
