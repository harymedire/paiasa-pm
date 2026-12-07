import markdown, base64, os, datetime
R='/home/user/paiasa-pm/steval-vl53l9-pcb'; S='/tmp/claude-0/s/239755345872/scratchpad'
def img(p,w=48): return '<img style="width:%d%%" src="data:image/png;base64,%s">'%(w,base64.b64encode(open(p,'rb').read()).decode())
md=lambda t: markdown.markdown(t, extensions=['tables','fenced_code'])
summary = """
# STEVAL-VL53L9 — rekonstrukcija PCB-a (PCB4600A-EQ R1)

**Zbirni inženjerski izvještaj** · 2026-12-07 · grana `claude/eloquent-gauss-03f7lf`

## Status projekta: ENGINEERING REVIEW

Svi traženi projektni i proizvodni fajlovi su generisani i prolaze automatske provjere, ali nezavisni audit
blokira status „READY FOR PROTOTYPE". **Nijedna ploča nije napravljena ni testirana.** Rekonstrukcija **nije
identična originalu**: shema i BOM su dokazano ekvivalentni, mehanika je procijenjena sa fotografija, a stackup
i bakar su novi.

| Provjera | Rezultat |
|---|---|
| ERC (KiCad 9.0.9) | 0 grešaka, 0 upozorenja (tri klase pravila isključene — navedeno u audit izvještaju) |
| DRC sa schematic parity | 0 grešaka, 0 nespojenih, 10 kozmetičkih upozorenja (silkscreen) |
| Netlista prema nezavisnoj transkripciji ST sheme | 34/34 mreže identične |
| Netlista prema PCB-u | 34/34 identične |
| BOM prema ST BOM-u | 21/21 linija |
| Gerber i drill | učitani u gerbv, slojevi se poklapaju |
| SI/PI/termalne/optičke simulacije | nisu rađene — samo ručni proračuni |
| Test na hardveru | nije rađen |

## Blokirajuće stavke (Agent 10)

- **A-01** — BOM navodi konektor FH12**A**-22S-0.5SH, a footprint je KiCad-ov za FH12 (bez „A"). Hirose crtež nije bio dostupan; land pattern i pin 1 nisu potvrđeni.
- **A-02** — Orijentacija J1 (strana kontakata, kraj pina 1) ne može se utvrditi sa fotografija.
- **A-03** — Layout je napravio namjenski napisan autorouter, bez ljudskog pregleda; odluka o laserskoj sigurnosti (R-01) je otvorena i traži ljudsku odluku.

## Ključni rizici i ograničenja

- Dimenzije ploče (30 × 30 mm) i rupe procijenjene sa fotografija, ±0,5 mm; stackup (4 sloja, 1,6 mm) je pretpostavka.
- MIPI parovi: samo 41 % (D0) i 29 % (CLK) dužine od oko 10 mm ide na nominalnom razmaku; impedansa ≈ 103 Ω je procjena iz formule.
- 12 vija u termalnim padovima senzora mora biti punjeno i zatvoreno (IPC-4761 Type VII).
- Zbir maksimalnih struja ≈ 670 mA prelazi 0,5 A po kontaktu J1 (važi i za original).
- VL53L9CX sadrži laser 940 nm; rekonstruisana ploča nema vlastitu klasifikaciju laserske sigurnosti. Ne povećavati snagu lasera, ne dodavati optiku.
- ST web stranica (tab „CAD resources") nije se mogla pregledati; Freerouting nije korišten (pokretanje je odbijeno), pa je router pisan namjenski.
- `tools/build.sh` nije pokrenut odjednom od početka do kraja; ploča je nastala istim koracima pokretanim pojedinačno.

## Šta je potrebno za READY FOR PROTOTYPE

Hirose crtež za FH12A, mjere ili fotografije fizičke ploče, ljudski pregled layouta i odluka o laserskoj sigurnosti.

## Prikaz ploče (rekonstrukcija)
"""
parts=[md(summary)]
parts.append('<p>'+img(S+'/r_top.png')+' '+img(S+'/r_bot.png')+'</p><p class="cap">3D prikaz: gornja strana (senzor, konektori J2/J3) i donja strana.</p>')
parts.append('<p>'+img(S+'/top.png')+' '+img(S+'/bot.png')+'</p><p class="cap">Bakar F.Cu (lijevo) i B.Cu (desno, pogled odozgo kroz ploču).</p>')
parts.append(md("\n*Detaljni izvještaji u nastavku su na engleskom jeziku, onako kako su u repozitoriju.*\n"))
docs=[('README.md','Pregled projekta'),('01_sources/SOURCES.md','Faza 01'),('02_reverse_engineering/RE_report.md','Faza 02'),
 ('05_pcb_layout/PCB_Stackup_Specification.md','Stackup'),('06_simulations/Analysis_Report.md','Analize'),
 ('09_verification/Independent_Engineering_Audit_Report.md','Audit'),('08_manufacturing/DFM_report.md','DFM'),
 ('11_final_release/Firmware_Compatibility_Report.md','Firmware'),('10_prototype_testing/Prototype_Test_Plan.md','Test plan'),
 ('11_final_release/Risk_and_Assumption_Register.md','Rizici'),('11_final_release/Original_vs_Reconstructed.md','Poređenje'),
 ('11_final_release/RELEASE.md','Indeks')]
for p,_ in docs:
    parts.append('<div class="doc"><div class="path">%s</div>%s</div>'%(p,md(open(os.path.join(R,p)).read())))
def pre(title,p):
    t=open(os.path.join(R,p)).read().replace('&','&amp;').replace('<','&lt;')
    return '<div class="doc"><div class="path">%s</div><h1>%s</h1><pre>%s</pre></div>'%(p,title,t)
parts.append(pre('DRC summary','05_pcb_layout/DRC_summary.txt'))
parts.append(pre('Netlist verification','09_verification/netlist_verification.txt'))
parts.append(pre('Computed numbers','06_simulations/computed_numbers.txt'))
import csv
rows=list(csv.reader(open(R+'/04_components_bom/BOM.csv')))
parts.append('<div class="doc"><div class="path">04_components_bom/BOM.csv</div><h1>Bill of materials</h1><table class="bom">'+''.join('<tr>'+''.join(('<th>%s</th>' if i==0 else '<td>%s</td>')%c for c in r[:9])+'</tr>' for i,r in enumerate(rows))+'</table></div>')
css="""@page{size:A4;margin:16mm 14mm}body{font:10pt/1.45 'DejaVu Sans',Arial,sans-serif;color:#1a1a1a}
h1{font-size:17pt;border-bottom:2px solid #234;padding-bottom:3px;margin-top:0}h2{font-size:12.5pt;color:#234;margin-top:14pt}
table{border-collapse:collapse;width:100%;margin:6pt 0;font-size:8.3pt}th,td{border:1px solid #bbb;padding:3px 5px;vertical-align:top;text-align:left;overflow-wrap:anywhere}
th{background:#e9eef3}tr{break-inside:avoid}code{font-size:8.5pt;background:#f2f2f2;padding:0 2px;overflow-wrap:anywhere}
pre{font-size:6.6pt;white-space:pre-wrap;overflow-wrap:anywhere;background:#f6f6f6;padding:6px;border:1px solid #ddd}
.doc{break-before:page}.path{font-size:7.5pt;color:#777;text-align:right}.cap{font-size:8pt;color:#555;text-align:center}
img{border:1px solid #ccc}.bom{font-size:6.8pt}"""
open(S+'/report.html','w').write('<!doctype html><html lang="bs"><meta charset="utf-8"><title>STEVAL-VL53L9 rekonstrukcija</title><style>'+css+'</style><body>'+''.join(parts)+'</body></html>')
