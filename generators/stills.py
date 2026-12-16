"""python3 stills.py module out_prefix t1 t2 ... -> PNG stills (for checking layout)"""
import sys, importlib
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import cairocffi as cairo
from pointlib import W, H
m = importlib.import_module(sys.argv[1])
for t in sys.argv[3:]:
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s); m.frame(cr, float(t))
    # mark unsafe zones faintly
    cr.set_source_rgba(1,0,1,0.15); cr.rectangle(0,1536,W,H-1536); cr.fill(); cr.rectangle(950,0,W-950,1536); cr.fill()
    s.write_to_png(f"{sys.argv[2]}_{t}.png")
