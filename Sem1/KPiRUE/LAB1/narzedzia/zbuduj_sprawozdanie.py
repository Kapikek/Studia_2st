"""Zbuduj edytowalne sprawozdanie ODT na bazie szablonu repozytorium."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from lxml import etree as E
from PIL import Image
import pandas as pd
import json
BASE=Path(__file__).resolve().parents[1]; ROOT=BASE.parents[2]; OUT=BASE/'wyniki'
TEMPLATE=ROOT/'Szablon_sprawozdania.ott'
NS={'o':'urn:oasis:names:tc:opendocument:xmlns:office:1.0','t':'urn:oasis:names:tc:opendocument:xmlns:text:1.0','s':'urn:oasis:names:tc:opendocument:xmlns:style:1.0','f':'urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0','tb':'urn:oasis:names:tc:opendocument:xmlns:table:1.0','d':'urn:oasis:names:tc:opendocument:xmlns:drawing:1.0','svg':'urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0','x':'http://www.w3.org/1999/xlink','m':'urn:oasis:names:tc:opendocument:xmlns:manifest:1.0','dc':'http://purl.org/dc/elements/1.1/'}
def q(p,s):return '{'+NS[p]+'}'+s
with ZipFile(TEMPLATE) as z:files={n:z.read(n) for n in z.namelist()}
r=E.fromstring(files['content.xml']);body=r.find('.//o:text',NS);auto=r.find('o:automatic-styles',NS)
for c in list(body)[18:]:body.remove(c)
replacements={'[NAZWA PRZEDMIOTU]':'Komputerowe projektowanie i realizacja układów elektrycznych','[NAZWA LABORATORIUM]':'Laboratorium komputerowej analizy obwodów','Ćwiczenie nr [NUMER]':'Ćwiczenie nr 1','[TEMAT ĆWICZENIA]':'Zaawansowane metody analizy obwodów prądu stałego i zmiennego','Semestr i grupa: [SEMESTR] / [GRUPA]':'Semestr: 1','Data wykonania ćwiczenia: [DD.MM.RRRR]':'Data opracowania: 21.11.2026','Szczecin, [ROK AKADEMICKI]':'Szczecin, rok akademicki 2026/2027'}
for c in list(body):
 text=''.join(c.itertext())
 if text in replacements and (text.startswith('Semestr i grupa:') or text.startswith('Data wykonania ćwiczenia:')):
  for child in list(c):c.remove(child)
  c.text=replacements[text]
  continue
 if text.startswith('Prowadzący:') or text.startswith('Data oddania sprawozdania:'):body.remove(c);continue
 for e in c.iter():
  if e.text in replacements:e.text=replacements[e.text]
def style(name,parent='Standard',size='11pt',bold=False,page=False,align='start',bottom='.10in',top='0in'):
 st=E.SubElement(auto,q('s','style'),{q('s','name'):name,q('s','family'):'paragraph',q('s','parent-style-name'):parent})
 pp=E.SubElement(st,q('s','paragraph-properties'),{q('f','margin-top'):top,q('f','margin-bottom'):bottom,q('f','text-align'):align,q('f','orphans'):'2',q('f','widows'):'2'})
 if page:pp.set(q('f','break-before'),'page')
 if bold:pp.set(q('f','keep-with-next'),'always')
 tp=E.SubElement(st,q('s','text-properties'),{q('f','font-size'):size,q('f','color'):'#000000'})
 if bold:tp.set(q('f','font-weight'),'bold')
 return st
style('LabBody');style('LabH1','Heading_20_1','14pt',True,True,bottom='.13in')
style('LabH2','Heading_20_2','11.5pt',True,bottom='.08in',top='.10in')
style('LabCaption','Caption','9pt',bottom='.12in')
style('LabCell',size='9pt',bottom='.02in')
style('LabHead',size='9pt',bold=True,bottom='.02in')
style('LabEq',size='10pt',bottom='.06in')
style('LabPic',align='center',bottom='.02in')
st=style('LabCode',size='8.5pt',bottom='0in');tp=st.find(q('s','text-properties'));tp.set(q('f','font-family'),'Liberation Mono');tp.set(q('s','font-name'),'Liberation Mono')
style('LabSmall',size='9.5pt',bottom='.08in')
for name,fam,attrs in [('LabTable','table',{q('s','width'):'15.8cm',q('tb','align'):'left'}),('LabTC','table-cell',{q('f','border'):'0.5pt solid #cccccc',q('f','padding'):'0.065cm',q('s','vertical-align'):'middle'}),('LabTH','table-cell',{q('f','border'):'0.5pt solid #cccccc',q('f','padding'):'0.065cm',q('f','background-color'):'#eeeeee',q('s','vertical-align'):'middle'})]:
 st=E.SubElement(auto,q('s','style'),{q('s','name'):name,q('s','family'):fam});E.SubElement(st,q('s',fam+'-properties'),attrs)
count=0;figure=0;tbl=0
manifest=E.fromstring(files['META-INF/manifest.xml'])
def p(text,style='LabBody'):
 e=E.SubElement(body,q('t','p'),{q('t','style-name'):style})
 # Preserve real line breaks, indentation is only significant in code.
 lines=str(text).split('\n')
 e.text=lines[0]
 for line in lines[1:]:br=E.SubElement(e,q('t','line-break'));br.tail=line
 return e
def h(s):
 e=E.SubElement(body,q('t','h'),{q('t','style-name'):'LabH1',q('t','outline-level'):'1'});e.text=s

def sub(s):
 e=E.SubElement(body,q('t','h'),{q('t','style-name'):'LabH2',q('t','outline-level'):'2'});e.text=s

def table(caption,headers,rows,widths=None):
 global count,tbl
 tbl+=1;p(f'Tabela {tbl}. {caption}','LabCaption');count+=1
 t=E.SubElement(body,q('tb','table'),{q('tb','name'):f'T{count}',q('tb','style-name'):'LabTable'})
 widths=widths or [15.8/len(headers)]*len(headers)
 for i,w in enumerate(widths):
  sn=f'Col{count}_{i}';st=E.SubElement(auto,q('s','style'),{q('s','name'):sn,q('s','family'):'table-column'});E.SubElement(st,q('s','table-column-properties'),{q('s','column-width'):f'{w}cm'})
  E.SubElement(t,q('tb','table-column'),{q('tb','style-name'):sn})
 header=E.SubElement(t,q('tb','table-header-rows'))
 for ri,values in enumerate([headers]+rows):
  row=E.SubElement(header if ri==0 else t,q('tb','table-row'))
  for v in values:
   c=E.SubElement(row,q('tb','table-cell'),{q('tb','style-name'):'LabTH' if ri==0 else 'LabTC',q('o','value-type'):'string'})
   cp=E.SubElement(c,q('t','p'),{q('t','style-name'):'LabHead' if ri==0 else 'LabCell'});cp.text=str(v)
 p('','LabSmall')

def img(name,caption,width=15.3,maxheight=11.8):
 global figure
 figure+=1;path=OUT/name;im=Image.open(path);w,ht=im.size;he=width*ht/w
 if he>maxheight:width*=maxheight/he;he=maxheight
 name_in='Pictures/lab_'+name;files[name_in]=path.read_bytes()
 E.SubElement(manifest,q('m','file-entry'),{q('m','full-path'):name_in,q('m','media-type'):'image/png'})
 para=p('','LabPic');frame=E.SubElement(para,q('d','frame'),{q('d','name'):f'Figure{figure}',q('t','anchor-type'):'as-char',q('svg','width'):f'{width:.3f}cm',q('svg','height'):f'{he:.3f}cm'})
 E.SubElement(frame,q('d','image'),{q('x','href'):name_in,q('x','type'):'simple',q('x','show'):'embed',q('x','actuate'):'onLoad'})
 p(f'Rys. {figure}. {caption}','LabCaption')
def num(x,n=6):return f'{float(x):.{n}f}'.replace('.',',')
def sci(x):return f'{float(x):.2e}'.replace('.',',')
summary=json.loads((OUT/'podsumowanie_porownania.json').read_text())
iterations=json.loads((OUT/'iteracje.json').read_text())
dc=pd.read_csv(OUT/'porownanie_4_1.csv');sweep=pd.read_csv(OUT/'porownanie_4_2.csv');mna=pd.read_csv(OUT/'porownanie_4_3.csv');ac=pd.read_csv(OUT/'porownanie_4_4_punkty.csv')
h('1 Cel i sposób wykonania ćwiczenia')
p('W ćwiczeniu porównano metody rozwiązywania równań obwodowych, wykonano analizy DC Sweep i AC Sweep oraz obliczono rozpływ prądów. Obliczenia w Pythonie sprawdzono niezależnie w ngspice. Dla wszystkich czterech zadań uzyskano zgodność na poziomie dokładności numerycznej.')
p('Wykorzystano numer albumu 53683, dlatego rezystancja zależna od numeru wynosi 5368,3 Ω. W zadaniach DC jest to R2, a w zadaniu AC R3. Modele elementów są idealne; wyniki są obliczeniami i symulacjami, a nie pomiarami fizycznego układu.')
sub('Środowisko i zakres analiz')
p('Część obliczeniową wykonano w notebooku Jupyter z bibliotekami NumPy, SciPy, pandas i Matplotlib. Skrypty MATLAB-a z instrukcji przeniesiono do Pythona, zachowując LU, jawne iteracje Jacobiego i Gaussa–Seidla oraz parametry analiz.')
p('Weryfikację wykonano wsadowo w ngspice 42, bez sesji graficznej Qucs-S. Schematy w sprawozdaniu odpowiadają wykonanym netlistom. W netlistach dodano idealne źródła 0 V jako sondy prądu; nie zmieniają one zależności elektrycznych obwodu. Zapisano pełne dane i logi. Nie wykonywano analiz w OrCAD/PSpice wskazanym w instrukcji.')
table('Zakres wykonanych analiz',['Zadanie','Wymuszenie lub zakres','Sposób obliczeń'],[['4.1','DC, Iźr = 1 mA','LU, Jacobi, Gauss–Seidel'],['4.2','0–20 mA, krok 0,5 mA','Jeden rozkład LU, 41 punktów'],['4.3','DC, źródła niezależne i sterowane','MNA 5 × 5, LU'],['4.4','10 Hz–10 kHz, 304 punkty','Zespolone MNA 7 × 7, LU']],[1.8,6.8,7.2])
sub('Najważniejsze zależności')
p('Dla obwodu rezystancyjnego zastosowano G V = I, gdzie gi = 1/Ri. MNA dodaje do potencjałów prądy idealnych źródeł napięcia oraz równania określające ich napięcia. W analizie AC wykorzystano YR = 1/R, YL = 1/(jωL), YC = jωC i ω = 2πf.')
p('LU z wyborem elementu głównego zapisano jako P A = L U. Najpierw rozwiązano L y = P b, potem U x = y. Uwzględniono różnicę konwencji SciPy, gdzie funkcja lu zwraca A = P L U.')
p('Różnice podano jako |x_ngspice − x_Python|. Dla AC porównano również moduły i fazy, sprowadzając różnicę faz do przedziału od −180° do 180°. Przed porównaniem uzgodniono zwroty prądów.')
h('2 Obwód rezystancyjny i potencjały węzłowe')
p('Parametry: R1 = 5 kΩ, R2 = 5368,3 Ω, R3 = 8 kΩ, R4 = 2 kΩ, Iźr = 1 mA. Źródło kieruje prąd z masy do węzła 1.')
img('schemat_dc.png','Obwód do analizy punktu pracy i DC Sweep.',maxheight=6)
sub('Równania i macierz przewodności')
p('(V1 − V2)/R1 = Iźr\n(V2 − V1)/R1 + V2/R2 + (V2 − V3)/R3 = 0\n(V3 − V2)/R3 + V3/R4 = 0','LabEq')
p('G = [[g1, −g1, 0], [−g1, g1+g2+g3, −g3], [0, −g3, g3+g4]]\nI = [0,001; 0; 0]ᵀ A','LabEq')
rows=[]
for row in dc.itertuples(index=False):rows.append([f'V{row.Wezel}',num(row.LU_V,8),num(row.Jacobi_V,8),num(row.Gauss_Seidel_V,8),num(row.ngspice_V,8)])
table('Potencjały węzłowe w punkcie pracy, wszystkie wartości w V',['Węzeł','LU','Jacobi','Gauss–Seidel','ngspice'],rows,[1.5,3.575,3.575,3.575,3.575])
p('W ngspice wykonano analizę op. Największa różnica względem LU wyniosła '+sci(summary['DC_op_max_V'])+' V. Dla podanej dokładności wydruku wyniki wszystkich metod są zgodne.')
p('Kontrola analityczna: Rz = R2 || (R3+R4) = 3493,0994319 Ω. Stąd V2 = Iźr Rz, V1 = V2 + Iźr R1 i V3 = V2 R4/(R3+R4). Wyniki odtwarzają rozwiązanie macierzowe.')
h('3 Zbieżność metod iteracyjnych')
p('Obie metody rozpoczęto od zerowego wektora potencjałów. Po każdej iteracji obliczano względne residuum w normie maksimum. Warunek zakończenia wynosił 10⁻⁹, a limit 1000 iteracji. Limit nie został osiągnięty.')
p('r = ||G V − I||∞ / ||I||∞ < 10⁻⁹','LabEq')
table('Liczba iteracji i końcowe względne residuum',['Metoda','Iteracje','Residuum'],[[name,str(v['iteracje']),sci(v['residuum'])] for name,v in iterations.items()],[5.8,3,7])
img('zbieznosc_zestawienie.png','Przebieg residuum i potencjału V1. Czarna linia na lewym wykresie oznacza tolerancję.',maxheight=7)
p('Gauss–Seidel uzyskał wymaganą dokładność po 26 iteracjach, a Jacobi po 52. W tej konkretnej macierzy wykorzystanie nowych wartości w bieżącej iteracji zmniejszyło liczbę iteracji o połowę. Nie jest to bezpośredni pomiar czasu wykonania.')
p('W Jacobim widoczne są naprzemienne etapy spadku residuum. Macierz iteracji ma promień spektralny około 0,66338. Dla Gaussa–Seidla wynosi on około 0,44007. Obie wartości są mniejsze od 1, co potwierdza zbieżność dla tego układu.')
p('Pierwszy wiersz G nie jest ściśle dominujący diagonalnie. Nie przeszkodziło to zbieżności: ścisła dominacja wszystkich wierszy jest warunkiem wystarczającym, ale nie koniecznym. Końcowe residuum opisuje spełnienie równań, a nie jest bezpośrednią miarą błędu każdego potencjału.')
h('4 Analiza DC Sweep')
p('Zmieniano wyłącznie Iźr od 0 do 20 mA co 0,5 mA. Macierz G pozostała stała, dlatego wykonano jeden rozkład LU i 41 par podstawień. W ngspice zastosowano polecenie dc Iin 0 0.02 0.0005.')
img('porownanie_dc.png','DC Sweep. Linie: Python, puste znaczniki: ngspice, pokazane co czwarty punkt.',maxheight=8)
rows=[]
for cur in [0,1,10,20]:
 row=sweep.loc[(sweep.Izr_mA-cur).abs().idxmin()]
 rows.append([num(cur,1)]+[num(row[f'V{i}_{engine}_V'],6) for i in [1,2,3] for engine in ['Python','ngspice']])
table('Wybrane punkty DC Sweep',['I [mA]','V1 Py [V]','V1 SP [V]','V2 Py [V]','V2 SP [V]','V3 Py [V]','V3 SP [V]'],rows,[1.4]+[2.4]*6)
p('Wyniki nakładają się w całym zakresie. Największa różnica napięcia spośród wszystkich 123 porównań wynosi '+sci(summary['DC_sweep_max_V'])+' V.')
p('Charakterystyki są prostymi przechodzącymi przez początek układu. Układ jest liniowy i nie zawiera innych wymuszeń, więc podwojenie prądu podwaja wszystkie potencjały. Przy 1 mA odtworzono punkt pracy z poprzedniego zadania, a przy 0 mA otrzymano zerowe potencjały.')
h('5 MNA ze źródłem sterowanym')
p('Do obwodu dodano Vźr = 5 V między węzłami 2 i 1 oraz źródło E = 0,5(V3−V2) między węzłem 3 i masą. Pozostałe parametry są takie jak w zadaniu 4.1.')
img('schemat_mna.png','Obwód MNA. Znaki źródeł określają równania napięciowe.',maxheight=6.4)
sub('Równania MNA')
p('x = [V1; V2; V3; IV; IE]ᵀ,    b = [Iźr; 0; 0; Vźr; 0]ᵀ','LabEq')
p('Wiersze macierzy A:\n[g1, −g1, 0, −1, 0]\n[−g1, g1+g2+g3, −g3, 1, 0]\n[0, −g3, g3+g4, 0, 1]\n[−1, 1, 0, 0, 0]\n[0, 0,5, 0,5, 0, 0]','LabEq')
p('Prąd IV przyjęto od 2 do 1, a IE od 3 do masy. Dwa ostatnie równania dają V2−V1 = 5 V i V3 = 0,5(V3−V2), czyli V3 = −V2. Macierz rozwiązano metodą LU.')
p('W ngspice użyto VIV 2 1 DC 5 oraz Edep 3 0 3 2 0.5. Są to idealne źródło niezależne i źródło napięciowe sterowane napięciem. Analizę wykonano poleceniem op.')
h('6 Wyniki MNA i rozpływ prądów')
rows=[]
for row in mna.itertuples(index=False):
 sc=1 if row.wielkosc.startswith('V') else 1000
 rows.append([row.wielkosc,'V' if sc==1 else 'mA',num(row.Python_SI*sc,8),num(row.ngspice_SI*sc,8),sci(row.roznica_SI*sc)])
table('Potencjały i prądy obwodu MNA',['Wielkość','Jedn.','Python','ngspice','Różnica'],rows,[2,1.4,4.2,4.2,4])
sub('Przyjęte kierunki prądów')
p('I1 = (V1−V2)/R1, kierunek 1→2; I2 = V2/R2, kierunek 2→0; I3 = (V2−V3)/R3, kierunek 2→3; I4 = V3/R4, kierunek 3→0. Prądy źródeł: IV od 2 do 1, IE od 3 do 0.')
p('Ujemne I1, I4 i IV oznaczają przepływ przeciwny do przyjętych zwrotów. Nie są błędem rozwiązania. Źródło Vźr utrzymuje V2 o 5 V wyżej niż V1, dlatego prąd R1 płynie od węzła 2 do 1.')
sub('Kontrola wyniku')
p('V2−V1 = 2,2921127633 − (−2,7078872367) = 5 V.\nV3 = −2,2921127633 V = −V2.\nWęzeł 1: I1−IV = −1−(−2) = 1 mA.\nWęzeł 2: −I1+I2+I3+IV = 1+0,4269718092+0,5730281908−2 ≈ 0 mA.\nWęzeł 3: −I3+I4+IE = −0,5730281908−1,1460563816+1,7190845724 ≈ 0 mA.','LabEq')
p('Zgodność z ngspice potwierdza zarówno potencjały, jak i prądy. Największe różnice wyniosły '+sci(summary['MNA_max_V'])+' V dla napięć i '+sci(summary['MNA_max_A'])+' A dla prądów. W każdym równaniu zachowany jest bilans.')
h('7 Obwód RLC i ustawienia AC Sweep')
p('Parametry: R1 = 470 Ω, R3 = 5368,3 Ω, R5 = 1 kΩ, L3 = 120 mH, L4 = 80 mH, C5 = 2,2 μF. Oba źródła mają fazę 0°.')
img('schemat_ac.png','Obwód do analizy AC. E1 = 5 V, E2 = 2 V; wartości oznaczają amplitudy zespolone.',maxheight=9.4)
p('Przyjęto E1 = 5 V i E2 = 2 V zgodnie ze skryptem MATLAB-a na s. 13 instrukcji. Pod schematem na s. 12 występują dwie rozbieżności: oba źródła podpisano jako E1, chociaż schemat rozróżnia E1 i E2, a dla pierwszego źródła podano 6 V zamiast 5 V użytych w skrypcie. W obliczeniach i weryfikacji ngspice zachowano wartości ze skryptu: E1 = 5 V, E2 = 2 V, obie fazy 0°.')
p('W ngspice ustawiono VE1 1 0 DC 0 AC 5 0, VE2 2 4 DC 0 AC 2 0 oraz ac dec 101 10 10000. Otrzymano 304 częstotliwości, zgodne z logspace w notebooku, w tym dokładnie 10, 100, 1000 i 10000 Hz. Jest to analiza częstotliwościowa stanu ustalonego, a nie analiza czasowa.')
h('8 Równania i charakterystyki napięć AC')
p('Dla każdej częstotliwości budowano zespoloną macierz MNA i wykonywano nowy rozkład LU. Kolejność niewiadomych: [V1, V2, V3, V4, V5, IE1, IE2]. Wektor wymuszeń: [0, 0, 0, 0, 0, E1, E2]ᵀ.')
p('(V1−V2)/R1 + IE1 = 0\n(V2−V1)/R1 + (V2−V3)/(jωL3) + IE2 = 0\n(V3−V2)/(jωL3) + (V3−V5)/R3 = 0\n(V4−V5)/(jωL4) + jωC5V4 − IE2 = 0\n(V5−V3)/R3 + (V5−V4)/(jωL4) + V5/R5 = 0\nV1 = E1;    V2−V4 = E2','LabEq')
img('porownanie_ac_napiecia.png','Moduły i fazy napięć. Linie: Python, znaczniki: ngspice co piętnasty punkt.',maxheight=10.2)
p('V1 pozostaje równe 5 V z fazą 0°. Napięcia V2 i V4 różnią się o stałą wartość zespoloną 2 V, co wynika z idealnego źródła E2. Pozostałe potencjały zależą od admitancji elementów RLC. Moduły pokazano w V, a nie w dB.')
h('9 Rozpływ prądów w analizie AC')
p('IR1 = (V1−V2)/R1, zwrot 1→2; IL3 = (V2−V3)/(jωL3), zwrot 2→3; IR3 = (V3−V5)/R3, zwrot 3→5; IL4 = (V4−V5)/(jωL4), zwrot 4→5; IC5 = jωC5V4, zwrot 4→0; IR5 = V5/R5, zwrot 5→0. Przyjęto IE1: 1→0 i IE2: 2→4.')
img('ac_prady_zestawienie.png','Prądy źródeł i elementów. Linie: Python, znaczniki: pomiary ngspice przez sondy 0 V.',maxheight=11)
p('IL3 i IR3 są jednakowe, ponieważ w węźle 3 nie ma dodatkowej gałęzi. Na wykresie ich linie nakładają się. IE1 i IR1 mają równe moduły i przeciwne zwroty, dlatego ich fazy różnią się o 180°.')
p('Wzrost częstotliwości nie powoduje jednakowej zmiany wszystkich prądów. IL4 maleje od około 1,667 mA do 0,03255 mA, natomiast moduł IC5 wzrasta od 0,28185 mA do około 6,24248 mA na końcu zakresu. Charakterystyka IC5 ma płaskie maksimum około 6,317 mA przy 1,12 kHz w użytej siatce.')
p('Prądy obliczono jako wielkości zespolone. W ngspice mierzono je niezależnie, zamiast wyznaczać ponownie wyłącznie z wyeksportowanych potencjałów. Największa różnica zespolonego prądu wyniosła '+sci(summary['AC_max_A'])+' A.')
for pagefreqs in [[10,100],[1000,10000]]:
 h('10 Porównanie AC' if pagefreqs[0]==10 else '10 Porównanie AC ciąg dalszy')
 p('W tabelach pokazano moduły i fazy z obu środowisk. Prądy przeliczono z A na mA. Dla czytelności wartości zaokrąglono; różnice obliczono przed zaokrągleniem.')
 for freq in pagefreqs:
  rows=[]
  for row in ac[ac.f_Hz==freq].itertuples(index=False):
   rows.append([row.wielkosc,row.jednostka,num(row.modul_Python,6),num(row.modul_ngspice,6),num(row.faza_Python_deg,3),num(row.faza_ngspice_deg,3)])
  table(f'Moduły i fazy dla f = {freq} Hz',['Wielkość','Jedn.','Moduł Py','Moduł SP','Faza Py [°]','Faza SP [°]'],rows,[1.8,1.2,3.2,3.2,3.2,3.2])
 p('Py oznacza Python, SP oznacza ngspice. W pełnej siatce największa różnica faz po uwzględnieniu okresowości wyniosła '+sci(summary['AC_max_phase_deg'])+'°. Tabele pełnej dokładności zapisano w plikach CSV.','LabSmall')
h('11 Omówienie wyników i wnioski')
sub('Wpływ częstotliwości')
p('Dla 10 Hz reaktancja L3 wynosi około 7,54 Ω, L4 około 5,03 Ω, a moduł impedancji C5 około 7,23 kΩ. Cewki mają wtedy małą impedancję w porównaniu z rezystorami. Dlatego V2 i V3 oraz V4 i V5 są do siebie zbliżone.')
p('Przy 10 kHz reaktancje cewek rosną do około 7,54 kΩ i 5,03 kΩ, a impedancja kondensatora maleje do około 7,23 Ω. Węzeł 4 zbliża się do potencjału masy: |V4| spada z 2,03898 V do 0,04516 V. Źródło E2 utrzymuje różnicę V2−V4 = 2 V, więc |V2| zbliża się do 2 V.')
p('V5 nie maleje monotonicznie. W użytej siatce osiąga minimum około 0,09669 V przy 1,614 kHz, a przy 10 kHz wynosi 0,19231 V. Jest to wynik współdziałania gałęzi indukcyjnych i pojemnościowej. Minimum dotyczy przebiegu V5 w tym obwodzie; nie należy wyznaczać jego częstotliwości wyłącznie ze wzoru dla pojedynczego obwodu LC.')
sub('Zgodność i ograniczenia')
table('Największe różnice w pełnych zbiorach wyników',['Porównanie','Największa różnica'],[['DC, punkt pracy',sci(summary['DC_op_max_V'])+' V'],['DC Sweep',sci(summary['DC_sweep_max_V'])+' V'],['MNA DC, prądy',sci(summary['MNA_max_A'])+' A'],['AC, potencjały zespolone',sci(summary['AC_max_V'])+' V'],['AC, prądy zespolone',sci(summary['AC_max_A'])+' A']],[8.8,7])
p('Tak małe różnice wynikają z arytmetyki zmiennoprzecinkowej i sposobu rozwiązania równań. Nie są oszacowaniem dokładności rzeczywistego obwodu. Nie uwzględniano tolerancji rezystorów, strat cewek ani parametrów pasożytniczych.')
p('LU, Jacobi i Gauss–Seidel dały zgodne potencjały. Gauss–Seidel potrzebował dwukrotnie mniej iteracji. W DC Sweep można ponownie użyć rozkładu LU, ale w AC macierz zależy od częstotliwości i wymaga ponownej faktoryzacji. MNA umożliwiła bezpośrednie uwzględnienie źródeł niezależnych i sterowanego. Zgodność bilansów Kirchhoffa oraz wyników ngspice potwierdza poprawność zbudowanych modeli.')
h('12 Kod i materiały do odtworzenia obliczeń')
p('Pełny kod znajduje się w KPiRUE_lab1.ipynb oraz w eksporcie KPiRUE_lab1.py. Poniżej zamieszczono fragmenty istotne dla realizacji poleceń: powtórne użycie LU, model źródła sterowanego i obliczenia prądów zespolonych. Jawne algorytmy iteracyjne są w funkcji iterative notebooka.')
code='''# DC Sweep: rozkład tylko raz
factor_dc = lu_factor(G)
for i, current in enumerate(I_sweep):
    rhs = b_dc.copy()
    rhs[0] = current
    V_sweep[:, i] = lu_solve(factor_dc, rhs)

# MNA DC: dodatkowe prądy źródeł napięciowych
A_mna = np.array([
    [g1, -g1, 0, -1, 0],
    [-g1, g1+g2+g3, -g3, 1, 0],
    [0, -g3, g3+g4, 0, 1],
    [-1, 1, 0, 0, 0],
    [0, gain, 1-gain, 0, 0]])
x_mna, _, _, _ = explicit_lu(A_mna, b_mna)
v1, v2, v3, iv, ie = x_mna
I_res = [(v1-v2)/R1, v2/R2, (v2-v3)/R3, v3/R4]

# AC: nowa macierz i rozkład dla każdej częstotliwości
for i, freq in enumerate(f):
    A_ac = ac_matrix(freq)
    X_ac[:, i] = lu_solve(lu_factor(A_ac), b_ac)

# AC: prądy gałęzi dla wektora omega = 2*pi*f
IR1 = (v1_ac-v2_ac)/R1_ac
IL3 = (v2_ac-v3_ac)/(1j*omega*L3)
IR3 = (v3_ac-v5_ac)/R3_ac
IL4 = (v4_ac-v5_ac)/(1j*omega*L4)
IC5 = 1j*omega*C5*v4_ac
IR5 = v5_ac/R5_ac'''
for line in code.splitlines():
 ep=p('','LabCode')
 # ODF collapses ordinary leading spaces; use text:s for indentation.
 n=len(line)-len(line.lstrip())
 if n:
  sp=E.SubElement(ep,q('t','s'),{q('t','c'):str(n)});sp.tail=line[n:]
 else:ep.text=line
p('','LabSmall')
p('Netlisty: symulacje/4_1_4_2_dc.cir, 4_3_mna.cir i 4_4_ac.cir. W tym samym katalogu zapisano logi oraz surowe wyniki. Skrypt narzedzia/uruchom_spice.py wykonuje analizy, a narzedzia/porownanie.py zestawia eksporty. Rysunki przedstawiają topologię tych netlist; nie są zrzutami interfejsu symulatora.','LabSmall')
sub('Materiały źródłowe')
p('[1] Katedra Elektrotechniki Teoretycznej i Informatyki Stosowanej, KPiRUE_zaj1_EL_N2.pdf, ćwiczenie 1, zadania 4.1–4.4 oraz wymagania sprawozdania na s. 16.\n[2] SciPy, dokumentacja scipy.linalg.lu oraz lu_factor i lu_solve, docs.scipy.org/doc/scipy/reference/linalg.html, dostęp 21.11.2026.\n[3] Ngspice, Control language tutorial, ngspice.sourceforge.io/ngspice-control-language-tutorial.html, dostęp 21.11.2026.\n[4] K. Wróbel, notebook i pliki obliczeniowe laboratorium 1 dla numeru albumu 53683, opracowanie z 21.11.2026.','LabSmall')
from naglowek_sprawozdania import wstaw_naglowek
wstaw_naglowek(files, r, BASE.parent / 'Szablon sprawozdania.docx')
files['content.xml']=E.tostring(r,xml_declaration=True,encoding='UTF-8')
files['mimetype']=b'application/vnd.oasis.opendocument.text'
for e in manifest:
 if e.get(q('m','full-path'))=='/':e.set(q('m','media-type'),'application/vnd.oasis.opendocument.text')
files['META-INF/manifest.xml']=E.tostring(manifest,xml_declaration=True,encoding='UTF-8')
meta=E.fromstring(files['meta.xml'])
for e in meta.xpath('//*[local-name()="template"]'):e.getparent().remove(e)
m=meta.find('o:meta',NS)
for tag,value in [('title','KPiRUE Laboratorium 1 Analiza obwodów DC i AC'),('description','Sprawozdanie z obliczeń w Pythonie i niezależnej weryfikacji ngspice 42')]:
 e=m.find('dc:'+tag,NS)
 if e is None:e=E.SubElement(m,q('dc',tag))
 e.text=value
files['meta.xml']=E.tostring(meta,xml_declaration=True,encoding='UTF-8')
path=BASE/'Sprawozdanie_KPiRUE_LAB1.odt'
with ZipFile(path,'w') as z:
 z.writestr('mimetype',files.pop('mimetype'),compress_type=ZIP_STORED)
 for n,data in files.items():z.writestr(n,data,compress_type=ZIP_DEFLATED)
print(path)
