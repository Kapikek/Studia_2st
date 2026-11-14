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
- Potwierdź `E1_AC`: skrypt instrukcji używa 5 V, opis 6 V. Roboczo przyjęto 5 V.
- Wszystkie cztery zadania mają przygotowany kod, równania, kierunki prądów, wykresy i eksport tabel. Weryfikacja PSpice oraz interpretacja wyników pozostają do wykonania.
- Wyniki są zapisywane w `wyniki/` względem katalogu roboczego kernela; uruchamiaj z LAB1. Ponowne wykonanie nadpisuje wcześniejsze eksporty.
- Zachowano LU, jawne iteracje Jacobiego/Gaussa–Seidla oraz siatki analiz ze skryptów instrukcji. W AC otrzymujemy 304 częstotliwości.

Instrukcja źródłowa: `KPiRUE_zaj1_EL_N2.pdf`. Zgoda prowadzącego obejmuje zamianę MATLAB-a na Python; porównania w OrCAD/PSpice pozostają częścią ćwiczenia.
