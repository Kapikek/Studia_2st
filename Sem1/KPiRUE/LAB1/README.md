# KPiRUE — LAB1 w Pythonie

Otwórz `KPiRUE_lab1.ipynb` w VSCodium, wybierz kernel swojego środowiska Python i uruchamiaj komórki od góry. Do obsługi notebooków potrzebne jest rozszerzenie Jupyter dostępne dla Twojej instalacji VSCodium.

Przykładowe przygotowanie środowiska z katalogu LAB1 (Linux):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Alternatywnie uruchom `python -m jupyterlab` z tego katalogu. Notebook wypisuje ścieżkę interpretera, co pozwala sprawdzić wybrane środowisko.

## Przed obliczeniami

- Wpisano `NR_ALBUMU = 53683`: rezystancja zależna od albumu wynosi 5368,3 Ω. Parametr można zmienić w komórce konfiguracji.
- W analizie AC przyjęto `E1_AC = 5 V`, zgodnie ze skryptem instrukcji (opis podaje 6 V). Obie analizy używają 5 V; decyzję opisano w sprawozdaniu.
- Wszystkie cztery zadania wykonano. Notebook zawiera wyniki, wykresy, kontrole i niezależne porównania z ngspice 42. Nie wykonywano analiz w GUI Qucs-S ani w PSpice.
- Wyniki są zapisywane w `wyniki/` względem katalogu roboczego kernela; uruchamiaj z LAB1. Ponowne wykonanie nadpisuje wcześniejsze eksporty.
- Zachowano LU, jawne iteracje Jacobiego/Gaussa–Seidla oraz siatki analiz ze skryptów instrukcji. W AC otrzymujemy 304 częstotliwości.

Instrukcja źródłowa: `KPiRUE_zaj1_EL_N2.pdf`. Zgoda prowadzącego obejmuje zamianę MATLAB-a na Python; porównania w OrCAD/PSpice pozostają częścią ćwiczenia.

## Gotowe materiały z 21 listopada 2026

- `Sprawozdanie_KPiRUE_LAB1.odt` — edytowalne sprawozdanie z tabelką nagłówkową z `../Szablon sprawozdania.docx`.
- `Sprawozdanie_KPiRUE_LAB1.pdf` — wersja do czytania i wydruku.
- `KPiRUE_lab1.ipynb` — wykonany notebook z rzeczywistymi wydrukami i wykresami.
- `KPiRUE_lab1.py` — pełny eksport kodu obliczeniowego.
- `symulacje/` — wykonane netlisty, logi, pliki tekstowe i surowe dane ngspice.
- `wyniki/porownanie_*.csv` — porównania obu metod obliczeń.
- `wyniki/podsumowanie_porownania.json` — największe różnice w pełnych zbiorach.
- `wyniki/wersje_srodowiska.json` — wersje użyte do wykonania analiz.

Weryfikację wykonano **bezpośrednio w ngspice**, silniku obsługiwanym przez Qucs-S. Nie opisano jej jako symulacji PSpice. Zgoda na Python została przekazana w rozmowie; osobnej zgody na zmianę wymaganego symulatora nie odnotowano.

## Odtworzenie wyników

Uruchamiaj z katalogu LAB1, we własnym środowisku z bibliotekami z `requirements.txt`:

```bash
# Wymaga dostępnego ngspice; można podać pełną ścieżkę jako argument.
python narzedzia/uruchom_spice.py
# Obliczenia, wykresy i porównania, z zapisaniem wyników w notebooku.
python narzedzia/wykonaj_notebook.py
```

Można też uruchomić wszystkie komórki notebooka w Jupyter. Netlisty i parametry notebooka muszą być zgodne; porównania przerwą się, jeśli wyniki różnią się istotnie.

Do ponownego złożenia sprawozdania potrzebne są dodatkowo `lxml`, `Pillow`, oryginalny szablon w katalogu głównym, tabelka z `../Szablon sprawozdania.docx` oraz LibreOffice do eksportu PDF:

```bash
python narzedzia/schematy.py
python narzedzia/wykresy_sprawozdania.py
python narzedzia/zbuduj_sprawozdanie.py
libreoffice --headless --convert-to pdf --outdir . Sprawozdanie_KPiRUE_LAB1.odt
```

Skrypt składający sprawozdanie dotyczy tego konkretnego ćwiczenia i numeru albumu. Po zmianie parametrów trzeba zaktualizować także opisy i interpretację wyników, nie tylko przeliczyć notebook.
