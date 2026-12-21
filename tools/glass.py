# gemeinsame Glas-Definition: erzeugt JavaFX-CSS und eine Browser-Vorschau
def layers(mid, edge, k=1.0, tall=False, rim=1.0):
    t = 0.35 if tall else 1.0     # Prozentwerte für hohe Flächen kleiner
    a = lambda x: round(x*k, 3)
    return dict(
      rim=f"linear-gradient(to bottom, rgba(255,255,255,{a(0.26*rim)}), rgba(255,255,255,{a(0.07*rim)}) {int(35*t)}%, rgba(255,255,255,{a(0.05*rim)}) {100-int(30*t)}%, rgba(150,185,255,{a(0.20*rim)}))",
      lens=f"radial-gradient(center 50% 45%, radius 72%, {mid} 0%, {mid} 55%, {edge} 100%)",
      sheen=f"linear-gradient(from 0% 0% to 100% 100%, rgba(255,255,255,{a(0.09)}) 0%, rgba(255,255,255,0.0) {int(38*t) if tall else 38}%)",
      top=f"linear-gradient(to bottom, rgba(255,255,255,{a(0.30)}), rgba(255,255,255,0.0) {max(2,int(8*t))}%)",
      bottom=f"linear-gradient(to top, rgba(150,190,255,{a(0.13)}), rgba(150,190,255,0.0) {max(3,int(12*t))}%)",
      glow=f"innershadow(gaussian, rgba(255,255,255,{a(0.10)}), 10, 0, 0, 0)",
    )
def fx(L):
    return ("-fx-background-color:\n        " + ",\n        ".join([L['rim'],L['lens'],L['sheen'],L['top'],L['bottom']]) + ";\n"
            "    -fx-background-insets: 0, 1, 1, 1, 1;")
import re
def web(L):
    def conv(g):
        g=g.replace('to bottom','to bottom').replace('from 0% 0% to 100% 100%','135deg')
        m=re.match(r'radial-gradient\(center (\S+) (\S+), radius (\S+), (.*)\)',g)
        if m: return f"radial-gradient({m.group(3)} {m.group(3)} at {m.group(1)} {m.group(2)}, {m.group(4)})"
        return g
    return ",".join(conv(L[k]) for k in ['top','bottom','sheen','lens'])+";", conv(L['rim'])

# --- Dispersion: haarfeine Spektralsäume an Ober- und Unterkante ----------
SPECTRUM = [(255,120,150),(255,170,110),(255,220,120),(120,230,200),(110,170,255),(180,130,255)]
def spectrum(alpha, reverse=False):
    cols = SPECTRUM[::-1] if reverse else SPECTRUM
    n=len(cols); stops=[f"rgba({cols[0][0]},{cols[0][1]},{cols[0][2]},0.0) 0%"]
    for i,c in enumerate(cols):
        pos=int(10+i*80/(n-1))
        stops.append(f"rgba({c[0]},{c[1]},{c[2]},{alpha}) {pos}%")
    stops.append(f"rgba({cols[-1][0]},{cols[-1][1]},{cols[-1][2]},0.0) 100%")
    return "linear-gradient(to right, "+", ".join(stops)+")"
def fringe(k=1.0):
    return dict(top=spectrum(round(0.22*k,3), reverse=True), bottom=spectrum(round(0.42*k,3)))
def border_fx(r, k=1.0):
    F=fringe(k)
    return (f"-fx-border-color: {F['top']} transparent {F['bottom']} transparent;\n"
            f"    -fx-border-width: 1 0 1 0;\n"
            f"    -fx-border-insets: 1 {max(3,r//2)} 1 {max(3,r//2)};\n"
            f"    -fx-border-radius: {r-1};")
