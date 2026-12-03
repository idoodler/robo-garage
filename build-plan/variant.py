"""Door variants of PARKERA. One PDF per door: set(key) before building.

FÄLLA = flap out, HISSA = lift door, VIPPA = up & over, LYFTA = parallel lift (doors/README.md in the repo).
"""

KEY = 'LYFTA'
ORDER = ['FÄLLA', 'HISSA', 'VIPPA', 'LYFTA']

DATA = {
    'LYFTA': dict(
        repo='parallel lift', what='door', kind='parallel-lift door', mean='to lift', file='lyfta',
        motion='moves out, then up, stays upright', beam=True, angles=[245, 330],
        D=dict(name='Door', mat='MDF 18, paint white', size='492 × 204, 45° chamfer', w=492, h=204, t=18),
        print_first='door modules, mount, case',
        printed=[('Printed door parts (PETG): left + right module,', 'top mount + spacer; print coupon.stl first'),
                 ('Drill template parallel_template.pdf', 'on A4 at 100 % (check the 100 mm bars)')],
        steps='steps 13–15', test='Door: opens (moves out, then up) and closes flush, nothing rubs',
        check16='Door opens by hand without touching anything'),
    'VIPPA': dict(
        repo='up & over', what='door', kind='up-and-over door', mean='to tip', file='vippa',
        motion='tilts up and slides in above the robot', beam=True, angles=[245, 330],
        D=dict(name='Door', mat='MDF 18, paint white', size='492 × 202', w=492, h=202, t=18),
        print_first='modules, tracks, mount, case',
        printed=[('Printed door parts (PETG): left + right module, 2 tracks,', 'top mount + spacer; print coupon.stl first'),
                 ('Printed drill template', 'upover_template.stl')],
        steps='steps 13–15', test='Door: tilts up, slides in above the robot, closes flush, nothing rubs',
        check16='Door: move it with the actuator only (never push it by hand)'),
    'FÄLLA': dict(
        repo='flap out', what='flap', kind='flap', mean='to fold down', file='falla',
        motion='swings up and out to level', beam=True, angles=[340, 420],
        D=dict(name='Flap', mat='MDF 18, paint white', size='492 × 207', w=492, h=207, t=18),
        print_first='lever, mount, case',
        printed=[('Printed door parts (PETG):', 'lever + top mount'),
                 ('Piano hinge', '32 mm wide, cut to 490 (page 10)')],
        steps='steps 13–15', test='Flap: swings up and out to level and closes flush, nothing rubs',
        check16='Flap swings up by hand without touching anything'),
    'HISSA': dict(
        repo='lift door', what='lift door', kind='lift door', mean='to hoist', file='hissa',
        motion='slides straight up behind VEDDINGE', beam=False, angles=[430, 500],
        D=dict(name='Lift panel', mat='MDF 6, paint white', size='496 × 220', w=496, h=220, t=6),
        print_first='door parts + PCB case',
        printed=[('Printed door parts (PETG):', '4 channels, saddle, foot, clamp'),
                 ('2 short pieces of 1.75 mm filament + 1 zip tie', 'channels + actuator')],
        steps='steps 12–15', test='Panel: rises 147 mm, drops back onto the tray by itself, nothing rubs',
        check16='Panel slides up by hand and drops back by itself'),
}

MEANS = {'PARKERA': ('robot garage', 'to park'), 'METOD': ('cabinet', 'IKEA part'), 'RULLA': ('drawer', 'to roll'),
         'KILA': ('ramp', 'to wedge'), 'VAKTA': ('light barrier', 'to guard'), 'STYRA': ('top box + electronics', 'to steer')}


def v():
    return DATA[KEY]


def set(key):
    global KEY
    KEY = key
    import geometry as G
    G.ANGLES_V[:] = DATA[key]['angles']


def door_steps():
    """step number -> module pills for the step headers"""
    m = {1: ['METOD'], 2: ['METOD'], 3: ['STYRA'], 4: ['METOD'], 5: ['RULLA', 'KILA'], 6: ['RULLA'], 7: ['RULLA'],
         8: ['RULLA'], 9: ['RULLA'], 10: ['RULLA'], 11: ['RULLA'], 16: ['RULLA'], 17: ['STYRA'], 18: ['PARKERA'], 19: ['PARKERA']}
    if v()['beam']:
        m[12] = ['VAKTA']; m[13] = m[14] = m[15] = [KEY]
    else:
        m[12] = m[13] = m[14] = m[15] = [KEY]
    return m


def family():
    """cover boxes: (name, what, meaning, steps)"""
    out = [('METOD', 'cabinet', 'IKEA part', 'steps 1–4')]
    if v()['beam']:
        out += [('RULLA', 'drawer', 'to roll', 'steps 5–11, 16'), ('KILA', 'ramp', 'to wedge', 'step 5'),
                ('VAKTA', 'light barrier', 'to guard', 'step 12'), (KEY, v()['what'], v()['mean'], 'steps 13–15')]
    else:
        out += [('RULLA', 'drawer', 'to roll', 'steps 5–11, 16'), ('KILA', 'ramp', 'to wedge', 'step 5'),
                (KEY, v()['what'], v()['mean'], 'steps 12–15')]
    out += [('STYRA', 'top box', 'to steer', 'steps 3, 17')]
    return out


# ---------------------------------------------------------------- hardware, numbered per door
_ALL4 = ('LYFTA', 'VIPPA', 'FÄLLA', 'HISSA')


def _q(q, use, keys=_ALL4):
    return {k: (q, use) for k in keys}


HW_ALL = [  # key, picture, label, {door: (qty, use)}
    ('s4x25', 'screw', '4 × 25', {**_q(26, 'tray → cheeks, rails, J + K, top mount', ('LYFTA', 'VIPPA', 'FÄLLA')),
                                  'HISSA': (20, 'tray → cheeks, rails')}),
    ('s4x40', 'screw', '4 × 40', _q(4, 'cheek → top rail')),
    ('s35x30', 'screw', '3.5 × 30', _q(3, 'top rail → VEDDINGE')),
    ('s35x16', 'screw', '3.5 × 16', {**_q(22, 'angles → cheeks / sides, door brackets', ('LYFTA', 'VIPPA')),
                                     'FÄLLA': (16, 'angles → cheeks / sides'), 'HISSA': (28, 'angles → cheeks / sides, channels')}),
    ('s35x12', 'screw', '3.5 × 12', _q(16, 'angles → VEDDINGE, fascia')),
    ('angle', 'angle', '30 × 30', _q(8, '4 VEDDINGE + 4 fascia')),
    ('shim', 'shim', '2 mm', _q(5, 'behind VEDDINGE')),
    ('dowel', 'dowel', 'Ø6 × 30', _q(7, 'legs + ramp wedge')),
    ('m8', 'bolt', 'M8 × 35', _q(2, '+ nut + 1 washer each: wheels')),
    ('m6', 'bolt', 'M6', {**_q(2, '+ nyloc + washers: actuator', ('LYFTA', 'VIPPA', 'FÄLLA')), 'HISSA': (1, '+ nut: actuator foot')}),
    ('s4x30', 'screw', '4 × 30', _q(6, 'worktop through METOD rails')),
    ('s4x16', 'screw', '4 × 16', {**_q(4, 'PCB case under the top', ('LYFTA', 'VIPPA', 'FÄLLA')),
                                  'HISSA': (8, 'PCB case (4), actuator foot + clamp (4)')}),
    ('m4', 'bolt', 'M4 × 25', _q(4, '+ nuts: fan on the back panel')),
    ('felt', 'felt', 'Ø30', _q(4, 'under the METOD sides')),
    ('s3x20', 'screw', '3 × 20', _q(2, 'sensor on its block', ('LYFTA', 'VIPPA', 'FÄLLA'))),
    ('s4x20', 'screw', '4 × 20', {'LYFTA': (8, 'door modules (4 each)'), 'VIPPA': (8, 'door modules (4 each)')}),
    ('s3x16', 'screw', '3 × 16', {'VIPPA': (6, 'tracks (3 each)')}),
    ('s35x25', 'screw', '3.5 × 25', {'FÄLLA': (3, 'lever on the flap')}),
    ('m3', 'bolt', 'M3 × 16', {'HISSA': (1, '+ nut: saddle on the panel')}),
]


def hw_list():
    out, n = [], 0
    for key, kind, lab, per in HW_ALL:
        if KEY in per:
            n += 1
            q, use = per[KEY]
            out.append((n, kind, lab, q, use, key))
    return out


def hn(key):
    for n, kind, lab, q, use, k in hw_list():
        if k == key:
            return n
    raise KeyError((KEY, key))


def hq(key):
    for n, kind, lab, q, use, k in hw_list():
        if k == key:
            return q
    raise KeyError((KEY, key))
