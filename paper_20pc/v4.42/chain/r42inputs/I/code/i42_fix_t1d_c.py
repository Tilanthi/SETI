s = open('t1d_basis_r39.py').read()
a = """    if len(W) == len(RS['windows']):
        par.append(('shrink_prior_strength', RS['shrink_prior_strength']))"""
b = """    # r42-I: with the WP-A3 windows every window of the record enters (none left out), so the kept set can equal the
    #   record's; the prior strength is then still re-estimated on the kept windows, as for every other subset (the
    #   record's value was estimated on its own block list), so the deposited value is not imposed here
    if len(W) == len(RS['windows']) and os.environ.get('T1D_RECORD_PRIOR') == '1':
        par.append(('shrink_prior_strength', RS['shrink_prior_strength']))"""
if 'T1D_RECORD_PRIOR' not in s:
    assert a in s, 'K anchor'
    open('t1d_basis_r39.py', 'w').write(s.replace(a, b, 1))
    print('patched t1d_basis_r39 (prior strength)')
