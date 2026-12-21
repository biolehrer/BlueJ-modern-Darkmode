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
