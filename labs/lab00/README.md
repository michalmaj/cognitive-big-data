# Lab00 — Przygotowanie komputera i pierwsze uruchomienie

Ta instrukcja prowadzi od pobrania materiałów do otwarcia pierwszego notebooka w JupyterLab. Nie wymaga wcześniejszego doświadczenia z terminalem ani z programowaniem.

- **Czas:** ok. 25 minut przygotowania komputera, potem ok. 15 minut ćwiczeń w notebooku [`lab00.ipynb`](lab00.ipynb).
- **Potrzebne:** komputer z Windows albo Linuksem (procesor x86-64), połączenie z internetem (tylko przy pierwszym przygotowaniu), ok. 1 GB wolnego miejsca na dysku.
- **Kiedy wracać do tej instrukcji:** przy pracy na nowym komputerze, po nieobecności na pierwszych zajęciach albo gdy coś przestało działać (sekcja [Typowe problemy](#typowe-problemy)).

Instrukcję czyta się po kolei. Fragmenty różne dla systemów są oznaczone **Windows** i **Linux**: wykonaj tylko te dla swojego systemu.

## Spis treści

1. [Pobranie materiałów](#1-pobranie-materiałów)
2. [Rozpakowanie archiwum](#2-rozpakowanie-archiwum)
3. [Terminal](#3-terminal)
4. [Sprawdzenie, w którym katalogu jesteśmy](#4-sprawdzenie-w-którym-katalogu-jesteśmy)
5. [Narzędzie uv](#5-narzędzie-uv)
6. [Przygotowanie środowiska](#6-przygotowanie-środowiska)
7. [Uruchomienie JupyterLab](#7-uruchomienie-jupyterlab)
8. [Zakończenie pracy](#8-zakończenie-pracy)
9. [Ponowne uruchomienie na kolejnych zajęciach](#9-ponowne-uruchomienie-na-kolejnych-zajęciach)
10. [Gdzie jest Twoja praca](#10-gdzie-jest-twoja-praca)
11. [Typowe problemy](#typowe-problemy)
12. [Założenia, których jeszcze nie sprawdzono na komputerach pracowni](#założenia-których-jeszcze-nie-sprawdzono-na-komputerach-pracowni)

## 1. Pobranie materiałów

Materiały są w jednym archiwum ZIP, czyli pliku, który zawiera wiele spakowanych plików i katalogów.

1. Otwórz w przeglądarce stronę <https://github.com/michalmaj/cognitive-big-data>.
2. Kliknij zielony przycisk **Code**, a potem **Download ZIP**.
3. Przeglądarka zapisze plik `cognitive-big-data-main.zip`, zwykle w katalogu **Pobrane** (ang. *Downloads*).

> Na pierwszych zajęciach pobieramy archiwum w ten sposób. W trakcie semestru materiały będą dostępne także jako archiwum konkretnej wersji kursu. Prowadzący poda, skąd je pobrać.

## 2. Rozpakowanie archiwum

System pozwala otworzyć archiwum ZIP jak zwykły katalog, ale **nie wolno w nim pracować**: zmiany zapisane wewnątrz archiwum mogą zniknąć, a niektóre programy w ogóle nie zadziałają. Najpierw archiwum trzeba rozpakować, czyli wyodrębnić z niego pliki do zwykłego katalogu.

**Windows**

1. Otwórz katalog **Pobrane** w Eksploratorze plików.
2. Kliknij prawym przyciskiem myszy plik `cognitive-big-data-main.zip` i wybierz **Wyodrębnij wszystkie…** (ang. *Extract All…*).
3. Windows proponuje ścieżkę docelową podobną do `C:\Users\s123456\Downloads\cognitive-big-data-main` (`s123456` to tu przykładowa nazwa konta). Skróć ją do swojego katalogu domowego, np. `C:\Users\s123456`. Końcówka `\cognitive-big-data-main` jest zbędna, bo archiwum zawiera już katalog o tej nazwie. Powstanie katalog `C:\Users\s123456\cognitive-big-data-main`.
   Unikaj katalogów synchronizowanych z OneDrive (często są to **Dokumenty** i **Pulpit**). Synchronizacja może blokować lub przenosić pliki w trakcie pracy.
4. Kliknij **Wyodrębnij**.

**Linux**

1. Otwórz katalog z pobranym plikiem w menedżerze plików.
2. Kliknij prawym przyciskiem myszy plik `cognitive-big-data-main.zip` i wybierz **Rozpakuj tutaj** (ang. *Extract Here*). Nazwa polecenia zależy od menedżera plików.
3. Przenieś rozpakowany katalog w wybrane miejsce, np. do katalogu domowego.

**Pułapka: katalog w katalogu.** Po rozpakowaniu może powstać katalog `cognitive-big-data-main`, a w nim drugi katalog o tej samej nazwie. Właściwy jest ten, w którym bezpośrednio leżą pliki `pyproject.toml`, `uv.lock` i katalog `labs`. W dalszej części ten katalog nazywamy **katalogiem kursu**.

## 3. Terminal

**Terminal** to okno, w którym wydaje się komputerowi polecenia, wpisując je z klawiatury. Polecenie wpisuje się w ostatnim wierszu i zatwierdza klawiszem **Enter**. Komputer wypisuje wynik pod spodem, a potem pokazuje **znak zachęty** (ang. *prompt*). To początek wiersza, który pokazuje bieżący katalog i informuje, że można wpisać kolejne polecenie.

Polecenia z tej instrukcji są w szarych ramkach. Najbezpieczniej je kopiować: zaznacz tekst w ramce i skopiuj go (na stronie GitHub ramka ma w prawym górnym rogu przycisk kopiowania), a potem wklej w terminalu i naciśnij Enter. Wklejanie w terminalu: **Windows** — prawy przycisk myszy albo Ctrl+V; **Linux** — Ctrl+Shift+V.

Kopiowanie z terminala: zaznacz tekst myszą, a potem **Windows** — kliknij zaznaczenie prawym przyciskiem myszy; **Linux** — naciśnij Ctrl+Shift+C. Nie kopiuj skrótem Ctrl+C: w terminalu ten skrót przerywa działający program.

Najwygodniej otworzyć terminal od razu w katalogu kursu.

**Windows** (program **PowerShell**)

1. Otwórz katalog kursu w Eksploratorze plików.
2. Kliknij prawym przyciskiem myszy wolne miejsce w oknie katalogu i wybierz **Otwórz w terminalu** (ang. *Open in Terminal*).
3. Jeśli takiego polecenia nie ma: otwórz menu Start, wpisz `PowerShell`, uruchom program **Windows PowerShell** i przejdź do katalogu kursu poleceniem `cd` (punkt 4).

Znak zachęty w PowerShell wygląda podobnie do `PS C:\Users\s123456\cognitive-big-data-main>`.

**Linux**

1. Otwórz katalog kursu w menedżerze plików.
2. Kliknij prawym przyciskiem myszy wolne miejsce w oknie katalogu i wybierz **Otwórz w terminalu** (ang. *Open in Terminal*).
3. Jeśli takiego polecenia nie ma: uruchom program **Terminal** z menu systemu i przejdź do katalogu kursu poleceniem `cd` (punkt 4).

Znak zachęty w Linuksie wygląda podobnie do `s123456@komputer:~/cognitive-big-data-main$`.

## 4. Sprawdzenie, w którym katalogu jesteśmy

Terminal zawsze „jest” w jakimś katalogu, czyli w **bieżącym katalogu**. Polecenia kursu działają tylko w katalogu kursu, więc najpierw trzeba to sprawdzić. Trzy poniższe polecenia działają tak samo w PowerShell i w Linuksie. W PowerShell są to krótsze nazwy poleceń `Get-Location`, `Get-ChildItem` i `Set-Location`.

**Jaki jest bieżący katalog?** Polecenie `pwd` (ang. *print working directory*) wypisuje jego pełną ścieżkę:

```text
pwd
```

**Co jest w bieżącym katalogu?** Polecenie `ls` (ang. *list*) wypisuje jego zawartość:

```text
ls
```

W katalogu kursu na liście są m.in. `labs`, `pyproject.toml`, `README.md` i `uv.lock`. W PowerShell lista ma postać tabeli, a nazwy są w ostatniej kolumnie (`Name`). Jeśli tych nazw nie ma, terminal jest w innym katalogu.

**Jak przejść do innego katalogu?** Polecenie `cd` (ang. *change directory*), a po nim spacja i ścieżka do katalogu. Ścieżkę zawierającą spacje trzeba ująć w cudzysłowy. Przykłady (zamiast `s123456` wpisz nazwę swojego konta, a ścieżkę dopasuj do miejsca, w którym rozpakowano archiwum):

**Windows**

```powershell
cd "C:\Users\s123456\cognitive-big-data-main"
```

**Linux**

```bash
cd "/home/s123456/cognitive-big-data-main"
```

Pełnej ścieżki nie trzeba przepisywać. Wpisz `cd` i spację, a potem przeciągnij myszą katalog z okna menedżera plików do okna terminala: ścieżka zwykle wpisze się sama, a jeśli zawiera spacje, terminal sam doda cudzysłowy. Naciśnij Enter i sprawdź wynik poleceniem `ls`.

## 5. Narzędzie uv

**uv** to program, który przygotowuje i uruchamia środowisko kursu:
- pobiera właściwą wersję Pythona;
- pobiera dokładnie te wersje pakietów, których używają materiały;
- uruchamia programy, np. JupyterLab, w tym środowisku.

Dzięki temu wszyscy uczestnicy kursu pracują na identycznym zestawie narzędzi, a Pythona nie trzeba instalować osobno.

**Sprawdź, czy uv jest zainstalowany:**

```text
uv --version
```

- Jeśli pojawi się wiersz zaczynający się od `uv` i numeru wersji (np. `uv 0.11.21`), uv jest zainstalowany. Przejdź do punktu 6.
- Jeśli pojawi się błąd, że polecenie `uv` nie zostało rozpoznane lub nie zostało znalezione (np. `uv: command not found`; komunikat może być po polsku), zainstaluj uv.

**Instalacja uv.** Poniższe polecenia pochodzą z oficjalnej dokumentacji uv (<https://docs.astral.sh/uv/getting-started/installation/>). Instalator umieszcza uv w katalogu Twojego konta, więc nie potrzebuje uprawnień administratora.

**Windows** (w PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Fragment `-ExecutionPolicy ByPass` zmienia zasady uruchamiania skryptów tylko dla tego jednego polecenia, tak aby można było uruchomić skrypt instalacyjny pobrany z internetu.

**Linux** (w terminalu):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Jeśli pojawi się błąd, że polecenie `curl` nie zostało znalezione, użyj wariantu z programem `wget`:

```bash
wget -qO- https://astral.sh/uv/install.sh | sh
```

**Po instalacji zamknij terminal i otwórz go ponownie w katalogu kursu** (punkt 3). Instalator dopisuje uv do listy miejsc, w których system szuka programów, ale terminal otwarty wcześniej o tym nie wie. Potem ponownie sprawdź `uv --version`.

## 6. Przygotowanie środowiska

W katalogu kursu (sprawdź poleceniem `ls`) wpisz:

```text
uv sync --locked
```

Co robi to polecenie:
- `uv sync` czyta pliki `pyproject.toml` i `uv.lock` i przygotowuje środowisko: pobiera pakiety (i w razie potrzeby Pythona), a potem instaluje je w nowym katalogu `.venv` wewnątrz katalogu kursu;
- `--locked` oznacza, że uv używa dokładnie wersji zapisanych w `uv.lock`. Jeśli coś się nie zgadza, uv zgłosi błąd zamiast cokolwiek zmieniać.

Za pierwszym razem pobieranych jest ok. 170 MB (Windows) lub 230 MB (Linux), razem z Pythonem. Trwa to od kilkudziesięciu sekund do kilku minut, zależnie od łącza. Terminal wypisuje w tym czasie kolejne komunikaty, np. listę instalowanych pakietów zaczynających się od `+`. Na końcu pojawia się wiersz podobny do `Installed … packages in …` (liczba pakietów i czas mogą się różnić) i znak zachęty.

Środowisko przygotowuje się raz na komputer. Na kolejnych zajęciach na tym samym komputerze tego kroku nie trzeba powtarzać.

## 7. Uruchomienie JupyterLab

**JupyterLab** to program do pracy z notebookami, czyli dokumentami, które łączą tekst, kod i jego wyniki. Działa w przeglądarce internetowej, ale na Twoim komputerze. Terminal uruchamia lokalny serwer, a przeglądarka wyświetla jego okno.

W katalogu kursu wpisz:

```text
uv run --locked jupyter lab
```

`uv run` uruchamia program (tutaj `jupyter lab`) w środowisku kursu.

Po kilku sekundach przeglądarka otworzy kartę z JupyterLab. W terminalu pojawi się dużo komunikatów: to normalne.

Przy otwieraniu notebooka w terminalu pojawia się m.in. ostrzeżenie `[IPKernelApp] WARNING | Kernel is running over TCP without encryption.` Dotyczy ono połączenia między JupyterLab a Pythonem wewnątrz tego samego komputera: JupyterLab i Python przyjmują połączenia tylko pod adresami lokalnymi (`127.0.0.1`, `localhost`), niedostępnymi z innych komputerów. Przy pracy na własnym koncie można je pominąć.

- **Nie zamykaj okna terminala**, dopóki pracujesz. Zamknięcie terminala wyłącza JupyterLab.
- Jeśli przeglądarka nie otworzyła się sama, odszukaj w terminalu wiersz `Or copy and paste one of these URLs:`. W wierszu pod nim jest adres zaczynający się od `http://localhost:8888/lab?token=` (numer `8888` może być inny). Przytrzymaj Ctrl i kliknij adres albo skopiuj go (punkt 3) i wklej w pasku adresu przeglądarki.
- Przy pierwszym uruchomieniu JupyterLab może zapytać, czy pokazywać wiadomości projektu Jupyter (*Would you like to get notified about official Jupyter news?*). Odpowiedź nie ma znaczenia dla zajęć.

Menu i polecenia JupyterLab są po angielsku. W instrukcjach podajemy ich angielskie nazwy, np. **File → Save Notebook**.

**Otwórz pierwszy notebook.** Po lewej stronie okna JupyterLab jest panel z plikami katalogu kursu. Kliknij dwukrotnie katalog `labs`, potem `lab00`, a potem plik `lab00.ipynb`. Jeśli JupyterLab zapyta o jądro (*Select Kernel*), wybierz **Python 3 (ipykernel)**. Dalsze kroki są w notebooku.

## 8. Zakończenie pracy

1. Zapisz notebook: **File → Save Notebook** albo Ctrl+S.
2. Zamknij JupyterLab: w menu wybierz **File → Shut Down** i potwierdź. Kartę przeglądarki możesz potem zamknąć.

Alternatywnie można zatrzymać JupyterLab w terminalu klawiszami **Ctrl+C**:
- **Linux:** pojawi się pytanie `Shut down this Jupyter server (y/[n])?`. W ciągu 5 sekund wpisz `y` i naciśnij Enter albo naciśnij Ctrl+C drugi raz.
- **Windows:** JupyterLab zatrzymuje się od razu, bez pytania.

Po zatrzymaniu w terminalu znów pojawia się znak zachęty.

## 9. Ponowne uruchomienie na kolejnych zajęciach

Na tym samym komputerze wystarczy:

1. Otworzyć terminal w katalogu kursu (punkt 3) i sprawdzić to poleceniem `ls` (punkt 4).
2. Uruchomić JupyterLab:

   ```text
   uv run --locked jupyter lab
   ```

Internet nie jest do tego potrzebny. Jeśli uv mimo to próbuje coś pobrać, a połączenia nie ma, można wymusić pracę bez sieci:

```text
uv run --locked --offline jupyter lab
```

Na nowym komputerze trzeba wykonać kroki 1–7 od początku.

## 10. Gdzie jest Twoja praca

- Wszystko, co zapiszesz w notebookach, zostaje w plikach w katalogu kursu, np. `labs/lab00/lab00.ipynb`.
- Kopia zapasowa to po prostu kopia katalogu kursu, np. na pendrive. Katalog `.venv` można pominąć, bo `uv sync --locked` odtworzy go na każdym komputerze.
- Poprawione wersje materiałów publikujemy jako osobne pliki z opisem zmian. Twoje pliki nie są nadpisywane automatycznie. Nowy plik pobierasz i zapisujesz obok swojego.

## Typowe problemy

| Objaw | Prawdopodobna przyczyna | Co zrobić |
|---|---|---|
| Polecenie `uv` nie zostało rozpoznane lub znalezione | uv nie jest zainstalowany albo terminal otwarto przed instalacją | Zainstaluj uv (punkt 5), zamknij terminal i otwórz go ponownie. |
| ``error: No `pyproject.toml` found in current directory or any parent directory`` albo ``error: Failed to spawn: `jupyter` `` | Terminal jest w złym katalogu | Sprawdź `pwd` i `ls`, przejdź do katalogu kursu poleceniem `cd` (punkt 4). |
| Pliki nie dają się zapisać albo znikają | Praca wewnątrz archiwum ZIP | Rozpakuj archiwum (punkt 2) i pracuj w rozpakowanym katalogu. |
| `uv sync` kończy się błędem pobierania | Brak internetu lub przerwane połączenie | Sprawdź połączenie i uruchom polecenie ponownie. Wcześniej pobrane pliki nie zostaną pobrane drugi raz. |
| `The port 8888 is already in use, trying another port.` | Na komputerze działa już inny JupyterLab (np. w innym terminalu) | Nic nie trzeba robić: JupyterLab wybierze inny numer. Użyj adresu wypisanego w terminalu. |
| Przeglądarka nie otworzyła JupyterLab | Ustawienia systemu lub przeglądarki | Skopiuj adres z terminala (punkt 7). |
| W notebooku nie działa uruchamianie kodu | Nie wybrano jądra albo wybrano złe | W menu **Kernel → Change Kernel…** wybierz **Python 3 (ipykernel)**. |
| JupyterLab przestał reagować po zamknięciu terminala | Zamknięcie terminala wyłącza JupyterLab | Uruchom JupyterLab ponownie (punkt 9). Niezapisane zmiany mogą przepaść. |
| Brakuje katalogu `labs` albo plików z danymi | Zły katalog albo niepełne rozpakowanie | Sprawdź, czy jesteś w katalogu kursu (punkt 4). W razie potrzeby rozpakuj archiwum ponownie. |

Jeśli problem nie znika, skopiuj komunikat z terminala (zaznacz go myszą i skopiuj) i pokaż go prowadzącemu.

## Założenia, których jeszcze nie sprawdzono na komputerach pracowni

Instrukcję przygotowano na podstawie dokumentacji uv i JupyterLab oraz automatycznych testów środowiska kursu na Windows i Linux. Poniższe założenia potwierdzimy w pilotażu na komputerach pracowni:

- nazwy poleceń w menu systemu: **Wyodrębnij wszystkie…**, **Otwórz w terminalu**, **Rozpakuj tutaj** (zależą od wersji systemu i jego języka);
- ścieżka docelowa proponowana przez **Wyodrębnij wszystkie…**;
- przeciąganie katalogu do okna terminala wpisuje ścieżkę (z cudzysłowami, gdy zawiera spacje);
- kopiowanie z terminala prawym przyciskiem myszy (Windows) i otwieranie adresu kliknięciem z Ctrl;
- na Linuksie jest dostępny `curl` albo `wget`;
- instalacja uv bez uprawnień administratora działa na kontach studenckich;
- rozmiar pobierania (ok. 170 MB / 230 MB) i miejsce na dysku (ok. 1 GB): oszacowane z pliku `uv.lock` i zmierzone na innym systemie;
- zachowanie Ctrl+C na Windows (opisane na podstawie kodu źródłowego JupyterLab);
- pliki w katalogu domowym zostają na komputerze do kolejnych zajęć.
