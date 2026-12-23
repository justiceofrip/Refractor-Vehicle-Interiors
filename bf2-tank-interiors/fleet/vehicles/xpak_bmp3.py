"""BMP-3: two-man turret with the 100 mm gun and the 30 mm beside it, driver in the middle of the nose. DICE already built the troop bay; it stays."""
from kit import *
import kit, re
VEH, ART_SET = 'xpak_bmp3', 'ru'; CAMERA = 'xpak_bmp3_CameraDriver'
HULLP, TUR, SPR, GUN = 0, 1, 3, 2
PAL = dict(paint=(.565, .600, .540), paintd=(.325, .360, .320), white=(.590, .615, .555), dark=(.215, .240, .225), olive=(.230, .270, .200), vinyl=(.150, .125, .100), gunwhite=(.515, .540, .480))
RC = (0, .754, .88); BORE = [(0, (0, .754, .985), .85, 1.20)]; GRIME = .34; FL = .36; HF = -.34; kit.FLOOR_Z[0] = FL
EYE = V(-.47, 1.06, 1.40); CAM_BACK = V(0, -.125, .015); UP, DOWN = 14, 3
CMD = V(.48, .48, 1.34); EYES = [CMD]; INSIDE = ((1, 2), [(.92, .75), (.86, 1.2), (.62, 1.50), (-.62, 1.50), (-.86, 1.2), (-.92, .75), (-.86, .2), (-.5, -.2), (.5, -.2), (.86, .2)], .9, 1.75)
_c = ['xpak_bmp3_CameraPass%d' % k for k in (1, 2, 3, 4)]; SHOTCAMS = _c[:3]
VIEWS = dict(commander=(CMD, -26, -14, 100), breech=(V(-.02, .02, 1.36), 2, -14, 98), left=(EYE + CAM_BACK, -82, -14, 95), right=(EYE + CAM_BACK, 72, -12, 95), down=(EYE + CAM_BACK, 0, -42, 92), rear=(V(.0, 1.05, 1.40), 180, -16, 100), driver=(V(0, 2.05, .56), 0, -8, 95))
LIGHTS = [((-.04, .66, 1.49), 2.8, .05), ((.12, 1.18, 1.48), 1.6, .05), ((-.45, 2.1, .74), 1.4, .05), ((.45, 2.1, .74), 1.4, .05), ((-.47, 1.34, 1.04), .32, .05), ((0, -.2, .70), 1.2, .05)]
OLD = V(-.361, 1.830, 1.405)                                # DICE's camera; the main gun hangs on it, so the gun gets the difference back
def EDIT(con, twk):
    # the sight pitched with the barrels about the gun trunnion; give it a pivot of its own at the gunner's eye, fed by the same stick
    con, a = re.subn(r'(ObjectTemplate\.geometryPart 2\r?\n)ObjectTemplate\.addTemplate TNK_bmp3_hud\r?\n', r'\1', con); con, b = re.subn(r'(ObjectTemplate\.addTemplate TNK_bmp3_barrels(\r?\n)ObjectTemplate\.setPosition [^\r\n]*\r?\n)', r'\1ObjectTemplate.addTemplate TNK_bmp3_hud\2ObjectTemplate.setPosition 0/0/0\2', con)
    d = OLD - EYE - CAM_BACK; twk, c = re.subn(r'(ObjectTemplate\.addTemplate xpak_bmp3_Maingun(\r?\n))', lambda k: k[1] + 'ObjectTemplate.setPosition %.5f/%.5f/%.5f' % (d[0], d[2], d[1]) + k[2], twk)
    i = re.search(r'ObjectTemplate\.activeSafe RotationalBundle TNK_bmp3_hud\r?\n', twk).end(); twk, e = twk[:i] + re.sub(r'(ObjectTemplate\.setAcceleration 800/320/0(\r?\n))', r'\1ObjectTemplate.setInputToPitch PIMouseLookY\2ObjectTemplate.regulatePitch -0.08/0.55\2', twk[i:], count=1), 1
    assert (a, b, c) == (1, 1, 1), (a, b, c); return con, twk
part(TUR); k0 = len(polys); PLAN = [(RC[0] + math.cos(math.radians(a)) * r, RC[1] + math.sin(math.radians(a)) * r) for a, r in ((0, .97), (32, .95), (58, .92), (80, .84), (100, .84), (122, .92), (148, .95), (180, .97), (210, 1.0), (240, 1.03), (270, 1.05), (300, 1.03), (330, 1.0))]
R = planrings(PLAN, RC, [(1.11, .97), (1.34, .92), (1.50, .84), (1.575, .62)]); turret(R, RC, RC, 1.03, skirt=.13)
s = Sight(EYE, UP, DOWN, hw=.33); s.open_shell(k0); hatch(.46, .42, 1.575, .27, .09, start=k0, windows=5, spread=210); hatch(-.44, .40, 1.575, .245, .035, start=k0); s.build(TUR, SPR); part(TUR); gunner(EYE)
lamp(-.04, .66, 1.572, .055); lamp(.12, 1.18, 1.562, .05)
unit((-.87, .84, 1.20), .32, .189, .09, 'swA', face(88, 0)); unit((-.85, .54, 1.24), .18, .18, .09, 'icom', face(100, 0), 'olive'); unit((-.78, .28, 1.16), .26, .16, .08, 'loader', face(116, 0)); unit((-.44, .02, 1.24), .28, .21, .10, 'tis', face(152, 0))
cyl((.46, .98, 1.50), (.46, .91, 1.47), .056, 'dark', 10); box((.46, 1.05, 1.50), (.22, .15, .13), 'dark', ch=.02); cyl((.46, .91, 1.47), (.46, .87, 1.46), .043, 'rubber', 10, r1=.052)
unit((.62, 1.34, 1.25), .32, .235, .12, 'cid', face(-24, 6)); unit((.62, 1.30, 1.08), .30, .11, .10, 'kbd', face(-24, -34)); unit((.87, .92, 1.20), .32, .152, .14, 'radio', face(-84, 0), 'olive'); unit((.87, .58, 1.18), .26, .195, .10, 'master', face(-94, 0)); unit((.80, .28, 1.18), .16, .21, .09, 'swB', face(-114, 0))
seat(.48, .32, .68, .40, .38); pedestal(.48, .30, FL, .64)
tankgun(GUN, 0, 1.197, .60, 1.40, .28, .27, .052, .105, shield=(.36, .50)); autocannon(GUN, .215, 1.235, .78, 1.40, feed=1, shield=(.24, .40), w=.11, h=.15); part(TUR)
box((.44, 1.12, .80), (.22, .34, .26), 'olive', ch=.02); label((.44, .949, .82), (1, 0, 0), (0, 0, 1), .19, .093, 'semi')
# autoloader arm behind the breech and the ready rounds round the back of the basket
box((-.02, .02, 1.20), (.20, .34, .09), 'steel', ch=.015); cyl((-.02, -.10, 1.27), (-.02, .20, 1.27), .052, 'olive', 12, caps='both'); cyl((-.02, .20, 1.27), (-.02, .31, 1.27), .052, 'bright', 12, r1=.012, caps='end'); box((-.02, -.13, .92), (.10, .08, .52), 'steel'); label((-.02, -.151, 1.20), (-1, 0, 0), (0, 0, 1), .16, .078, 'warn_recoil')
cabinet((.36, -.11, 1.20), (.36, .10, .22), 'olive', 0, 'y+', 2); bottle(-.60, .02, 1.12, .26, .05, (-.7, -.7, 0)); basket(RC[0], RC[1], .84, FL, 1.11, posts=(18, 90, 160, 215, 325), tile=.42)
pipe([(-.92, .66, 1.14), (-.90, 1.10, 1.14), (-.62, 1.48, 1.15), (-.46, 1.54, 1.16)]); pipe([(.92, .66, 1.14), (.90, 1.10, 1.14), (.62, 1.48, 1.15), (.34, 1.55, 1.16)]); handle((.80, .30, 1.42), (.84, .54, 1.42), (-.05, 0, -.02)); handle((-.80, .30, 1.42), (-.84, .54, 1.42), (.05, 0, -.02))
# ---- hull
kit.FLOOR_Z[0] = HF; part(HULLP); h0 = len(polys); B_ = [(.84, -.37), (1.0, -.33), (1.01, .10), (1.50, .50), (1.22, .97)]
hull([(-.80, B_), (.60, B_), (1.70, B_), (2.30, [(.82, -.37), (.98, -.33), (1.0, .10), (1.44, .50), (1.08, .89)]), (2.95, [(.70, -.32), (.94, -.26), (.98, .10), (1.30, .48), (.84, .80)]), (3.25, [(.50, -.10), (.80, -.02), (.92, .12), (1.18, .46), (.72, .74)])], floorz=-.34); punch(prism(circ(RC[0], RC[1], RC[2] + .002, 32), .60), h0, only=faces_down)
tread(-.80, .80, -.76, 2.60, HF, .5); bulkhead(-.77, -.98, .98, -.32, .92, 1)
for g in (-1, 1): shells(g * .97, .10, -.10, 6, 3, .16, .15, .054, .14, (-g, 0, 0)); box((g * 1.22, .75, .78), (.36, 1.6, .28), 'olive', ch=.02); label((g * 1.039, .75, .78), (0, -g, 0), (0, 0, 1), .26, .117, 'ready'); lamp(g * .45, 2.1, .905, .05)
driver(0, 2.10, -.32, .82, None, 'did', bars=False); box((.46, 2.30, -.10), (.28, .60, .42), 'paint', ch=.02); unit((.55, 2.80, .38), .24, .15, .08, 'swB', face(-36, 0)); unit((-.55, 2.80, .38), .24, .165, .08, 'brk', face(36, 0)); bottle(-.80, 1.95, HF, .42, .065, (-1, 0, 0))
