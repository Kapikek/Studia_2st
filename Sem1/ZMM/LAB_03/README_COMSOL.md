# ZMM LAB3 na komputerze laboratoryjnym

Archiwum zawiera podgląd `Wyniki_ZMM_LAB3.html` i 11 geometrii w katalogu `wyniki`. Podgląd otwiera się w przeglądarce i zawiera wykresy oraz tabele z notebooka. Do zapisania modeli `.mph` służy `ExportLab3.java`. Potrzebny jest COMSOL Multiphysics z modułem AC/DC i dostępem do uruchamiania z wiersza poleceń. MATLAB i Python nie są wymagane na stanowisku.

## Generowanie plików MPH

1. Rozpakuj archiwum do folderu, w którym możesz zapisywać pliki, i otwórz terminal w tym folderze.
2. Uruchom polecenia odpowiednie dla systemu.
3. Otwórz pliki `wyniki/model_*.mph` w COMSOL Desktop. W sekcji **Results → Magnetic flux density** znajdziesz rozkład modułu indukcji. Częstotliwość, limit generacji, rozmiar populacji i ziarno są w nazwie modelu.

**Windows, PowerShell**. Zmień `COMSOL63` w ścieżce na wersję zainstalowaną w pracowni.

```powershell
$labComsolBin = 'C:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64'
& "$labComsolBin\comsolcompile.exe" ExportLab3.java
& "$labComsolBin\comsolbatch.exe" -inputfile ExportLab3.class -batchlog eksport_mph.log
```

**Linux**. Jeśli `comsol` nie jest w `PATH`, użyj pełnej ścieżki do polecenia z instalacji.

```sh
comsol compile ExportLab3.java
comsol batch -inputfile ExportLab3.class -batchlog eksport_mph.log
```

Eksporter odtwarza geometrię z CSV i oblicza pole w modelu osiowosymetrycznym COMSOL z powietrzem, miedzią i wzbudzeniem prądem powierzchniowym, zgodnie z układem domen skryptów ćwiczenia. Wyniki w HTML pochodzą z modelu całkowego w Pythonie, który przyjmuje jednorodne wzbudzenie w nieograniczonym otoczeniu. Z tego powodu wyniki obu solverów mogą się różnić. Eksporter przygotowano na podstawie API COMSOL. Uruchomienie i zapis MPH wymagają sprawdzenia na stanowisku z COMSOL.

[Dokumentacja kompilacji i uruchamiania plików Java w COMSOL](https://www.comsol.com/support/learning-center/article/overview-of-the-comsol-api-107912)
