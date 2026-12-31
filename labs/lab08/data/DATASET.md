# Dane Lab08: rysunki koła z gry Quick, Draw!

Rysunki koła wykonane w internetowej grze Quick, Draw!. Każdy rysunek to jedna lub więcej kresek, a każda kreska to ciąg punktów zapisanych współrzędnymi, w kolejności rysowania. Dane pochodzą ze zbioru The Quick, Draw! Dataset (Google), z jego wersji uproszczonej (simplified).

## Pliki

| Plik | Opis | Gdzie jest |
|---|---|---|
| `circle.ndjson` | Wszystkie 122 876 rysunków koła z wersji uproszczonej zbioru, jeden rysunek w jednym wierszu. Plik oryginalny, bez zmian. | w wydaniu danych kursu (sekcja „Pobranie”) |
| `examples.ndjson` | 8 rysunków z `circle.ndjson`, bez zmian (sekcja „Wybrane rysunki”). | w repozytorium |
| `LICENSE` | Tekst licencji Creative Commons Attribution 4.0 International (CC BY 4.0). | w repozytorium |

Oba pliki z rysunkami mają format NDJSON (JSON Lines): każdy wiersz to jeden obiekt JSON, czyli jeden rekord opisujący jeden rysunek. Pliki zawierają tylko znaki ASCII, a wiersze kończą się znakiem nowego wiersza (LF). Rozmiary i sumy kontrolne SHA-256 obu plików są w pliku [`labs/data-manifest.json`](../../data-manifest.json).

## Pobranie

`circle.ndjson` ma 40 382 508 B (40,4 MB), a kurs przechowuje w repozytorium tylko pliki do 1 MB. Dlatego plik leży w wydaniu danych kursu `data-lab08-v1` (<https://github.com/michalmaj/cognitive-big-data/releases/tag/data-lab08-v1>), pod adresem:

<https://github.com/michalmaj/cognitive-big-data/releases/download/data-lab08-v1/circle.ndjson>

Wydanie danych jest niezmienne: GitHub nie pozwala zmienić jego pliku ani tagu. Poprawione dane dostałyby nowe wydanie (`data-lab08-v2`) i nową sumę kontrolną w `labs/data-manifest.json`.

Plik pobiera moduł [`labs/course_data.py`](../../course_data.py). Sprawdza on rozmiar i sumę SHA-256 pliku z `labs/data-manifest.json` i zapisuje plik w tym katalogu pod nazwą `circle.ndjson` dopiero wtedy, gdy obie się zgadzają. Pobrany plik nie trafia do repozytorium (plik `.gitignore`). Osoba prowadząca zajęcia może przygotować dane wcześniej, poleceniem uruchomionym z katalogu kursu:

```
uv run python labs/course_data.py lab08
```

a sprawdzić je bez pobierania i bez zmieniania plików poleceniem:

```
uv run python labs/course_data.py lab08 --check
```

## Źródło

- Zbiór: The Quick, Draw! Dataset, Google, <https://github.com/googlecreativelab/quickdraw-dataset>. Repozytorium zbioru jest zarchiwizowane (tylko do odczytu); ostatnia zmiana 11 marca 2025 r. (sprawdzone 31 grudnia 2026 r.).
- Gra: Quick, Draw!, <https://quickdraw.withgoogle.com>.
- Wielkość zbioru. `README.md` zbioru: „The Quick Draw Dataset is a collection of 50 million drawings across 345 categories”. Wersja uproszczona to 345 plików `.ndjson`, po jednym na kategorię, razem 24 012 946 545 B (24,0 GB); pliki mają od 26 007 236 B do 185 191 250 B. Rozmiary to suma rozmiarów plików podawanych przez magazyn Google Cloud Storage dla katalogu `full/simplified/` (sprawdzone 31 grudnia 2026 r.).

Plik oryginalny leży w magazynie Google Cloud Storage, z którego zbiór udostępnia swoje pliki:

| Plik | Adres do pobrania | Rozmiar | SHA-256 | MD5 podawane przez serwer (base64) |
|---|---|---|---|---|
| `circle.ndjson` | <https://storage.googleapis.com/quickdraw_dataset/full/simplified/circle.ndjson> | 40 382 508 B | `242f91bee08313a2617d187049f88addeabcd0660af60c11934d5216807c0206` | `7P4zhcAv7vkRlQLG0T45Sw==` |

Plik pobrano 21 grudnia 2026 r. Serwer podaje, że plik zmieniono ostatnio 18 maja 2017 r. (nagłówek `Last-Modified`), a numer wersji pliku w magazynie to 1495085660286878 (nagłówek `x-goog-generation`). Rozmiar, data zmiany, numer wersji i suma MD5 podawana przez serwer (nagłówek `x-goog-hash`) były takie same 30 i 31 grudnia 2026 r., a suma MD5 zgadza się z pobranym plikiem. Plik w wydaniu danych kursu to ten sam plik: ma ten sam rozmiar i te same sumy SHA-256 i MD5.

## Licencja

Licencję podaje repozytorium zbioru. Sekcja „License” pliku `README.md` i plik `LICENSE` (oba sprawdzone 31 grudnia 2026 r.) zawierają to samo zdanie:

> This data made available by Google, Inc. under the Creative Commons Attribution 4.0 International license.

Plik `LICENSE` zbioru podaje też adres licencji: <https://creativecommons.org/licenses/by/4.0/>.

CC BY 4.0 pozwala kopiować, rozpowszechniać i zmieniać materiał w dowolnym celu pod warunkiem uznania autorstwa: podania autorów, odesłania do źródła i do licencji oraz zaznaczenia, czy materiał zmieniono. Spełniamy te warunki tak:

- autorstwo (Google, Inc.), źródło i licencja są podane w tym pliku, w opisie wydania danych kursu i w opisie danych w notebooku. Zbiór nie podaje informacji o prawach autorskich (copyright notice), więc nie ma czego zachować;
- `circle.ndjson` jest plikiem oryginalnym, bez zmian (te same sumy kontrolne co plik w Google Cloud Storage);
- `examples.ndjson` to wybór 8 rekordów z `circle.ndjson`, w innej kolejności niż w pliku. Same rekordy są skopiowane bez zmian, całe wiersze (sekcja „Wybrane rysunki”);
- wcześniejsze zmiany, wprowadzone w zbiorze przy przygotowaniu wersji uproszczonej, opisuje sekcja „Wersja uproszczona”;
- pełny tekst licencji jest w pliku [`LICENSE`](LICENSE). Zgodnie z licencją materiał jest udostępniony w stanie, w jakim jest, bez gwarancji (sekcja 5 licencji).

Kurs nie jest powiązany z Google ani przez Google wspierany. Nazwy „Quick, Draw!” używamy tylko do wskazania źródła danych.

## Treść rysunków

`README.md` zbioru ostrzega:

> Please keep in mind that while this collection of drawings was individually moderated, it may still contain inappropriate content.

Czyli: rysunki przejrzano, ale mimo to wśród nich mogą być treści niestosowne. Dlatego Lab08 pokazuje na wykresie tylko rysunki z `examples.ndjson`, obejrzane przed publikacją, a żadne zadanie nie każe rysować rekordów z `circle.ndjson`. Wszystkie pozostałe rysunki lab analizuje tylko jako liczby.

## Klucze rekordu

Każdy rekord ma sześć kluczy, zawsze w tej samej kolejności. Znaczenie według tabeli formatu w `README.md` zbioru, wartości — z pliku `circle.ndjson`.

| Klucz | Znaczenie | Wartości w `circle.ndjson` |
|---|---|---|
| `word` | kategoria, którą gra podała do narysowania | `circle` we wszystkich rekordach |
| `countrycode` | dwuliterowy kod kraju (ISO 3166-1 alfa-2), w którym była osoba grająca | 172 różne kody; `ZZ` w 89 rekordach |
| `timestamp` | czas wykonania rysunku | tekst, np. `2017-01-25 03:11:35.55071 UTC`; od 2017-01-23 do 2017-03-29, w czasie UTC |
| `recognized` | czy gra rozpoznała rysunek | `true` w 118 808 rekordach, `false` w 4068 |
| `key_id` | identyfikator rysunku | tekst z samych cyfr, np. `5266005389475840`; 122 876 różnych, czyli każdy rysunek ma inny |
| `drawing` | rysunek: lista kresek | od 1 do 100 kresek; 1 kreska w 110 302 rysunkach (89,8%) |

**Kreski i punkty.** Każda kreska to lista dwóch list liczb: współrzędnych x i współrzędnych y kolejnych punktów kreski. Obie listy mają tę samą długość: pierwszy punkt kreski ma współrzędne podane jako pierwsze liczby obu list, drugi — jako drugie, i tak dalej. Współrzędne są liczbami całkowitymi od 0 do 255. Rysunek ma od 2 do 1148 punktów, średnio 26,8. Wiersze pliku mają od 155 do 7973 znaków.

**Kierunek osi.** Według `README.md` zbioru rysunek jest wyrównany do lewego górnego rogu tak, by najmniejsze współrzędne wynosiły 0 (sekcja „Wersja uproszczona”, krok 1). Punkt (0, 0) to więc lewy górny róg obszaru, w którym leżą rysunki: x rośnie w prawo, a y w dół, jak zwykle na ekranie. Nie każdy rysunek dotyka jednak lewej i górnej krawędzi tego obszaru (sekcja „Rozbieżności między `README.md` a plikiem”).

Rekord nie zawiera danych o osobie grającej poza krajem: nie ma w nim identyfikatora osoby, wieku ani urządzenia.

## Pomiar

Fakty o grze ze źródeł podanych przy każdym punkcie, sprawdzone 30 grudnia 2026 r.

- **Zadanie.** Osoby grające miały narysować przedmiot z podanej kategorii w mniej niż 20 sekund: „an online game where the players are asked to draw objects belonging to a particular object class in less than 20 seconds” (Ha, D., i Eck, D. (2017). *A Neural Representation of Sketch Drawings*. arXiv:1704.03477v4, sekcja 3.1, <https://arxiv.org/abs/1704.03477v4>). Strona gry: „Draw in under 20 seconds”.
- **Rozpoznanie.** O tym, czy rysunek został rozpoznany, decydowała sieć neuronowa: „You draw, and a neural network tries to guess what you’re drawing.” (strona gry). Według strony gry model uczył się dalej: „the more you play with it, the more it will learn”. `recognized` jest więc decyzją modelu, który mógł się zmieniać, a nie oceną człowieka.
- **Kraj.** `README.md` opisuje `countrycode` jako kod kraju, „where the player was located”, ale nie mówi, jak go ustalano.
- **Urządzenia.** Według `README.md` rysunki surowe różnią się rozmiarem i liczbą punktów „due to the different devices used for display and input”. Rekord nie mówi, na jakim urządzeniu rysowano.

Czego źródła nie podają: jak gra ustalała kraj, na jakich urządzeniach (mysz, ekran dotykowy) powstały poszczególne rysunki i czy jedna osoba mogła narysować koło więcej niż raz. Tych luk nie uzupełniamy przypuszczeniami.

## Wersja uproszczona

Według `README.md` zbioru (sekcja „Simplified Drawing files”) przy przygotowaniu tej wersji uproszczono wektory rysunków, usunięto informacje o czasie i umieszczono rysunki w obszarze 256 × 256. Kroki:

1. wyrównanie rysunku do lewego górnego rogu, tak by najmniejsze współrzędne wynosiły 0;
2. równomierne przeskalowanie rysunku, tak by największa współrzędna wynosiła 255;
3. ponowne próbkowanie kresek co 1 piksel, czyli rozmieszczenie punktów każdej kreski na nowo, w odstępach 1 piksela;
4. uproszczenie kresek algorytmem Ramera–Douglasa–Peuckera z parametrem epsilon 2,0. Algorytm usuwa punkty, które prawie nie zmieniają kształtu kreski; epsilon to dopuszczalne odchylenie uproszczonej kreski od kreski przed uproszczeniem, w pikselach.

Przesunięcie i równomierne przeskalowanie nie zmieniają kształtu rysunku, ale zacierają jego rozmiar i położenie na ekranie. Opis tych kroków nie wspomina o zmianie kolejności punktów w kresce. Tego nie sprawdzono na danych surowych. Wynik kroków 1 i 2 nie zgadza się z częścią rysunków w pliku (sekcja „Rozbieżności między `README.md` a plikiem”).

## Rozbieżności między `README.md` a plikiem

- `README.md` podaje typ `key_id` jako „64-bit unsigned integer”, a w pliku `key_id` jest tekstem (w cudzysłowie) złożonym z cyfr.
- `README.md` podaje typ `drawing` jako „string” i opisuje go jako tablicę JSON („A JSON array representing the vector drawing”). W pliku `drawing` jest tablicą JSON, a nie tekstem.
- `README.md` opisuje kreskę w danych surowych jako trzy listy: x, y i czas t. W wersji uproszczonej kreska ma dwie listy, x i y, zgodnie z opisem uproszczenia (usunięty czas).
- Według `README.md` (kroki 1 i 2 w sekcji „Wersja uproszczona”) najmniejsze x i najmniejsze y każdego rysunku wynoszą 0, a jego największa współrzędna wynosi 255. W pliku tak jest w 87 520 rysunkach (71,2%). W pozostałych 35 356: najmniejsze x jest większe od 0 w 14 590 rysunkach (najwyżej 11), najmniejsze y — w 12 678 (najwyżej 13), a największa współrzędna jest mniejsza od 255 w 13 654 (najmniej 217). Wśród wybranych rysunków dotyczy to rysunków 1, 3, 6 i 7. `README.md` tego nie wyjaśnia, a przyczyny nie ustalano.
- `README.md` nie wyjaśnia kodu `ZZ`, który występuje w 89 rekordach.

## Wybrane rysunki

`examples.ndjson` ma 2587 B: 8 rekordów z `circle.ndjson`, każdy skopiowany bez zmian, cały wiersz; wiersze mają od 295 do 367 znaków. Każdy to pierwszy rekord w kolejności pliku `circle.ndjson`, który spełnia swój warunek:

- rysunki 1–5: rozpoznane przez grę, z jedną kreską; z Polski i z Japonii po jednym rysowanym w każdym z dwóch kierunków (zgodnie z ruchem wskazówek zegara i przeciwnie), ze Stanów Zjednoczonych jeden;
- rysunek 6: rozpoznany, z dwiema kreskami, z których pierwsza ma co najmniej 3 punkty;
- rysunek 7: rozpoznany, którego pierwsza kreska ma tylko 2 punkty;
- rysunek 8: nierozpoznany przez grę, z jedną kreską.

Kraj rysunków 6–8 nie był częścią warunku. Wszystkie osiem obejrzano przed publikacją.

| Nr | `key_id` | Kraj | Kreski | Rozpoznany | Wiersz w `circle.ndjson` |
|---|---|---|---|---|---|
| 1 | `6669922253930496` | PL | 1 | tak | 154 |
| 2 | `4908864329744384` | PL | 1 | tak | 506 |
| 3 | `5975890972377088` | JP | 1 | tak | 16 |
| 4 | `5208457219145728` | JP | 1 | tak | 493 |
| 5 | `5266005389475840` | US | 1 | tak | 1 |
| 6 | `4551501840121856` | US | 2 | tak | 11 |
| 7 | `4776405101445120` | US | 2 | tak | 168 |
| 8 | `4789990133334016` | GB | 1 | nie | 291 |

Pierwsza kreska rysunku 7 to dwa punkty o tych samych współrzędnych.

## Przygotowanie

Skrypt [`scripts/prepare_lab08_quickdraw.py`](../../../scripts/prepare_lab08_quickdraw.py) ma dwa zadania, uruchamiane z katalogu kursu:

1. Pobiera plik oryginalny z Google Cloud Storage do wskazanego katalogu (najlepiej poza katalogiem kursu) i sprawdza jego rozmiar, sumę MD5 podawaną przez serwer i sumę SHA-256. Plik zostaje tylko wtedy, gdy wszystkie trzy zgadzają się z wartościami z sekcji „Źródło”; inaczej skrypt się zatrzymuje i niczego nie zostawia. Tak sprawdzamy, że plik w wydaniu danych kursu jest nadal tym samym plikiem, który udostępnia zbiór:

   ```
   uv run --locked python scripts/prepare_lab08_quickdraw.py --download ŚCIEŻKA
   ```

2. Sprawdza rozmiar i sumę SHA-256 pliku `circle.ndjson` i zapisuje `examples.ndjson`: 8 wierszy, których `key_id` jest na liście w skrypcie, w kolejności tej listy. Każde uruchomienie daje te same bajty:

   ```
   uv run --locked python scripts/prepare_lab08_quickdraw.py --raw ŚCIEŻKA/circle.ndjson
   ```

Polecenie `uv run --locked python scripts/prepare_lab08_quickdraw.py --help` wypisuje adres, rozmiar i sumy kontrolne pliku oryginalnego.

## Ograniczenia

- Rekord nie identyfikuje osoby. Nie wiadomo, czy jedna osoba narysowała kilka kół, więc rysunków nie można traktować jako wyników różnych osób.
- Nie wiadomo, jak ustalano kraj ani na jakich urządzeniach rysowano. Według `README.md` kraj to miejsce, w którym była osoba grająca („where the player was located”). Nie oznacza więc pochodzenia tej osoby ani jej języka.
- `recognized` to decyzja modelu gry, który mógł się zmieniać w czasie zbierania danych.
- Wersja uproszczona nie zawiera czasu punktów, a rysunki są przesunięte i przeskalowane. Z danych nie da się więc odczytać tempa rysowania, rozmiaru rysunku ani jego położenia na ekranie.
- Rysunki pochodzą z okresu od 23 stycznia do 29 marca 2017 r. `README.md` nie mówi, czy to wszystkie koła narysowane w grze w tym czasie.
