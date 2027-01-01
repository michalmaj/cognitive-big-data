# Lab00 — Przygotowanie komputera i pierwsze uruchomienie

Ta instrukcja prowadzi od pobrania materiałów do otwarcia pierwszego notebooka w JupyterLab. Nie wymaga wcześniejszego doświadczenia z terminalem ani z programowaniem.

- **Planowany czas:** ok. 25 minut przygotowania komputera, potem ok. 15 minut ćwiczeń w notebooku [`lab00.ipynb`](lab00.ipynb).
- **Potrzebne:** komputer z Windows albo Linuksem (procesor x86-64), połączenie z internetem (przy pierwszym przygotowaniu komputera, a potem jeszcze w Lab06 i Lab08, do pobrania danych), ok. 1 GB wolnego miejsca na dysku.
- **Kiedy wracać do tej instrukcji:** przy pracy na nowym komputerze lub koncie, po nieobecności na pierwszych zajęciach albo gdy coś przestało działać (sekcja [Typowe problemy](#typowe-problemy)).

Instrukcję czyta się po kolei. Fragmenty różne dla systemów są oznaczone **Windows** i **Linux**: wykonaj tylko te dla swojego systemu.

Co trzeba zrobić, opisują numerowane kroki i pogrubione polecenia, np. **Zainstaluj uv**. Tekst do wpisania w terminalu jest w szarych ramkach. Akapity zaczynające się od **Co się dzieje** wyjaśniają, co robią te polecenia. Niczego w nich nie trzeba wykonywać, ale pomagają zrozumieć komunikaty w terminalu i poradzić sobie z problemami.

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
10. [Gdzie jest zapisana praca](#10-gdzie-jest-zapisana-praca)
11. [Typowe problemy](#typowe-problemy)
12. [Założenia, których jeszcze nie sprawdzono na komputerach pracowni](#założenia-których-jeszcze-nie-sprawdzono-na-komputerach-pracowni)

## 1. Pobranie materiałów

Materiały są w jednym archiwum ZIP, czyli pliku, który zawiera wiele spakowanych plików i katalogów.

1. Otwórz w przeglądarce stronę <https://github.com/michalmaj/cognitive-big-data>.
2. Kliknij zielony przycisk **Code**, a potem **Download ZIP**.
3. Przeglądarka zapisze plik `cognitive-big-data-main.zip`, zwykle w katalogu **Pobrane** (ang. *Downloads*).

> Na pierwszych zajęciach pobieramy archiwum w ten sposób. W trakcie semestru materiały będą dostępne także jako archiwum konkretnej wersji kursu. Osoba prowadząca zajęcia poda, skąd je pobrać.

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

**Terminal** to okno, w którym wydaje się komputerowi polecenia, wpisując je z klawiatury. Polecenie wpisuje się w ostatnim wierszu i zatwierdza klawiszem **Enter**. Komputer wypisuje wynik pod spodem, a potem pokazuje **znak zachęty** (ang. *prompt*): początek nowego wiersza, który pokazuje bieżący katalog i informuje, że można wpisać kolejne polecenie.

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

Terminal zawsze „jest” w jakimś katalogu, czyli w **bieżącym katalogu**. Polecenia kursu działają tylko w katalogu kursu, więc najpierw trzeba to sprawdzić. Trzy poniższe polecenia działają tak samo w PowerShell i w Linuksie. W PowerShell są to skrócone nazwy poleceń `Get-Location`, `Get-ChildItem` i `Set-Location`.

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

**Zainstaluj uv.** Skopiuj polecenie dla swojego systemu, wklej je w terminalu i naciśnij Enter. Polecenia pochodzą z oficjalnej dokumentacji uv (<https://docs.astral.sh/uv/getting-started/installation/>). Instalator umieszcza uv w katalogu konta użytkownika, więc nie potrzebuje uprawnień administratora.

**Windows** (w PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Linux** (w terminalu):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Jeśli pojawi się błąd, że polecenie `curl` nie zostało znalezione, użyj wariantu z programem `wget`:

```bash
wget -qO- https://astral.sh/uv/install.sh | sh
```

**Co się dzieje.** Każde z tych poleceń pobiera z oficjalnej strony uv (`astral.sh`) skrypt instalacyjny, czyli krótki program, i od razu go uruchamia. Skrypt kopiuje uv do katalogu konta użytkownika. Składni tych poleceń nie trzeba znać. Polecenie uruchamia program pobrany z internetu, dlatego kopiuj je tylko z tej instrukcji albo z dokumentacji uv. W systemie Windows fragment `-ExecutionPolicy ByPass` zmienia zasady uruchamiania skryptów tylko dla tego jednego polecenia, tak aby można było uruchomić skrypt instalacyjny.

**Po instalacji zamknij terminal i otwórz go ponownie w katalogu kursu** (punkt 3). Potem ponownie sprawdź `uv --version`.

**Co się dzieje.** Instalator dopisuje uv do listy miejsc, w których system szuka programów, ale terminal otwarty wcześniej o tym nie wie.

## 6. Przygotowanie środowiska

W katalogu kursu (sprawdź poleceniem `ls`) wpisz:

```text
uv sync --locked
```

Za pierwszym razem pobieranych jest ok. 170 MB (Windows) lub 230 MB (Linux), razem z Pythonem. Trwa to od kilkudziesięciu sekund do kilku minut, zależnie od łącza. Terminal wypisuje w tym czasie kolejne komunikaty, np. listę instalowanych pakietów, w której każdy wiersz zaczyna się od `+`. Na końcu pojawia się wiersz podobny do `Installed … packages in …` (liczba pakietów i czas mogą się różnić) i znak zachęty.

**Co się dzieje.**
- `uv sync` odczytuje pliki `pyproject.toml` oraz `uv.lock` i przygotowuje środowisko: pobiera pakiety (i w razie potrzeby Pythona), a potem instaluje je w katalogu `.venv` wewnątrz katalogu kursu. Jeśli `.venv` już istnieje, uv doinstalowuje albo usuwa pakiety tak, aby środowisko zgadzało się z plikiem `uv.lock`.
- `--locked` pilnuje, żeby plik `uv.lock` się nie zmienił. W tym pliku zapisano dokładne wersje pakietów kursu i uv instaluje właśnie te wersje. Jeśli `uv.lock` nie pasuje do `pyproject.toml`, uv zgłosi błąd, zamiast zaktualizować `uv.lock`. `--locked` nie blokuje zmian w samym środowisku: `uv sync` nadal instaluje pakiety w `.venv`.

Środowisko przygotowuje się raz. Na kolejnych zajęciach tego kroku nie trzeba powtarzać, jeśli katalog kursu razem z katalogiem `.venv` jest na miejscu i pracujesz na tym samym koncie. Szczegóły są w [punkcie 9](#9-ponowne-uruchomienie-na-kolejnych-zajęciach).

## 7. Uruchomienie JupyterLab

**JupyterLab** to program do pracy z notebookami, czyli dokumentami, które łączą tekst, kod i jego wyniki. Działa w przeglądarce internetowej, ale na tym samym komputerze: terminal uruchamia lokalny serwer, a przeglądarka wyświetla jego okno.

W katalogu kursu wpisz:

```text
uv run --locked jupyter lab
```

**Co się dzieje.** `uv run` uruchamia program (tutaj `jupyter lab`) w środowisku kursu. `--locked` ma to samo znaczenie co w punkcie 6.

Po kilku sekundach przeglądarka otworzy kartę z JupyterLab. W terminalu pojawi się dużo komunikatów: to normalne.

**Co się dzieje.** Przy otwieraniu notebooka w terminalu pojawia się m.in. ostrzeżenie `[IPKernelApp] WARNING | Kernel is running over TCP without encryption.` Dotyczy ono połączenia między JupyterLab a Pythonem wewnątrz tego samego komputera: JupyterLab i Python przyjmują połączenia tylko pod adresami lokalnymi (`127.0.0.1`, `localhost`), niedostępnymi z innych komputerów. Przy pracy na własnym koncie można je pominąć.

- **Nie zamykaj okna terminala**, dopóki pracujesz. Zamknięcie terminala wyłącza JupyterLab.
- Jeśli przeglądarka nie otworzyła się sama, odszukaj w terminalu wiersz `Or copy and paste one of these URLs:`. W wierszu pod nim jest adres zaczynający się od `http://localhost:8888/lab?token=` (numer `8888` może być inny). Przytrzymaj Ctrl i kliknij adres albo skopiuj go (punkt 3) i wklej w pasku adresu przeglądarki.
- Fragment adresu po `token=` działa jak hasło do uruchomionego JupyterLab. Nie przekazuj tego adresu innym osobom, np. na czacie zajęć.
- Przy pierwszym uruchomieniu JupyterLab może zapytać, czy pokazywać wiadomości projektu Jupyter (*Would you like to get notified about official Jupyter news?*). Odpowiedź nie ma znaczenia dla zajęć.

Menu i polecenia JupyterLab są po angielsku. W instrukcjach podajemy ich angielskie nazwy, np. **File → Save Notebook**.

**Otwórz pierwszy notebook.** Po lewej stronie okna JupyterLab jest panel z plikami katalogu kursu. Kliknij dwukrotnie katalog `labs`, potem `lab00`, a potem plik `lab00.ipynb`. Jeśli JupyterLab zapyta o jądro (*Select Kernel*), wybierz **Python 3 (ipykernel)**. Dalsze kroki są w notebooku.

## 8. Zakończenie pracy

1. Zapisz notebook: **File → Save Notebook** albo Ctrl+S.
2. Zamknij JupyterLab: w menu wybierz **File → Shut Down** i potwierdź. Kartę przeglądarki możesz potem zamknąć.

JupyterLab można też zatrzymać w terminalu klawiszami **Ctrl+C**:
- **Linux:** pojawi się pytanie `Shut down this Jupyter server (y/[n])?`. W ciągu 5 sekund wpisz `y` i naciśnij Enter albo naciśnij Ctrl+C drugi raz.
- **Windows:** JupyterLab zatrzymuje się od razu, bez pytania.

Po zatrzymaniu w terminalu znów pojawia się znak zachęty.

## 9. Ponowne uruchomienie na kolejnych zajęciach

Punktów 1–6 nie trzeba powtarzać, jeśli spełnione są oba warunki:

- katalog kursu z poprzednich zajęć jest na miejscu, a w nim katalog `.venv` przygotowany w punkcie 6;
- pracujesz na tym samym koncie użytkownika co wtedy. uv przechowuje pobranego Pythona w katalogu konta, a środowisko w `.venv` z niego korzysta.

Wtedy wystarczy:

1. Otworzyć terminal w katalogu kursu (punkt 3) i sprawdzić to poleceniem `ls` (punkt 4).
2. Uruchomić JupyterLab:

   ```text
   uv run --locked jupyter lab
   ```

Internet nie jest do tego potrzebny. Jeśli uv mimo to próbuje coś pobrać, a połączenia nie ma, można wymusić pracę bez sieci:

```text
uv run --locked --offline jupyter lab
```

Jeśli któryś warunek nie jest spełniony, np. na innym komputerze, na innym koncie albo po usunięciu katalogu kursu, przejdź instrukcję od punktu 1. Punkty już wykonane można pominąć, np. instalację uv, jeśli polecenie `uv --version` działa.

## 10. Gdzie jest zapisana praca

- Wszystko, co zapiszesz w notebookach, zostaje w plikach w katalogu kursu, np. `labs/lab00/lab00.ipynb`.
- Kopia zapasowa to po prostu kopia katalogu kursu, np. na pendrive. Katalog `.venv` można pominąć, bo `uv sync --locked` odtworzy go na każdym komputerze.
- Poprawione wersje materiałów publikujemy jako osobne pliki z opisem zmian. Pliki w katalogu kursu nie są nadpisywane automatycznie: nowy plik pobiera się i zapisuje obok dotychczasowego.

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
| Brakuje katalogu `labs` albo plików z danymi, które są w materiałach kursu | Zły katalog albo niepełne rozpakowanie | Sprawdź, czy jesteś w katalogu kursu (punkt 4). W razie potrzeby rozpakuj archiwum ponownie. |
| W Lab06 brakuje plików z danymi albo ich wczytanie kończy się błędem `FileNotFoundError` | Danych do Lab06 nie ma w materiałach kursu: notebook Lab06 pobiera je za twoją zgodą przy pierwszym uruchomieniu | Ponowne rozpakowanie archiwum nie pomoże. W notebooku [Lab06](../lab06/lab06.ipynb) uruchom komórkę z sekcji „Przygotowanie danych” i postępuj według jej komunikatu. |
| W Lab08 brakuje pliku `circle.ndjson` albo jego wczytanie kończy się błędem `FileNotFoundError` | Tego dużego pliku nie ma w materiałach kursu: notebook Lab08 pobiera go z wydania danych kursu na GitHubie przy pierwszym uruchomieniu | Ponowne rozpakowanie archiwum nie pomoże. W notebooku [Lab08](../lab08/lab08.ipynb) uruchom komórkę z sekcji „Przygotowanie danych” i postępuj według jej komunikatu. |

Jeśli problem nie znika, skopiuj komunikat z terminala (zaznacz go myszą i skopiuj) i pokaż go osobie prowadzącej zajęcia.

## Założenia, których jeszcze nie sprawdzono na komputerach pracowni

Instrukcję przygotowano na podstawie dokumentacji uv i JupyterLab oraz automatycznych testów środowiska kursu na Windows i Linux. Poniższe założenia potwierdzimy w pilotażu na komputerach pracowni:

- nazwy poleceń w menu systemu: **Wyodrębnij wszystkie…**, **Otwórz w terminalu**, **Rozpakuj tutaj** (zależą od wersji systemu i jego języka);
- ścieżka docelowa proponowana przez **Wyodrębnij wszystkie…**;
- przeciąganie katalogu do okna terminala wpisuje ścieżkę (z cudzysłowami, gdy zawiera spacje);
- kopiowanie z terminala prawym przyciskiem myszy (Windows) i otwieranie adresu kliknięciem z Ctrl;
- na Linuksie jest dostępny `curl` albo `wget`;
- instalacja uv bez uprawnień administratora działa na kontach studenckich;
- rozmiar pobierania (ok. 170 MB / 230 MB) i miejsce na dysku (ok. 1 GB): oszacowane z pliku `uv.lock` i zmierzone na innym systemie;
- sieć uczelni pozwala notebookowi Lab06 pobrać z serwisu Figshare arkusz z danymi (ok. 3,8 MB), także gdy pobiera go jednocześnie cała grupa;
- sieć uczelni pozwala notebookowi Lab08 pobrać z GitHuba plik z rysunkami (40,4 MB), także gdy pobiera go jednocześnie cała grupa;
- zachowanie Ctrl+C na Windows (opisane na podstawie kodu źródłowego JupyterLab);
- pliki w katalogu domowym zostają na komputerze do kolejnych zajęć.
