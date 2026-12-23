"""The vehicle named by $VEH, as the pipeline scripts expect it."""
import os, sys, importlib
sys.path[:0] = [p for p in ('G:/BF2AbramsInterior/fleet/tools', 'G:/BF2AbramsInterior/fleet/vehicles', 'G:/BF2AbramsInterior/tools') if p not in sys.path]
import kit
m = importlib.import_module(os.environ['VEH'])
polys, V, EYE = kit.polys, kit.V, m.EYE
EYES, HULL, LIGHTS, PAL, GRIME = getattr(m, 'EYES', []), 0, m.LIGHTS, getattr(m, 'PAL', {}), getattr(m, 'GRIME', .1)
if __name__ == '__main__': kit.finish()
