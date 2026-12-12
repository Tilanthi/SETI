#!/usr/bin/env python3
"""r42-I: vocabulary of figure labels (Part 5.2; H main_tex_edits sec. 4), idempotent.  Chain root."""
P = [('fig_n3_r38.py', "ax.set_ylabel('fraction reaching the trigger')", "ax.set_ylabel('fraction reaching the detection threshold')"),
     ('fig_n3_r38.py', "ax.set_xlabel(r'injected power / EIRP$_{90}$')", "ax.set_xlabel(r'injected power / pooled 90 per cent power')"),
     ('fig_n3_r38.py', "label='each window\\'s own recovery at EIRP$_{90}$')", "label='each window\\'s own recovery at the pooled power')"),
     ('events_v412.py', r"\nu-\nu_{\rm cross}", r"\nu-\nu_{\rm cand}"),
     ('t4_figs_r39.py', "label='this survey, coarse windows'", "label='this survey, low-resolution windows'"),
     ('make_fig_context_v410.py', 'label="this survey, coarse windows (%d)"', 'label="this survey, low-resolution windows (%d)"')]
for f, a, b in P:
    s = open(f).read()
    if b in s and a not in s:
        continue
    assert a in s, (f, a)
    s = s.replace(a, b)
    open(f, 'w').write(s)
    print('patched', f)
