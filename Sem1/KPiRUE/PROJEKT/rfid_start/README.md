# Pierwszy model anteny RFID z ferrytem

Model startowy do projektu ElmerFEM: uproszczony płaski przekrój 2D
z powietrzem, ferrytem i dwoma obszarami uzwojenia. W obszarach cewki
prąd płynie prostopadle do przekroju, w przeciwnych kierunkach.
To przybliżenie cewki, a nie wierny model gotowego modułu Grove.
Wszystkie wymiary w pliku `.geo` są przykładowe i podane w metrach.

## Cel projektu

Porównanie rozkładu indukcji magnetycznej przy zadanym wzbudzeniu cewki:
z ferrytem oraz po zastąpieniu ferrytu powietrzem. Można zbadać wpływ
przenikalności i grubości ferrytu na pole przed anteną.
Taki wynik sam w sobie nie wyznacza zasięgu odczytu RFID.

## Utworzenie siatki

Uruchom w tym katalogu:

```bash
gmsh -2 cewka_ferryt.geo -format msh2 -o cewka_ferryt.msh
ElmerGrid 14 2 cewka_ferryt.msh -out mesh
```

W ElmerGUI otwórz siatkę z katalogu `mesh` (File → Load mesh).
Nazwy pozycji menu mogą zależeć od wersji programu.
Sprawdź identyfikatory obszarów przed przypisaniem materiałów:

| ID obszaru | Znaczenie |
| --- | --- |
| 1 | Powietrze |
| 2 | Ferryt |
| 3 | Pierwszy przekrój uzwojenia |
| 4 | Powrotny przekrój uzwojenia |

Zewnętrzny obwód ma identyfikator fizyczny 10 w Gmsh; po konwersji
sprawdź numer brzegu w ElmerGUI lub `mesh.names`.

## Następny etap fizyczny

Najpierw skonfiguruj magnetostatykę 2D z potencjałem magnetycznym Az:
powietrze i uzwojenia z względną przenikalnością 1, ferryt z wartością
dobraną do materiału, przeciwne gęstości prądu w obszarach 3 i 4,
Az = 0 na granicy zewnętrznej. Dla homogenizowanego uzwojenia
wartość gęstości prądu wynosi J = N*I/S, gdzie S jest polem jednego
obszaru uzwojenia. Porównuj oba warianty przy tym samym N*I.
Sprawdź niezależność wyniku od zagęszczenia siatki i rozmiaru powietrza.

Dopiero po uruchomieniu tego wariantu przejdź do modelu harmonicznego
z właściwą częstotliwością, stratami i parametrami ferrytu.
Ten katalog zawiera geometrię i siatkę, ale jeszcze nie konfigurację solvera.

## Co trzeba ustalić dla rzeczywistego Grove

- Dokładny model modułu: RFID 125 kHz czy inny, np. NFC.
- Kształt i wymiary anteny oraz położenie ferrytu.
- Liczbę zwojów, prąd wzbudzenia i parametry materiałowe ferrytu.

Dla Grove – 125KHz RFID Reader producent podaje częstotliwość 125 kHz
i odczyt kart EM4100. Nie należy przenosić tych parametrów na inne moduły.
Źródło: https://wiki.seeedstudio.com/Grove-125KHz_RFID_Reader/
