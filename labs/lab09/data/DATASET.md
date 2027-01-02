# Dane Lab09: oceny pewności w dziesięciu badaniach (Confidence Database)

Wyniki dziesięciu badań, w których osoby odpowiadały w zadaniach z percepcji albo pamięci i oceniały pewność swoich odpowiedzi, oraz tabela opisu wszystkich badań bazy. Dane pochodzą z Confidence Database (Rahnev i in., 2020), udostępnionej w serwisie OSF na licencji CC0 1.0. Pliki badań mają te same bajty co w OSF, zmieniły się tylko ich nazwy i położenie. Opisy badań i tabela opisu bazy zostały przekształcone tak, żeby notebook mógł je odczytać bez dodatkowych pakietów (sekcja „Przygotowanie”).

## Pliki

| Plik lub folder | Opis |
|---|---|
| `studies/` | Sześć plików CSV z badaniami Części A, po jednym na badanie: `Faivre_2018_bioRxiv.csv`, `Hu_2017.csv`, `Kantner_2012_E1.csv`, `Kvam_2016.csv`, `Schmidt_2019_memory.csv` i `Schmidt_2019_perception.csv`. |
| `other_studies/` | Cztery pliki CSV z badaniami Części B i C: `Palser_2018.csv`, `Mazancieux_2018.csv`, `Gherman_2018.csv` i `Rouault_2020.csv`. |
| `readme/` | Dziesięć opisów badań po angielsku, napisanych przez osoby, które przekazały dane do bazy. Nazwa pliku to `readme_`, nazwa badania i rozszerzenie `.txt`. |
| `database_information.csv` | Tabela opisu bazy: jeden wiersz na każde ze 180 badań i 16 kolumn z informacjami o badaniu. |
| `LICENSE` | Tekst licencji CC0 1.0 Universal (Creative Commons). |

Kolumny są rozdzielone przecinkami. Rozmiary i sumy kontrolne SHA-256 wszystkich 21 plików danych są w pliku [`labs/data-manifest.json`](../../data-manifest.json). Pliki powstały z plików oryginalnych skryptem [`scripts/prepare_lab09_confidence.py`](../../../scripts/prepare_lab09_confidence.py) (sekcja „Przygotowanie”). Badania leżą w dwóch folderach po to, żeby wyszukanie plików `*.csv` w folderze `studies` dawało dokładnie sześć badań z Części A.

## Źródło

- Artykuł opisujący bazę: Rahnev, D., Desender, K., Lee, A. L. F., i in. (2020). The Confidence Database. *Nature Human Behaviour*, 4(3), 317–325. <https://doi.org/10.1038/s41562-019-0813-1>. Wersja internetowa ukazała się 3 lutego 2020 r. Dane bibliograficzne sprawdzone w bazie Europe PMC 1 stycznia 2027 r.
- Projekt w serwisie OSF: „Confidence database”, <https://osf.io/s46pr/>, założony 28 maja 2019 r. Autorzy bazy wciąż dodają do niej badania, więc jej zawartość się zmienia. Tabela opisu bazy, z której korzystamy, wymienia 180 badań.

Pliki badań i ich opisy leżą w folderze `Confidence Database` w magazynie plików projektu, a tabela opisu bazy — bezpośrednio w magazynie:

| Plik | Adres do pobrania | Rozmiar | SHA-256 | Udostępniony w OSF |
|---|---|---|---|---|
| `data_Faivre_2018_bioRxiv.csv` | <https://osf.io/download/w4rux/> | 218 399 B | `0fa810e0fbc257b38ba8339f7a862b1e4e2cbf5b507bbab1b15a92ba25078d83` | 21 kwietnia 2020 r. |
| `data_Kvam_2016.csv` | <https://osf.io/download/pm6yu/> | 118 739 B | `1707baca10539f142858b5efc136d330b04847bb043c5b2234f33a0aee9e6d53` | 21 kwietnia 2020 r. |
| `data_Schmidt_2019_perception.csv` | <https://osf.io/download/zx5mn/> | 536 999 B | `14ac78bc5b4aad9cbd823b6b05d377dd24e3eacf32638041efd28599ffba8a9b` | 21 kwietnia 2020 r. |
| `data_Hu_2017.csv` | <https://osf.io/download/zkswc/> | 123 610 B | `28017be8996597363cefd022276b43ec639c2ba2e1269c2342b6784ef8851185` | 21 kwietnia 2020 r. |
| `data_Kantner_2012_E1.csv` | <https://osf.io/download/w6h5r/> | 194 469 B | `09b2006168f68fbb4748f75ac2a12feebb80455ed50fdd0dab24a746b84717c8` | 21 kwietnia 2020 r. |
| `data_Schmidt_2019_memory.csv` | <https://osf.io/download/r9p27/> | 311 729 B | `6f50e7428b7f8b492bf83a35f60ef3043aab8302dfd58da76a3d29cf92987d2d` | 21 kwietnia 2020 r. |
| `data_Palser_2018.csv` | <https://osf.io/download/zyjxe/> | 312 212 B | `30ca6337846aa5265293a04b282b9618c3e233dea72de15acc6e5012e3f4f922` | 21 kwietnia 2020 r. |
| `data_Mazancieux_2018.csv` | <https://osf.io/download/s23de/> | 741 493 B | `d0d5d112355a0554a2ee2fb8991898bd828a6f8ce4cda5b9eee478f58edd7be8` | 21 kwietnia 2020 r. |
| `data_Gherman_2018.csv` | <https://osf.io/download/ky523/> | 217 613 B | `278bec7b354a7ec82ee618cef1564be021b67b480c11ae348ee70498a6a6f232` | 21 kwietnia 2020 r. |
| `data_Rouault_2020.csv` | <https://osf.io/download/9bsp3/> | 393 847 B | `ceb1321115e28510ba4039fdf675d5fc820e0a1a89dd3cb410543ddf92676017` | 11 listopada 2020 r. |
| `readme_Faivre_2018_bioRxiv.txt` | <https://osf.io/download/hbxg8/> | 1100 B | `5b217ab6480805c61a586e560cbaa8fe27dcd0a57435d68723f8d22856b46aaa` | 21 kwietnia 2020 r. |
| `readme_Kvam_2016.txt` | <https://osf.io/download/4rhxa/> | 1914 B | `004ed8a01993bf0872489a29aabf8803bb34e4e9ffc13a42581d622b1927d29d` | 21 kwietnia 2020 r. |
| `readme_Schmidt_2019_perception.txt` | <https://osf.io/download/cuabh/> | 2489 B | `c3cb07a409d75fd92a772a26b0e783f494355a943267d65ecfd9d6f4a5907e70` | 21 kwietnia 2020 r. |
| `readme_Hu_2017.txt` | <https://osf.io/download/8wu6t/> | 2792 B | `a9b07fd998562ca72ff8883faf6c089a057aee27f89f241ffd9fde2c17be2325` | 21 kwietnia 2020 r. |
| `readme_Kantner_2012_E1.txt` | <https://osf.io/download/fvdx2/> | 1755 B | `352d0efc424d56901dbf6108d8689f2884d8e5da0033631835c0bce1556f3d85` | 21 kwietnia 2020 r. |
| `readme_Schmidt_2019_memory.txt` | <https://osf.io/download/sm9jk/> | 2325 B | `de7d74fd67a1538886c2962afe3f23d8ded1826c7d4e434f9c4511dd04eb43d7` | 21 kwietnia 2020 r. |
| `readme_Palser_2018.txt` | <https://osf.io/download/qydvx/> | 2054 B | `48a46b562a2e8335620a2575ba7f4ce08a6f199c57395ffa276273d210dd4d0b` | 21 kwietnia 2020 r. |
| `readme_Mazancieux_2018.txt` | <https://osf.io/download/zs4rk/> | 2111 B | `55a0135bcd595d8a50836228c455c75e63991c7253cf5e346345c1be349940d7` | 21 kwietnia 2020 r. |
| `readme_Gherman_2018.txt` | <https://osf.io/download/bs75p/> | 2702 B | `48747b41099679102e9dada705769bfa0e194d05ef6f543636c7f209669e6366` | 21 kwietnia 2020 r. |
| `readme_Rouault_2020.txt` | <https://osf.io/download/3sn94/> | 2058 B | `4207302ffd5e9507c8adce80b3c6fab8dcb2b7fd1461082ae2008e6ee222d8c0` | 11 listopada 2020 r. |
| `Database_Information.xlsx` | <https://osf.io/download/xkc7b/> | 33 468 B | `ce89c9cb3001a7f75cd80b43edd6c547daa985846db4081a12cec7ac0fafcab5` | 31 sierpnia 2025 r. |

Pliki pobrano 21 grudnia 2026 r. Sumy SHA-256, które podaje dla nich OSF, zgadzają się z pobranymi plikami (sprawdzone 1 i 2 stycznia 2027 r.). Każdy z tych plików ma w OSF jedną wersję. Skrypt przygotowujący dane sprawdza rozmiar i sumę SHA-256 każdego z nich, więc wykryje zmianę pliku w OSF.

## Licencja

Licencję podaje projekt w OSF (sprawdzone 1 stycznia 2027 r.): nazwa licencji to „CC0 1.0 Universal”, a adres jej tekstu — <https://creativecommons.org/publicdomain/zero/1.0/legalcode>. Wszystkie używane pliki leżą w magazynie plików tego projektu.

CC0 (Creative Commons Zero) oznacza, że osoby udostępniające dane zrzekają się praw do nich w najszerszym zakresie, na jaki pozwala prawo. Dane można kopiować, zmieniać i rozpowszechniać bez żadnych warunków, także bez podawania autorstwa. Mimo to podajemy źródło bazy i artykuły, z których pochodzą dane poszczególnych badań (sekcja „Badania”), bo wymaga tego rzetelność naukowa. Pełny tekst licencji jest w pliku [`LICENSE`](LICENSE).

## Badania

Każdy plik badania ma pierwszy wiersz z nazwami kolumn (nagłówek), a każdy następny wiersz to jedna próba jednej osoby. Wszystkie dziesięć plików ma kolumny `Subj_idx` (numer osoby w badaniu), `Stimulus` (bodziec), `Response` (odpowiedź osoby) i `Confidence` (ocena pewności). Pozostałe kolumny zależą od badania. Znaczenie kodów w kolumnach i skalę pewności podaje readme badania. Liczby wierszy i osób policzyliśmy w plikach.

| Badanie | Folder | Wiersze | Osoby | Inne kolumny | Skala pewności według readme | `Category` w tabeli opisu bazy |
|---|---|---|---|---|---|---|
| Faivre_2018_bioRxiv | `studies` | 8092 | 37 | `RT_dec`, `RT_conf`, `Ease` | od 1 do 6 | `Perception` |
| Hu_2017 | `studies` | 5250 | 35 | `RT_dec`, `RT_conf`, `Accuracy` | od 1 do 6 | `Memory` |
| Kantner_2012_E1 | `studies` | 7872 | 41 | `RT_decConf`, `Accuracy`, `Raw_Response`, `StimulusType` | od 1 do 3, wyznaczona z odpowiedzi na skali od 1 do 6 | `Memory` |
| Kvam_2016 | `studies` | 4400 | 29 | `RT_decConf`, `DotProportion`, `DotNumber` | od 50 do 100 | `Perception` |
| Schmidt_2019_memory | `studies` | 10 799 | 27 | `RT_dec`, `RT_conf`, `Accuracy`, `Condition` | ciągła, od 1 do 6 | `Memory` |
| Schmidt_2019_perception | `studies` | 15 900 | 27 | `RT_dec`, `RT_conf`, `Contrast`, `Accuracy`, `Condition` | ciągła, od 1 do 6 | `Perception` |
| Palser_2018 | `other_studies` | 9600 | 48 | `RT_dec`, `RT_conf`, `Contrast`, `Condition` | ciągła, od 1 do 99 | `Perception` |
| Mazancieux_2018 | `other_studies` | 28 960 | 181 | `RT_decision`, `RT_confidence`, `Task` | 11 stopni, od 0% do 100% | `Mixed (Perception, Episodic memory, Semantic memory, Cognitive)` |
| Gherman_2018 | `other_studies` | 9600 | 30 | `RT_dec`, `RT_conf`, `Excluded_subj` | od 1 do 9 | `Perception` |
| Rouault_2020 | `other_studies` | 8066 | 41 | `RT_dec`, `RT_conf`, `Difficulty`, `Accuracy` | od 1 do 6 | `Perception` |

Artykuły, z których pochodzą dane badań, podajemy tak, jak zapisano je w plikach readme. Tych danych bibliograficznych nie sprawdzaliśmy w innych źródłach.

- Faivre_2018_bioRxiv: N. Faivre, L. Vuillaume, F. Bernasconi, R. Salomon, O. Blanke, A. Cleeremans (2018). Sensorimotor conflicts alter perceptual and action monitoring. bioRxiv, <https://doi.org/10.1101/504274>. Readme podaje „Experiments 1 and 2”.
- Hu_2017: Hu, X., Liu, Z., Chen, W., Zheng, J., Su, N., Wang, W., ... & Luo, L. (2017). Individual Differences in the Accuracy of Judgments of Learning Are Related to the Gray Matter Volume and Functional Connectivity of the Left Mid-Insula. Frontiers in human neuroscience, 11, 399.
- Kantner_2012_E1: Kantner, J., & Lindsay, D. S. (2012). Response bias in recognition memory as a cognitive trait. Memory & Cognition, 40(8), 1163-1177. Dane pochodzą z eksperymentu 1.
- Kvam_2016: Kvam, P. D., & Pleskac, T. J. (2016). Strength and weight: The determinants of choice and confidence. Cognition, 152, 170-180.
- Schmidt_2019_memory i Schmidt_2019_perception: Schmidt C., Reyes, G., Barrientos, M., Langer, A., & Sackur, J. (2019) Meditation focused on self-observation of the body impairs metacognitive efficiency. Consciousness and Cognition, 70, 116–125.
- Palser_2018: Palser, E. R., Fotopoulou, A., & Kilner, J. M. (2018). Altering movement parameters disrupts metacognitive accuracy. Consciousness and Cognition, 57, 33-40.
- Mazancieux_2018: Mazancieux, A., Fleming, S., Souchay, C., & Moulin, C. (2018). Retrospective confidence judgments across tasks: domain-general processes underlying metacognitive accuracy, <https://psyarxiv.com/dr7ba>.
- Gherman_2018: „Human VMPFC encodes early signatures of confidence in perceptual decisions”, eLife, 7: e38293 (<https://doi.org/10.7554/eLife.38293.002>). Readme nie podaje autorów artykułu, a jako osoby przekazujące dane wymienia Sabinę Gherman i Mariosa G. Philiastidesa.
- Rouault_2020: Rouault, M. & Fleming, S. M. (2020). Formation of global self-beliefs in the human brain. PNAS, in press. Według readme to eksperyment przeprowadzony poza skanerem.

**Te same osoby w dwóch badaniach.** Badania Schmidt_2019_memory i Schmidt_2019_perception mają te same 27 numerów osób i ten sam przydział każdej z nich do jednej z dwóch grup treningu (kolumna `Condition`). Oba readme podają ten sam artykuł i tę samą grupę osób badanych: „27 Chilean Students (18-35)”. Najpewniej są to więc te same osoby w dwóch zadaniach, choć baza nie podaje tego wprost.

## Braki i wartości spoza skali

Braki są zapisane w plikach tekstem `NaN`, który `pd.read_csv` odczytuje jako brakującą wartość.

- W sześciu badaniach z Części A i w badaniu Mazancieux_2018 nie brakuje żadnej wartości w kolumnach `Stimulus`, `Response` i `Confidence`.
- Palser_2018: 64 próby bez odpowiedzi i 107 prób bez oceny pewności. Każda próba bez odpowiedzi nie ma też oceny pewności. Readme: „NaN fields: There was a deadline on the response and so no answer was recorded.”
- Gherman_2018: 187 prób bez odpowiedzi i 370 prób bez oceny pewności. Readme: „NaN fields: Reflect failure to provide a valid response within the allocated time limit (1.5s for perceptual decisions and 3s for confidence ratings)”.
- Rouault_2020: 87 prób bez odpowiedzi i bez oceny pewności, w tych samych wierszach. Readme: „NaN fields: NaN fields come from when the time limit on response and/or confidence rating were missed.”

Wartości spoza skali opisanej w readme:

- Palser_2018: 32 oceny pewności większe niż 99, u 16 osób; największa wynosi 109. Readme: „Responses were not constrained by the program, and as such, there are a few responses greater than 99. These were discarded in our analyses.” Zostawiamy je w pliku, a notebook usuwa je przed analizą, tak jak autorzy badania.
- Rouault_2020: wartość 999 w kolumnie `Confidence` w 19 wierszach, u 12 osób. Readme jej nie opisuje. W tych wierszach `RT_conf` wynosi 0 albo jest ujemny. Nie wiemy, co oznacza ta wartość, więc jej nie zmieniamy.

Inne różnice między readme a plikami:

- Mazancieux_2018: readme opisuje skalę od 0% do 100% w 11 stopniach, a w kolumnie `Confidence` są liczby całkowite od 0 do 10. Readme nie podaje, jak zakodowano skalę w pliku.
- Faivre_2018_bioRxiv: readme nazywa kolumny czasu `RT_decision` i `RT_confidence`, a w pliku nazywają się `RT_dec` i `RT_conf`.
- Gherman_2018: readme wymienia sześć osób wykluczonych przez autorów z analiz, z powodami. Kolumna `Excluded_subj` oznacza ich wiersze wartością 1. Wiersze tych osób są w pliku.

## Tabela opisu bazy

Plik `database_information.csv` ma nagłówek i 180 wierszy, po jednym na badanie. Nazwy 16 kolumn są takie jak w arkuszu źródłowym: `Category`, `Name_in_database`, `Authors`, `Journal`, `Year`, `Expt_in_paper`, `Stimuli`, `Num_subjects`, `Min_trials_per_subject`, `Max_trials_per_subject`, `Num_tasks_x_conditions`, `Confidence_type`, `Confidence_scale`, `Conf_simultaneous_with_decision`, `Manipulations` i `Notes`. Kolumna `Name_in_database` zawiera nazwę badania. W 176 wierszach jest to nazwa pliku badania bez przedrostka `data_` i bez rozszerzenia, a w 4 wierszach — nazwa pliku z przedrostkiem, np. `data_Rahnev_2021`.

Wartości są takie jak w arkuszu, także tam, gdzie te same kategorie zapisano różnie. Na przykład w kolumnie `Category` jest 112 wartości `Perception` i 7 wartości `Perception ` ze spacją na końcu, a obok `Cognitive` jest też jedna wartość `Cognition`. Te niespójności wykorzystuje Część C notebooka.

## Przygotowanie

Skrypt [`scripts/prepare_lab09_confidence.py`](../../../scripts/prepare_lab09_confidence.py) sprawdza rozmiar i sumę SHA-256 każdego z 21 plików oryginalnych. Jeśli któregoś brakuje albo jest inny niż opublikowany, zatrzymuje się, nic nie zapisuje i wypisuje listę oczekiwanych plików. Potem:

1. **Pliki badań.** Kopiuje bajty pliku bez zmian, pod nazwą bez przedrostka `data_`, do folderu `studies` albo `other_studies`. Na przykład `data_Hu_2017.csv` staje się plikiem `studies/Hu_2017.csv`. Nazwa pliku bez rozszerzenia jest więc nazwą badania, tak jak w kolumnie `Name_in_database`. Bajty się nie zmieniają, więc suma SHA-256 każdego pliku badania jest taka jak w tabeli w sekcji „Źródło”. Pliki zachowują też oryginalne znaki końca wiersza: dziewięć z nich kończy wiersze znakami CR i LF (jak w systemie Windows), a `Rouault_2020.csv` — samym znakiem CR. Plik [`.gitattributes`](../../../.gitattributes) wyłącza dla tych plików zamianę znaków końca wiersza przez Git, dlatego kopia w repozytorium ma dokładnie te bajty. Plik `Mazancieux_2018.csv` zaczyna się od znacznika kolejności bajtów UTF-8 (BOM, bajty `EF BB BF`). `pd.read_csv` go pomija, więc pierwsza kolumna nazywa się `Subj_idx`.
2. **Opisy badań.** Zachowuje nazwę pliku, a tekst zapisuje w kodowaniu UTF-8 ze znakiem LF na końcu wiersza. Oryginały mają różne kodowania: readme badania Hu_2017 jest zapisane w kodowaniu GBK (chińskim), readme badań Schmidt_2019_memory, Schmidt_2019_perception i Mazancieux_2018 — w Windows-1252, a pozostałe sześć — w UTF-8. Kodowanie każdego pliku ustaliliśmy z jego bajtów spoza ASCII. Na przykład w readme badania Hu_2017 bajty `A1 B0` i `A1 B1` to w kodowaniu GBK cudzysłowy “ i ”, które pasują do tekstu w tym miejscu. Jeden oryginał kończy wiersze znakiem LF, trzy — znakami CR i LF, a sześć ma oba rodzaje końców wiersza. Dlatego przekształcenia nie da się odwrócić co do bajtu, a sumy SHA-256 plików w folderze `readme` różnią się od sum w OSF. Tekst się nie zmienia: oryginał odczytany w swoim kodowaniu, po zamianie znaków CR i LF na LF, jest taki sam jak plik w folderze `readme`. Dzięki temu notebook otwiera każdy opis z kodowaniem `utf-8`.
3. **Tabela opisu bazy.** Odczytuje jedyny arkusz (`Database_Information`) pliku `Database_Information.xlsx` i zapisuje go jako `database_information.csv` w kodowaniu UTF-8, ze znakiem LF na końcu wiersza. Sprawdza nazwy 16 kolumn i liczbę komórek w każdym wierszu. Tekst komórek zapisuje bez zmian, także spacje na końcu, liczby całkowite — bez części dziesiętnej, a puste komórki — jako puste pola. Pole bierze w cudzysłów tylko wtedy, gdy zawiera przecinek, cudzysłów albo znak końca wiersza. Zatrzymuje się, jeśli komórka zawiera coś innego niż tekst albo liczbę całkowitą.

Plik Excel odczytuje pakiet openpyxl. Nie ma go w środowisku kursu, bo potrzebny jest tylko do przygotowania danych, więc polecenie dodaje go na czas uruchomienia. Każde uruchomienie daje te same bajty. Polecenie, uruchamiane z katalogu kursu, po pobraniu 20 plików badań i opisów do jednego katalogu poza katalogiem kursu i tabeli opisu bazy w dowolne miejsce:

```
uv run --locked --with openpyxl==3.1.5 python scripts/prepare_lab09_confidence.py --source ŚCIEŻKA --metadata ŚCIEŻKA/Database_Information.xlsx
```

Polecenie `uv run --locked python scripts/prepare_lab09_confidence.py --help` wypisuje adresy, rozmiary i sumy kontrolne plików oryginalnych.

## Ograniczenia

- Pliki są kopiami wersji z OSF pobranych 21 grudnia 2026 r. Badania dodane do bazy później albo poprawki plików nie są tu uwzględnione.
- Opisy badań i tabelę opisu bazy przygotowały osoby przekazujące dane. Nie porównywaliśmy ich z artykułami. Tam, gdzie readme i plik różnią się w sprawdzalnych szczegółach, podajemy obie wersje (sekcja „Braki i wartości spoza skali”).
- Numer osoby (`Subj_idx`) jest ważny tylko w obrębie jednego badania. Para (badanie, numer osoby) wskazuje wiersze jednej osoby w jednym badaniu, ale nie dowodzi, że osoby z różnych badań to różni ludzie (sekcja „Badania”).
- Znaczenie wartości 999 w badaniu Rouault_2020 jest nieznane.
