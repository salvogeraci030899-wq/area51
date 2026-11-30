# Icona originale A51: alieno grigio che twerka in pista, con pantaloncini neon e glowstick
import subprocess
W=1024
OUT='#170b2b'      # contorno
SK='url(#skin)'
def limb(pts,w,col=SK,ol=OUT,ow=14):
    d='M'+' '.join(f'{x},{y}' for x,y in pts[:1])+''.join(f' Q{pts[i][0]},{pts[i][1]} {(pts[i][0]+pts[i+1][0])/2},{(pts[i][1]+pts[i+1][1])/2}' for i in range(1,len(pts)-1))+f' L{pts[-1][0]},{pts[-1][1]}'
    return (f'<path d="{d}" fill="none" stroke="{ol}" stroke-width="{w+ow}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 0 {W} {W}">
<defs>
 <radialGradient id="bg" cx="50%" cy="40%" r="75%"><stop offset="0" stop-color="#6a1fa8"/><stop offset=".55" stop-color="#2a0b4a"/><stop offset="1" stop-color="#0c0418"/></radialGradient>
 <linearGradient id="beamL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2ff3ff" stop-opacity=".55"/><stop offset="1" stop-color="#2ff3ff" stop-opacity="0"/></linearGradient>
 <linearGradient id="beamR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff3bd4" stop-opacity=".55"/><stop offset="1" stop-color="#ff3bd4" stop-opacity="0"/></linearGradient>
 <radialGradient id="floor" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ff4fd8" stop-opacity=".85"/><stop offset=".5" stop-color="#8a2be2" stop-opacity=".35"/><stop offset="1" stop-color="#8a2be2" stop-opacity="0"/></radialGradient>
 <linearGradient id="skin" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e3e8f2"/><stop offset=".55" stop-color="#aeb8cc"/><stop offset="1" stop-color="#7d88a3"/></linearGradient>
 <radialGradient id="head" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#f1f4fa"/><stop offset=".6" stop-color="#b9c2d6"/><stop offset="1" stop-color="#7f8aa6"/></radialGradient>
 <radialGradient id="eye" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#3a2a5a"/><stop offset=".5" stop-color="#0b0716"/><stop offset="1" stop-color="#000"/></radialGradient>
 <linearGradient id="shorts" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff6be6"/><stop offset="1" stop-color="#c2189e"/></linearGradient>
 <linearGradient id="stick" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eaffb0"/><stop offset=".5" stop-color="#7dff3a"/><stop offset="1" stop-color="#2ccf1a"/></linearGradient>
 <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
 <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>
</defs>
<rect width="{W}" height="{W}" fill="url(#bg)"/>
<!-- fasci di luce dal truss -->
<path d="M150,-20 L300,-20 L520,900 L80,900 Z" fill="url(#beamL)" opacity=".55"/>
<path d="M760,-20 L900,-20 L960,900 L520,900 Z" fill="url(#beamR)" opacity=".5"/>
<!-- pista -->
<ellipse cx="512" cy="900" rx="430" ry="95" fill="url(#floor)"/>
<g opacity=".5" stroke="#ff8af0" stroke-width="3" fill="none"><ellipse cx="512" cy="900" rx="300" ry="58"/><ellipse cx="512" cy="900" rx="390" ry="78" opacity=".6"/></g>
<!-- scintille -->
<g fill="#fff">{''.join(f'<circle cx="{x}" cy="{y}" r="{r}" opacity="{o}"/>' for x,y,r,o in [(120,180,5,.9),(210,90,3,.7),(880,150,4,.8),(940,330,3,.6),(90,420,3,.6),(830,90,2.5,.7),(300,240,2.5,.5),(960,560,3,.5),(70,640,2.5,.5)])}</g>
<g fill="#fff" opacity=".9"><path d="M880,250 l10,-28 l10,28 l28,10 l-28,10 l-10,28 l-10,-28 l-28,-10 Z" transform="translate(0,0) scale(1)"/><path d="M140,300 l7,-20 l7,20 l20,7 l-20,7 l-7,20 l-7,-20 l-20,-7 Z"/></g>
<!-- ombra -->
<ellipse cx="500" cy="868" rx="200" ry="26" fill="#000" opacity=".45" filter="url(#soft)"/>

<!-- braccio dietro alzato col glowstick -->
<g>
 <rect x="294" y="200" width="40" height="190" rx="20" fill="#9dff5a" opacity=".8" filter="url(#glow)" transform="rotate(-32 314 295)"/>
 {limb([(560,520),(470,430),(330,330)],40,'url(#skin)')}
 <rect x="294" y="200" width="40" height="190" rx="20" fill="url(#stick)" stroke="{OUT}" stroke-width="10" transform="rotate(-32 314 295)"/>
 <rect x="303" y="214" width="10" height="70" rx="5" fill="#fff" opacity=".75" transform="rotate(-32 314 295)"/>
 <circle cx="322" cy="322" r="34" fill="url(#skin)" stroke="{OUT}" stroke-width="12"/>
</g>
<!-- gamba dietro -->
{limb([(395,655),(505,720),(470,845)],46,'#8f9ab3')}
<ellipse cx="455" cy="852" rx="58" ry="24" fill="#8f9ab3" stroke="{OUT}" stroke-width="12"/>
<!-- busto piegato in avanti -->
<path d="M395,600 C390,540 470,470 560,470 C620,470 650,505 640,545 C625,600 540,640 470,660 C430,672 398,650 395,600 Z" fill="url(#skin)" stroke="{OUT}" stroke-width="14" stroke-linejoin="round"/>
<!-- sedere coi pantaloncini neon, spinto indietro -->
<g>
 <path d="M250,560 C240,470 330,440 395,470 C450,495 470,560 455,615 C440,675 380,700 320,690 C270,680 255,620 250,560 Z" fill="#ff4fd8" opacity=".55" filter="url(#glow)"/>
 <path d="M250,560 C240,470 330,440 395,470 C450,495 470,560 455,615 C440,675 380,700 320,690 C270,680 255,620 250,560 Z" fill="url(#shorts)" stroke="{OUT}" stroke-width="14" stroke-linejoin="round"/>
 <path d="M398,474 C446,500 468,560 452,618" fill="none" stroke="#9c0f80" stroke-width="22" stroke-linecap="round"/>
 <path d="M398,474 C446,500 468,560 452,618" fill="none" stroke="#ff9cf0" stroke-width="7" stroke-dasharray="2 16" stroke-linecap="round"/>
 <path d="M292,505 C322,482 362,484 384,500" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="12" stroke-linecap="round"/>
 <path d="M352,600 C368,640 352,672 330,686" fill="none" stroke="{OUT}" stroke-opacity=".45" stroke-width="7" stroke-linecap="round"/>
</g>
<!-- gamba davanti -->
{limb([(430,650),(580,720),(540,850)],50)}
<ellipse cx="560" cy="858" rx="64" ry="26" fill="url(#skin)" stroke="{OUT}" stroke-width="12"/>
<!-- braccio davanti, mano sul ginocchio -->
{limb([(585,505),(640,600),(585,700)],38)}
<circle cx="582" cy="706" r="30" fill="url(#skin)" stroke="{OUT}" stroke-width="12"/>
<!-- collo e testa che si gira verso di te -->
{limb([(600,480),(625,440)],34)}
<g transform="rotate(14 690 300)">
 <path d="M690,120 C820,120 880,215 870,310 C860,420 770,500 690,505 C610,500 520,420 510,310 C500,215 560,120 690,120 Z" fill="url(#head)" stroke="{OUT}" stroke-width="16"/>
 <!-- occhioni a mandorla -->
 <path d="M662,352 C652,300 606,262 540,258 C536,312 572,368 626,380 C650,385 664,372 662,352 Z" fill="url(#eye)" stroke="{OUT}" stroke-width="6"/>
 <path d="M718,352 C728,300 774,262 840,258 C844,312 808,368 754,380 C730,385 716,372 718,352 Z" fill="url(#eye)" stroke="{OUT}" stroke-width="6"/>
 <ellipse cx="584" cy="292" rx="22" ry="12" fill="#fff" opacity=".95" transform="rotate(32 584 292)"/><circle cx="636" cy="352" r="7" fill="#ff8af0" opacity=".9"/>
 <ellipse cx="772" cy="292" rx="22" ry="12" fill="#fff" opacity=".95" transform="rotate(-32 772 292)"/><circle cx="742" cy="352" r="7" fill="#7ff3ff" opacity=".9"/>
 <!-- sorrisetto -->
 <path d="M664,436 C682,452 706,452 722,432" fill="none" stroke="{OUT}" stroke-width="9" stroke-linecap="round"/>
 <path d="M600,160 C640,140 690,138 720,148" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="12" stroke-linecap="round"/>
</g>
<!-- linee del movimento -->
<g fill="none" stroke-linecap="round">
 <path d="M200,500 C170,560 172,620 205,675" stroke="#7ff3ff" stroke-width="12" opacity=".9"/>
 <path d="M150,470 C108,550 112,640 160,712" stroke="#7ff3ff" stroke-width="9" opacity=".55"/>
 <path d="M240,720 C270,750 310,762 350,760" stroke="#ff8af0" stroke-width="9" opacity=".7"/>
</g>
</svg>'''
open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','assets','icon.svg'),'w').write(svg)

P=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..');subprocess.run(['rsvg-convert','-w','512','-h','512',P+'/assets/icon.svg','-o',P+'/icon.png'],check=True)
print('ok')
