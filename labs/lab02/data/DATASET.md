# Dane Lab02: fałszywe wspomnienia w paradygmacie DRM

Wyniki testu pamięci, w którym 488 młodych dorosłych z Wielkiej Brytanii przypominało sobie słowa z list wyświetlonych na ekranie. Dla każdej osoby tabela podaje, ile słów z list zapisała i ile **przynęt**, czyli niepokazanych słów kluczowych list (każda lista miała jedno takie słowo, z którym kojarzyły się wszystkie jej słowa). Badanie przeprowadzili online M. H. C. Mak, A. O'Hagan, A. J. Horner i M. G. Gaskell. Dane udostępnił Matthew H. C. Mak.

## Pliki

| Plik | Opis |
|---|---|
| `drm.csv` | Plik używany w notebooku Lab02: jeden wiersz na osobę. Kolumny są rozdzielone przecinkami. Powstał z dwóch plików oryginalnych (sekcja „Przygotowanie”). |
| `LICENSE` | Tekst licencji CC0 1.0 Universal (Creative Commons). |

Rozmiar i suma kontrolna SHA-256 pliku `drm.csv` są w pliku [`labs/data-manifest.json`](../../data-manifest.json).

Plików oryginalnych nie ma w repozytorium, bo jeden z nich ma ok. 2,8 MB. Do pracy z notebookiem nie są potrzebne. Gdzie je pobrać i jak je sprawdzić, opisuje sekcja „Źródło”.

## Źródło

- Artykuł opisujący dane: Mak, M. H. C. (2024). Data from “A Registered Report Testing the Effect of Sleep on DRM False Memory: Greater Lure and Veridical Recall but Fewer Intrusions After Sleep”. *Journal of Open Psychology Data*, 12(1), 6. <https://doi.org/10.5334/jopd.98>.
- Repozytorium danych: Open Science Framework (OSF), <https://doi.org/10.17605/OSF.IO/P5JRH> (strona <https://osf.io/p5jrh/>), katalog `2. Recall data`.
- Artykuł z wynikami badania: Mak, M. H. C., O'Hagan, A., Horner, A. J., i Gaskell, M. G. (2023). A registered report testing the effect of sleep on Deese–Roediger–McDermott false memory: greater lure and veridical recall but fewer intrusions after sleep. *Royal Society Open Science*, 10(12), 220595. <https://doi.org/10.1098/rsos.220595>.
- Korekta artykułu: Mak, M. H. C., O'Hagan, A., Horner, A., i Gaskell, G. (2026). Correction to: ‘A registered report testing the effect of sleep on Deese–Roediger–McDermott false memory: greater lure and veridical recall but fewer intrusions after sleep’ (2023) by Mak et al. *Royal Society Open Science*, 13(11), 261477. <https://doi.org/10.1098/rsos.261477>. Korekta zmienia wnioski o wpływie snu na przypominanie przynęt (sekcja „Ograniczenia”). Danych nie zmienia.

Pliki oryginalne, z których powstał `drm.csv`:

| Plik w OSF | Identyfikator OSF | Adres do pobrania | Wersja | Data publikacji | Rozmiar | SHA-256 |
|---|---|---|---|---|---|---|
| `2. Recall data/lure_final.csv` | `9rdn3` | <https://osf.io/download/9rdn3/> | 1 | 25 kwietnia 2024 r. | 345 654 B | `a5687882d05a245e06f62fb1ae4addd48cb34bd0566484fb323b968547070aca` |
| `2. Recall data/studied_final.csv` | `e825h` | <https://osf.io/download/e825h/> | 1 | 25 kwietnia 2024 r. | 2 841 865 B | `878465adbf66cebabe2f8e5430d773335678a9149b2b29155649cdcda26503fe` |

Pliki pobrano 21 grudnia 2026 r. Ich wersje, daty i sumy kontrolne podane przez OSF sprawdzono 22 grudnia 2026 r. Obie sumy kontrolne zgadzają się z pobranymi plikami. Oba pliki mają w OSF tylko jedną wersję.

## Licencja

Licencję podaje artykuł opisujący dane w *Journal of Open Psychology Data*, w sekcji 3 „Dataset description and access” (cytat):

> 3.6 License
>
> CC0.
>
> 3.7 Limits to sharing
>
> There is no limit to sharing.

Tłumaczenie: „3.6 Licencja: CC0. 3.7 Ograniczenia udostępniania: nie ma ograniczeń udostępniania”.

CC0 (Creative Commons Zero) oznacza, że osoba udostępniająca dane zrzeka się praw do nich w najszerszym zakresie, na jaki pozwala prawo. Dane można kopiować, zmieniać i rozpowszechniać bez żadnych warunków, także bez podawania autorstwa. Mimo to podajemy źródło, bo wymaga tego rzetelność naukowa. Artykuł opisujący dane nie podaje wersji licencji. CC0 ma tylko jedną wersję, 1.0, której pełny tekst jest w pliku [`LICENSE`](LICENSE).

**Rozbieżność w metadanych.** Strona danych w OSF nie ma ustawionej licencji: pole licencji w jej metadanych jest puste (sprawdzono 21 i 22 grudnia 2026 r.). Licencję CC0 podaje tylko artykuł opisujący dane. Uznajemy, że obejmuje ona oba pliki oryginalne, bo:

- ta sama sekcja artykułu wskazuje jako repozytorium stronę OSF `p5jrh` (punkt 3.1) i wymienia w tabeli plików `lure_final.csv` oraz `studied_final.csv` (punkt 3.2);
- tytuł strony w OSF odsyła do tego artykułu: „JOPD: Data from "A registered report testing the effect of sleep on DRM false memory: Greater lure and veridical recall but fewer intrusions after sleep"”;
- według artykułu pliki opublikowano w OSF 24 i 25 kwietnia 2024 r. (punkt 3.8), a oba pliki mają w OSF jedną wersję z 25 kwietnia 2024 r., czyli nie zmieniono ich po publikacji.

## Kolumny

Każdy wiersz to jedna osoba badana. W pliku jest 488 wierszy z danymi i pierwszy wiersz z nazwami kolumn (nagłówek). Nazwy kolumn nadaliśmy sami.

| Kolumna | Znaczenie | Wartości w pliku |
|---|---|---|
| `person` | numer osoby, nadany przy przygotowaniu danych. To etykieta, a nie wynik pomiaru. | liczby całkowite od 1 do 488, każda jeden raz |
| `group` | grupa badania: kiedy osoba oglądała listy i kiedy przypominała sobie słowa | `immediate_am` (124 osoby), `immediate_pm` (124), `sleep` (120), `wake` (120) |
| `lures_recalled` | liczba przynęt, które osoba zapisała w teście (z 20 możliwych) | od 0 do 15 |
| `studied_recalled` | liczba słów z list, które osoba zapisała w teście (ze 160 pokazanych) | od 1 do 104 |

Grupy:

- `immediate_am` — test zaraz po obejrzeniu list, rano;
- `immediate_pm` — test zaraz po obejrzeniu list, wieczorem;
- `sleep` — listy wieczorem, test następnego ranka, po ok. 12 godzinach, w czasie których osoba spała;
- `wake` — listy rano, test wieczorem tego samego dnia, po ok. 12 godzinach bez snu.

W danych nie ma brakujących wartości ani wartości specjalnych.

## Pomiar

Opis według *Journal of Open Psychology Data* (sekcje 2.1–2.5):

- Badanie odbyło się online, od 1 grudnia 2022 r. do 2 kwietnia 2023 r. Osoby badane wykonywały je samodzielnie, na laptopie albo komputerze stacjonarnym, w wybranym przez siebie miejscu, bez nadzoru badaczy. Eksperyment przygotowano na platformie Gorilla.
- Każda osoba obejrzała 20 list po 8 angielskich słów, czyli 160 słów. Listy pochodzą z norm opublikowanych przez Stadlera, Roedigera i McDermott (1999, *Memory & Cognition*, 27(3), 494–500, <https://doi.org/10.3758/BF03211543>). Autorzy zmienili w nich dwa słowa, które są mniej znane w Wielkiej Brytanii. Każde słowo było widoczne przez 1 s, z przerwą 0,5 s między słowami. Kolejność list była losowa. Osoby badane wiedziały, że ich pamięć zostanie sprawdzona, ale nie wiedziały, w jaki sposób.
- Słowa kluczowe list (przynęty) nie były pokazywane. Na przykład lista *hot, snow, warm, winter, ice, wet, frigid, chilly* nie zawiera słowa *cold* (zimny).
- Test: 10 minut **swobodnego przypominania** — osoba wpisywała w pole tekstowe wszystkie słowa ze wszystkich list, które pamiętała, w dowolnej kolejności.
- Przed analizą autorzy usunęli powtórzone odpowiedzi i poprawili oczywiste literówki: odpowiedź zamieniano na najbliższe angielskie słowo, jeśli różniła się od niego najwyżej dwiema literami (odległość Levenshteina ≤ 2, np. *cigerette* → *cigarette*). Poprawiano też dodane albo pominięte końcówki fleksyjne (np. liczbę mnogą). Odpowiedzi ze zmienionym słowotwórczo słowem (np. *pollutant* zamiast *pollution*) nie liczono jako przypomnienia. To decyzje badaczy o tym, co liczy się jako zapisanie słowa.

## Osoby badane i dobór próby

Według *Journal of Open Psychology Data* (sekcja 2.4):

1. Ankietę wstępną w serwisie Prolific, w którym badacze płacą osobom badanym za udział w badaniach, wypełniło 2296 osób.
2. Udziałem w badaniu zainteresowanych było 1940 z nich.
3. Kryteria udziału spełniły 904 osoby. Kryteria obejmowały m.in. wiek 18–25 lat, angielski jako pierwszy język (albo jeden z pierwszych), zamieszkanie w Wielkiej Brytanii (według adresu IP), brak znanych zaburzeń psychicznych, rozwojowych i zaburzeń snu, prawidłowy albo skorygowany wzrok, prawidłowy słuch, udział na laptopie albo komputerze stacjonarnym i ponad 96% wcześniejszych udziałów w badaniach w serwisie Prolific uznanych przez badaczy za wykonane poprawnie. Osoby te przydzielono losowo do czterech grup.
4. Obie części badania, oglądanie list i test, ukończyły 534 osoby.
5. Autorzy wykluczyli z analiz 46 osób, według kryteriów ogłoszonych przed badaniem: alkohol między oglądaniem list a testem (11 osób), mniej niż 6 godzin snu albo zła jakość snu w grupie `sleep` (5), drzemka między oglądaniem list a testem w grupie `wake` (11), niezaliczone sprawdzenia uwagi przy oglądaniu list (6) albo w teście (12), pusta odpowiedź w teście (1).

Pliki oryginalne zawierają wyłącznie 488 osób, które pozostały po wykluczeniach. Wszystkie miały od 18 do 25 lat. Osoby badane dostawały wynagrodzenie (9,5 funta za godzinę).

## Przygotowanie

Plik `drm.csv` powstał z plików `lure_final.csv` i `studied_final.csv` skryptem [`scripts/prepare_lab02_drm.py`](../../../scripts/prepare_lab02_drm.py). Pliki oryginalne mają jeden wiersz na każdą osobę i każde słowo: 20 wierszy na osobę w pliku przynęt i 160 w pliku słów z list. W każdym wierszu 1 oznacza, że osoba zapisała dane słowo, a 0 — że go nie zapisała.

Skrypt:

1. sprawdza sumy kontrolne SHA-256 obu plików i przerywa pracę, gdy któregoś pliku brakuje albo różni się od opublikowanej wersji;
2. sprawdza, czy każda osoba ma w obu plikach komplet słów i jedną grupę;
3. dla każdej osoby sumuje jedynki: osobno przynęty (`lures_recalled`) i słowa z list (`studied_recalled`);
4. zamienia nazwy grup z kolumn `Delay` i `Test.Time` na nazwy z kolumny `group`: `control` i `AM` → `immediate_am`, `control` i `PM` → `immediate_pm`, `delay` i `AM` → `sleep`, `delay` i `PM` → `wake`. Ostatnie dwie zamiany wynikają z pliku README autorów w katalogu `2. Recall data`: „delay_AM = Sleep; delay_PM= Wake”;
5. numeruje osoby od 1 w kolejności rosnących identyfikatorów z plików oryginalnych.

W `drm.csv` nie ma identyfikatorów osób badanych z plików oryginalnych ani ich odpowiedzi, czyli słów wpisanych w teście. Nie ma w nim też informacji z innych plików repozytorium, np. danych demograficznych.

Polecenie, które prowadzący uruchamia w katalogu kursu po pobraniu obu plików (ścieżki do pobranych plików zamiast `ŚCIEŻKA`):

```text
uv run --locked python scripts/prepare_lab02_drm.py --lures ŚCIEŻKA/lure_final.csv --studied ŚCIEŻKA/studied_final.csv
```

Skrypt nadpisuje plik `labs/lab02/data/drm.csv`. Ponowne uruchomienie daje identyczny plik.

## Ograniczenia

- Badanie odbyło się online, bez nadzoru. Badacze kontrolowali uwagę osób badanych zadaniami sprawdzającymi i wykluczyli osoby, które ich nie zaliczyły, ale nie wiadomo, jak uważnie pracowała każda z pozostałych osób.
- Dane pokazują, czy osoba **zapisała** przynętę. Nie pokazują, czy była przekonana, że ją widziała. Test swobodnego przypominania nie pytał o pewność odpowiedzi, a część osób mogła zgadywać albo celowo zapisywać skojarzenia.
- O tym, co liczy się jako zapisanie słowa, zdecydowali badacze, poprawiając literówki i końcówki (sekcja „Pomiar”).
- Słowa były angielskie. Polska lista w notebooku jest tłumaczeniem autorów kursu, którego nie sprawdzano w badaniach, i służy tylko do ilustracji.
- Tabela podaje liczby przynęt i słów dla całych osób, a nie dla poszczególnych list.
- Liczba zapisanych słów z list jest niska (większość osób zapisała mniej niż 20 ze 160 słów). Procedura może częściowo wyjaśniać ten wynik: wszystkie słowa przypominano naraz, po 20 listach, a prawie połowa osób — po około 12 godzinach.
- Osobami badanymi byli młodzi dorośli (18–25 lat) z Wielkiej Brytanii, dla których angielski jest pierwszym językiem albo jednym z pierwszych, użytkownicy serwisu Prolific, którzy sami zgłosili się do badania i spełnili jego kryteria. Wyników nie można bez zastrzeżeń uogólniać na inne osoby.
- Wpływ snu: w artykule z 2023 r. autorzy opisali większą liczbę przypomnianych przynęt po nocy snu. W korekcie z 2026 r., po poprawieniu błędu w analizie statystycznej, napisali, że skorygowane analizy nie uzasadniają wniosków o wiarygodnym wpływie snu na przypominanie przynęt. Podtrzymali natomiast wniosek, że sen sprzyja przypominaniu słów z list (lepsze przypominanie po nocy snu niż po dniu bez snu).
- Dane nie identyfikują osób: zawierają tylko numer porządkowy, grupę i dwie liczby.
