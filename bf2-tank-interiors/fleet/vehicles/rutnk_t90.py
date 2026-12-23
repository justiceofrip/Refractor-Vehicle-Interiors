"""T-90: cast two-man turret, gunner left, commander right, 125 mm gun with the autoloader hoist behind it, carousel under the floor."""
from kit import *
import kit
VEH, ART_SET = 'rutnk_t90', 'ru'; CAMERA = 'rutnk_t90_Driver_Camera'
HULLP, TUR, SPR, GUN = 0, 1, 4, 2
PAL = dict(paint=(.545, .560, .525), paintd=(.330, .365, .350), white=(.575, .590, .555), dark=(.225, .262, .262), olive=(.225, .270, .215), vinyl=(.165, .150, .125))
RC = (0, 0, .95); BORE = [(0, RC, .25, .60)]; GRIME = 0.05; FL = -.02; kit.FLOOR_Z[0] = FL
EYE = V(-.56, .50, .84); CAM_BACK = V(0, -.125, .015); UP, DOWN = 20, 5
CMD = V(.56, -.30, .92); EYES = [CMD]
VIEWS = dict(commander=(CMD, -18, -14, 100), breech=(V(.10, -.62, .92), -4, -18, 95), left=(EYE + CAM_BACK, -80, -14, 95), right=(EYE + CAM_BACK, 72, -8, 95), back=(EYE + CAM_BACK, 165, -4, 95), down=(EYE + CAM_BACK, 0, -42, 92), driver=(V(0, 1.45, .10), 0, -10, 95))
LIGHTS = [((-.30, .05, .99), 3.2, .05), ((.35, .35, .97), 3.2, .05), ((.1, -.75, .92), 2.6, .05), ((0, 1.6, .2), 1.6, .05), ((-.56, .80, .52), .35, .05)]
S = Shell(VEH); RR = .95; ZT, ZH = .40, .29
# ---- turret: cast dome, wall follows DICE's casting
part(TUR); k0 = len(polys); R = rings(S, [1], 2, [ZT, .56, .74, .90, 1.0, 1.055], (0, -.05), .07, .035, .55, ref=2, most=16)
skin(R, 'paint', mats=lambda i, c: 'paint'); cap(R[-1], (0, -.15, 1.055), 'paint', flip=True)
annulus(0, 0, RR, R[0], ZT, 'paintd'); ringgear(0, 0, RR, ZH + .02, ZT, skirt=.06)
s = Sight(EYE, UP, DOWN, hw=.325, front=.60); s.open_shell(k0)
hatch(.56, -.42, 1.055, .285, .09, start=k0, windows=5, face_=90, spread=200); hatch(-.56, -.30, 1.055, .255, .035, start=k0)
s.build(TUR, SPR)
part(TUR)
for x, y in ((-.16, .08), (.30, .42)): lamp(x, y, 1.05, .055)
# spall liner pads along the side walls
# gunner
unit((-.56, .76, .37), .44, .20, .10, 'gcdp', face(0, -38)); unit((-1.00, .42, .62), .34, .20, .09, 'swA', face(80, 0)); unit((-1.01, .10, .66), .19, .19, .09, 'icom', face(94, 0), 'olive'); unit((-.98, .16, .47), .26, .15, .08, 'loader', face(92, 0))
grips(-.56, .60, .25); box((-.56, .74, .24), (.20, .18, .10), 'dark', ch=.02); seat(-.56, .34, .20, .40, .40); pedestal(-.56, .32, FL, .16)
box((-.27, .66, .34), (.10, .14, .16), 'steel', ch=.015); cyl((-.27, .59, .34), (-.27, .54, .34), .05, 'steel', 10); box((-.27, .53, .385), (.024, .016, .12), 'steel'); cyl((-.27, .52, .44), (-.27, .45, .44), .017, 'rubber', 8)
# commander: day-night sight under the cupola, hand control, radio
cyl((.56, .20, .975), (.56, .13, .945), .060, 'dark', 10); box((.56, .27, .98), (.24, .16, .14), 'dark', ch=.02); cyl((.56, .13, .945), (.56, .09, .935), .045, 'rubber', 10, r1=.054)
for g in (-1, 1): cyl((.56 + g * .12, .25, .96), (.56 + g * .18, .20, .91), .018, 'rubber', 8)
unit((.72, .72, .74), .36, .264, .13, 'cid', face(-22, 6)); unit((.98, .24, .64), .36, .172, .16, 'radio', face(-86, 0), 'olive'); unit((.99, -.10, .62), .19, .19, .10, 'icom', face(-90, 0), 'olive'); unit((.72, .70, .52), .34, .13, .10, 'kbd', face(-22, -34))
seat(.56, -.42, .22, .40, .38); pedestal(.56, -.42, FL, .18); box((.88, -.62, .58), (.16, .22, .20), 'olive', rot(0, 0, 40), ch=.02)
# autoloader: hoist frame, cassette tray and rammer behind the breech
for g in (-1, 1): box((g * .19, -.60, .40), (.05, .07, .82), 'steel', skip='z-'); box((g * .19, -.52, .74), (.03, .10, .08), 'dark')
box((0, -.60, .80), (.43, .08, .07), 'paintd'); box((0, -.66, .62), (.30, .22, .16), 'paintd', ch=.02); cyl((0, -.56, .62), (0, -.40, .62), .045, 'bright', 10); box((.27, -.62, .62), (.09, .20, .22), 'dark', ch=.015)
box((0, -.44, .30), (.30, .30, .05), 'steel'); cyl((-.06, -.58, .36), (-.06, -.16, .36), .062, 'brass', 10, art='case', caps='both'); tube([(.2, -.70, .70), (.34, -.74, .86), (.30, -.50, 1.0)], .014, 'cable', 5)
unit((-.40, -.78, .66), .26, .20, .10, 'brk', face(168, 0)); unit((-.66, -.68, .58), .20, .20, .10, 'tis', face(142, 0)); cabinet((.30, -.92, .56), (.34, .12, .24), 'paintd', 0, 'y+', 2)
# floor of the turret, with the carousel lid seams
P = circ(0, 0, .90, 24, FL); tread(-1.0, 1.0, -1.0, 1.0, FL, inside=P)
for i in range(24): a, b = P[i], P[(i + 1) % 24]; poly([b, a, a + V(0, 0, .06), b + V(0, 0, .06)], 'paintd', smooth=True)
for d in (35, 90, 160, 215, 325): a = math.radians(d); box((math.cos(a) * .91, math.sin(a) * .91, (FL + ZT) / 2), (.05, .028, ZT - FL), 'paintd', rot(0, 0, d + 90), skip='z-')
bottle(-.70, -.46, FL + .01, .30, .055, (-1, -.6, 0)); ammobox((.30, -.40, FL + .09), (.16, .28, .18), 12); ammobox((-.80, .60, FL + .10), (.14, .26, .20), 30)
pipe([(-1.03, -.30, .60), (-1.05, .10, .50), (-1.00, .55, .50), (-.80, .85, .55)]); pipe([(-1.03, -.30, .57), (-1.05, .10, .47), (-1.0, .56, .47), (-.80, .88, .52)]); pipe([(1.03, -.3, .50), (1.05, .1, .47), (1.02, .52, .48), (.86, .85, .56)]); pipe([(.95, -.35, .82), (.90, .10, .88), (.80, .50, .86), (.62, .82, .80)], .014)
handle((-.86, .10, .93), (-.80, .34, .93), (.05, -.02, -.03)); handle((.93, .10, .84), (.90, .36, .84), (-.05, 0, -.02))
# ---- gun
tankgun(GUN, 0, .822, .10, 1.10, .38, .34, .072, .145, shield=(.44, .60))
autobox = [box((.215, .62, .90), (.075, .40, .11), 'steel'), box((.30, .60, .74), (.13, .24, .20), 'olive', ch=.015), tube([(.26, .62, .83), (.25, .62, .93), (.22, .62, .955)], .03, 'steel', 6)]
# ---- hull
part(HULLP); h0 = len(polys); lim = lambda p: V(np.clip(p[0], -1.0, 1.0), p[1], min(p[2], ZH))
H = rings(S, [0], 1, [-1.20, -.40, .45, 1.10, 1.75, 2.35], (0, -.08), .05, .03, .30, ref=1, limit=lim, most=12)
skin(H, 'paint', flip=True, mats=lambda i, c: 'paintd' if c[2] < -.38 else 'paint'); cap(H[0], (0, -1.20, -.08), 'paint', flip=True); cap(H[-1], (0, 2.35, -.08), 'paint'); punch(prism(circ(0, 0, RR + .012, 32), .0), h0, only=faces_down)
for i in range(24):                                          # carousel drum under the turret floor
    a, b = circ(0, 0, .86, 24)[i], circ(0, 0, .86, 24)[(i + 1) % 24]; z = lambda p, q: V(p[0], p[1], q); poly([z(a, -.50), z(b, -.50), z(b, -.10), z(a, -.10)], 'paintd', smooth=True); poly([z(a, -.10), z(b, -.10), V(0, 0, -.10)], 'paintd')
driver(0, 1.60, -.50, .27, None, 'did'); shells(.45, -1.02, -.20, 4, 2, .20, .20, .065, .14, (0, 1, 0)); cabinet((-.55, -1.06, -.08), (.62, .18, .46), 'paintd', 0, 'y+', 2)
for g in (-1, 1): pipe([(g * .96, -1.1, .16), (g * .96, .4, .16), (g * .93, 1.6, .10)], .018, 'steel'); cabinet((g * .84, 1.35, -.20), (.24, .60, .50), 'paint', 0, 'x-' if g > 0 else 'x+', 1)
bottle(.45, 2.0, -.50, .34, .06, (1, 0, 0))
