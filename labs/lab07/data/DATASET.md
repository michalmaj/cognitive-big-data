# Dane Lab07: ruchy oczu przy czytaniu i przewidywalność słów (Provo Corpus)

Pomiary ruchów oczu osób czytających krótkie teksty po angielsku i przewidywalność każdego słowa tych tekstów, zmierzona testem uzupełniania u innych osób. Dane pochodzą ze zbioru Provo Corpus (Luke i Christianson, 2018), udostępnionego w serwisie OSF. Pliki tego katalogu zawierają tylko liczby i identyfikatory słów, bez tekstów.

## Pliki

| Plik | Opis |
|---|---|
| `words.csv` | Jeden wiersz na słowo tekstu: identyfikator, numer tekstu, pozycja w tekście, długość i przewidywalność słowa. |
| `fixations.csv` | Jeden wiersz na słowo przeczytane przez jedną z 20 osób: numer osoby, identyfikator słowa, pominięcie słowa i czas pierwszej fiksacji. |
| `LICENSE` | Tekst licencji Creative Commons Attribution 4.0 International (CC BY 4.0). |

Kolumny są rozdzielone przecinkami. Rozmiary i sumy kontrolne SHA-256 obu plików CSV są w pliku [`labs/data-manifest.json`](../../data-manifest.json). Oba pliki powstały z plików oryginalnych zbioru skryptem [`scripts/prepare_lab07_provo.py`](../../../scripts/prepare_lab07_provo.py) (sekcja „Przygotowanie”).

Plików oryginalnych nie ma w repozytorium: mają 14,3 MB i 69,7 MB, a do tego zawierają pełne teksty, których nie publikujemy (sekcja „Licencja”). Gdzie je pobrać i jak je sprawdzić, opisuje sekcja „Źródło”.

## Źródło

- Artykuł opisujący zbiór: Luke, S. G., i Christianson, K. (2018). The Provo Corpus: A large eye-tracking corpus with predictability norms. *Behavior Research Methods*, 50(2), 826–833. <https://doi.org/10.3758/s13428-017-0908-4>. Wersja internetowa ukazała się 18 maja 2017 r. Dane bibliograficzne sprawdzone w rejestrze DOI Crossref 28 grudnia 2026 r. Artykuł nie jest w otwartym dostępie. Jego treść opisujemy w tym pliku własnymi słowami.
- Projekt w serwisie OSF: „The Provo Corpus: A Large Eye-Tracking Corpus with Predictability Norms”, <https://osf.io/sjefs/>, założony 26 stycznia 2017 r.

Pliki oryginalne leżą bezpośrednio w magazynie plików tego projektu:

| Plik | Adres do pobrania | Rozmiar | SHA-256 | Ostatnia zmiana w OSF |
|---|---|---|---|---|
| `Provo_Corpus-Predictability_Norms.csv` | <https://osf.io/download/e4a2m/> | 14 301 138 B | `965fb72eab55f51e08fc1b5622638b85b1085976ff513e2a7bee4adbbd4e6489` | 26 stycznia 2017 r. |
| `Provo_Corpus-Eyetracking_Data.csv` | <https://osf.io/download/a32be/> | 69 662 713 B | `38aedcb29bc9171009916eb2bcc2375729f104a2a1005c64a563da94b611b9e7` | 28 marca 2017 r. |

Pliki pobrano 21 grudnia 2026 r. Sumy SHA-256, które podaje dla nich OSF, zgadzają się z pobranymi plikami (sprawdzone 24 grudnia 2026 r.). Pierwszy plik zawiera odpowiedzi z testu uzupełniania (normy przewidywalności), drugi — pomiary ruchów oczu.

## Licencja

Licencję podaje projekt w OSF (sprawdzone 24 grudnia 2026 r.): nazwa licencji to „CC-By Attribution 4.0 International”, a adres jej tekstu — <https://creativecommons.org/licenses/by/4.0/legalcode>. Oba używane pliki leżą w magazynie tego projektu, a projekt nie ma części składowych z inną licencją.

**Teksty.** Opis projektu w OSF nie wymienia źródeł 55 tekstów ani osobnych warunków korzystania z nich. Artykuł podaje tylko rodzaje źródeł (sekcja „Pomiar”), bez informacji o prawach do poszczególnych tekstów. Dlatego nie publikujemy żadnego tekstu ani kolumny, z której dałoby się go odtworzyć: w normach kolumn `Text`, `Word` i `Response`, w danych okulograficznych kolumn `Word`, `Word_Cleaned`, `IA_LABEL` i `ModalResponse`. Publikujemy tylko liczby i identyfikatory. Długość słowa i jego pozycja w tekście nie pozwalają odtworzyć tekstu. Teksty są w plikach oryginalnych w OSF.

CC BY 4.0 pozwala kopiować, rozpowszechniać i zmieniać materiał w dowolnym celu pod warunkiem uznania autorstwa: podania autorów, odesłania do źródła i do licencji oraz zaznaczenia, czy materiał zmieniono. Spełniamy te warunki tak:

- autorstwo, źródło i licencja są podane w tym pliku i w opisie danych w notebooku;
- oba pliki są zmienionym materiałem: zawierają wybrane kolumny pod nowymi nazwami, dane 20 z 84 osób i wartości uzupełnione przez nas (sekcja „Przygotowanie”);
- pełny tekst licencji jest w pliku [`LICENSE`](LICENSE). Zgodnie z licencją materiał jest udostępniony w stanie, w jakim jest, bez gwarancji (sekcja 5 licencji).

## Kolumny

Nazwy kolumn nadano przy przygotowaniu plików. W pliku `words.csv` jest 2688 wierszy z danymi i pierwszy wiersz z nazwami kolumn (nagłówek). Każdy wiersz to jedno słowo jednego tekstu.

| Kolumna | Znaczenie | Kolumna w źródle | Wartości w pliku |
|---|---|---|---|
| `word_id` | identyfikator słowa | `Word_Unique_ID` | 2688 różnych; 2676 w postaci `QID` i liczba, np. `QID4`, a 12 w postaci `Q` i liczba, od `Q2684` do `Q2696` (bez `Q2687`), tak jak w źródle |
| `text_id` | numer tekstu | `Text_ID` | liczby całkowite od 1 do 55 |
| `word_number` | pozycja słowa w tekście | `Word_Number` | liczby całkowite od 2 do 62 |
| `word_length` | długość słowa | `Word_Length` | liczby całkowite od 1 do 15 |
| `cloze` | przewidywalność słowa: proporcja odpowiedzi w teście uzupełniania zgodnych ze słowem | `OrthographicMatch` | od 0 do 1, z dokładnością do czterech miejsc po przecinku; 467 słów ma co najmniej 0,5 |

Numery pozycji zaczynają się od 2, bo pierwszego słowa tekstu nie ma w tabeli: test uzupełniania nie obejmował pierwszego słowa, więc nie ma ono w źródle identyfikatora ani przewidywalności. W tabeli nie ma brakujących wartości.

**Długość słowa.** Dla 2658 słów długość jest wartością ze źródła (`Word_Length` w danych okulograficznych). Dla 30 słów, którym źródło jej nie podaje, odtwarzamy ją przy przygotowaniu plików (sekcja „Przygotowanie”, krok 3). Artykuł opisuje `Word_Length` jako długość słowa w literach, ale nie podaje, jak ją obliczono. Z porównania kolumn plików źródłowych wynika reguła: `Word_Length` to liczba znaków słowa z kolumny `Word` danych okulograficznych po usunięciu pięciu znaków: kropki (`.`), przecinka (`,`), cudzysłowu (`"`), średnika (`;`) i dwukropka (`:`). Apostrofy, łączniki, ukośniki i cyfry są liczone. Reguła daje wartość ze źródła we wszystkich 223 356 wierszach danych okulograficznych, które mają długość, czyli dla wszystkich 2658 słów. W tych wierszach kolumna `Word_Cleaned` zawiera właśnie słowo bez tych pięciu znaków, zapisane małymi literami. To reguła odczytana z danych, a nie definicja z artykułu (sekcja „Rozbieżności między artykułem a plikami”). Dla 2593 z 2658 słów ze źródła długość jest po prostu liczbą liter.

W pliku `fixations.csv` jest 54 860 wierszy z danymi i nagłówek. Każdy wiersz to jedno słowo przeczytane przez jedną osobę, czyli jedno zdarzenie czytania. Każda z 20 osób ma 2743 wiersze, w kolejności z pliku źródłowego.

| Kolumna | Znaczenie | Kolumna w źródle | Wartości w pliku |
|---|---|---|---|
| `participant` | numer osoby czytającej | `Participant_ID` (`Sub01` → 1) | liczby całkowite od 1 do 20 |
| `word_id` | identyfikator przeczytanego słowa, ten sam co w `words.csv` | `Word_Unique_ID` | 2685 różnych, każdy w 20 wierszach; puste pole w 1160 wierszach |
| `skipped` | pominięcie słowa: 1 — pominięte, 0 — niepominięte | `IA_SKIP` | 0 albo 1; 1 w 22 051 wierszach |
| `first_fixation_ms` | czas pierwszej fiksacji na słowie w milisekundach | `IA_FIRST_FIXATION_DURATION` | liczby całkowite od 81 do 796; puste pole w 15 752 wierszach |

Puste pole w kolumnie `word_id` oznacza czytanie, któremu nie da się przypisać słowa z `words.csv` (sekcja „Przygotowanie”). Puste pole w kolumnie `first_fixation_ms` oznacza, że w danych nie ma żadnej fiksacji na tym słowie (sekcja „Pomiar”). Trzy słowa z `words.csv` (`QID2694`, `QID2745` i `QID2746`) nie występują w `fixations.csv`.

## Pomiar

Fakty z artykułu o zbiorze (Luke i Christianson, 2018), opisane własnymi słowami.

**Osoby czytające.** Ruchy oczu zarejestrowano u 84 osób z Brigham Young University (Stany Zjednoczone), dla których amerykański angielski był językiem ojczystym, o prawidłowej albo skorygowanej ostrości wzroku. Za udział dostawały punkty zaliczeniowe w ramach puli osób badanych wydziału psychologii. Nikt z nich nie brał udziału w teście uzupełniania. Artykuł nie podaje wieku ani płci tych osób.

**Aparatura.** Okulograf SR Research EyeLink 1000 Plus z częstotliwością próbkowania 1000 Hz. Osoby siedziały 60 cm od monitora, z głową opartą o podpórkę pod brodę i czoło. Patrzyły obojgiem oczu, ale rejestrowano ruchy prawego oka.

**Procedura.** Osoby wiedziały, że będą czytać krótkie teksty na ekranie, a ich ruchy oczu będą rejestrowane. Czytały te same 55 tekstów co w teście uzupełniania, każda w innej, losowej kolejności. Tekst pojawiał się po ustabilizowaniu się wzroku na znaczniku w miejscu jego pierwszego znaku, a po przeczytaniu osoba naciskała przycisk. Według artykułu jedynym zadaniem było czytanie ze zrozumieniem.

**Teksty.** 55 krótkich fragmentów z wiadomości w internecie, czasopism popularnonaukowych i literatury z domeny publicznej.

**Test uzupełniania.** Test wypełniało przez internet 478 osób z tej samej uczelni, także za punkty zaliczeniowe. Odpowiedzi 8 osób odrzucono (angielski nie był ich językiem ojczystym albo nie dokończyły testu), więc w normach są odpowiedzi 470 osób: 267 kobiet i 203 mężczyzn w wieku od 18 do 50 lat (średnio 21). Każda osoba dostała losowo pięć tekstów. Przy każdym pytaniu widziała coraz dłuższy początek tekstu, najpierw samo pierwsze słowo, i wpisywała słowo, które według niej będzie następne. Dlatego odpowiedzi dotyczą wszystkich słów oprócz pierwszego w każdym tekście. Każde słowo dostało od 19 do 43 odpowiedzi, średnio 40. W odpowiedziach poprawiono pisownię, a z odpowiedzi złożonych z kilku słów albo z formy ściągniętej zakodowano pierwsze słowo. Przewidywalność (`OrthographicMatch`) to proporcja odpowiedzi, które po zamianie wszystkich liter na małe są identyczne ze słowem z tekstu.

**Miary ruchów oczu.** Miary obliczono programem SR Research Data Viewer dla obszarów słów. Obszar słowa obejmuje jego litery i połowę odstępu wokół niego, w poziomie i w pionie. Definicje według artykułu:

- pominięcie (`IA_SKIP` = 1): przy pierwszym przejściu przez tekst nie było fiksacji na słowie;
- czas pierwszej fiksacji: czas trwania pierwszej fiksacji na obszarze słowa w milisekundach. Definicja nie ogranicza tej fiksacji do pierwszego przejścia przez tekst.

W pełnym zbiorze (84 osoby) wiersze bez czasu pierwszej fiksacji mają zawsze liczbę fiksacji 0. Wiersze z pominięciem i z czasem pierwszej fiksacji mają zawsze `IA_FIRST_FIX_PROGRESSIVE` = 0, czyli pierwsza fiksacja na słowie nastąpiła dopiero po fiksacji na dalszym słowie, po powrocie wzroku. Wiersze bez pominięcia mają zawsze czas pierwszej fiksacji. W `fixations.csv` 6106 pominiętych czytań słów z `words.csv` ma czas pierwszej fiksacji.

**Czyszczenie.** Przed udostępnieniem danych usunięto fiksacje krótsze niż 80 ms i dłuższe niż 800 ms, czyli ok. 4% danych, a innych wartości odstających nie usuwano. W `fixations.csv` czasy pierwszej fiksacji leżą między 81 a 796 ms, a w pełnym zbiorze — między 81 a 799 ms. Udziału ok. 4% nie da się sprawdzić, bo usuniętych fiksacji nie ma w plikach.

**Dopasowanie pomiarów do tekstu.** Artykuł zaznacza, że przez literówki i błędy podziału tekstu numeracja obszarów słów może się nie zgadzać z numeracją słów. W plikach są takie niezgodności (sekcja „Przygotowanie”).

**Czego artykuł nie podaje.** Artykuł nie opisuje kalibracji okulografu, nie podaje wieku ani płci osób czytających i nie wymienia pytań kontrolnych sprawdzających rozumienie tekstów. Nie opisuje też, jak usunięcie fiksacji wpłynęło na inne miary, np. na pominięcie i na to, która fiksacja jest pierwsza. Brak tych informacji w artykule nie oznacza, że danej procedury nie było: np. brak wzmianki o pytaniach kontrolnych nie dowodzi, że ich nie zadawano. Tych luk nie uzupełniamy przypuszczeniami.

## Rozbieżności między artykułem a plikami

Artykuł podaje, że teksty mają łącznie 2689 słów o długości od 1 do 15 liter, średnio 4,76, a długość słowa (`Word_Length`) opisuje jako liczbę liter. W plikach:

- normy mają 2688 różnych identyfikatorów słów;
- dane okulograficzne mają 2685 różnych identyfikatorów, a każda osoba ma w nich 2743 wiersze i 2740 różnych pozycji (numer tekstu i numer słowa);
- średnia długość słowa w danych okulograficznych wynosi 4,73 dla pozycji, którym dane przypisują długość (82 pozycje jej nie mają);
- `Word_Length` liczy też apostrofy, łączniki, ukośniki i cyfry (ma je 65 z 2658 słów z długością), a z interpunkcji pomija tylko pięć znaków (sekcja „Kolumny”).

Artykuł nie wyjaśnia tych różnic, a my nie przypisujemy im żadnej przyczyny. Wszystkie analizy w Lab07 korzystają z wartości z plików.

## Przygotowanie

Skrypt [`scripts/prepare_lab07_provo.py`](../../../scripts/prepare_lab07_provo.py) sprawdza sumy SHA-256 obu plików oryginalnych i zatrzymuje się, jeśli któregoś brakuje albo jest inny niż opublikowany. Normy są zapisane w kodowaniu Mac Roman i tak je czyta. Potem:

1. Pozycję każdego słowa (numer tekstu i numer słowa) bierze z norm, w których każdy identyfikator ma jedną pozycję.
2. Usuwa identyfikator z wierszy danych okulograficznych, w których identyfikator wskazuje inną pozycję niż w normach. W plikach źródłowych dotyczy to jednego identyfikatora: `QID2687` w danych okulograficznych oznacza zarówno trzecie słowo tekstu 18, jak i trzecie słowo tekstu 55, a w normach należy do tekstu 18 (tę samą pozycję ma tam też `QID929`). Wiersze z tekstu 55 tracą identyfikator, żeby nie dopisać temu słowu przewidywalności innego słowa.
3. Długość i przewidywalność słowa bierze z danych okulograficznych (kolumny `Word_Length` i `OrthographicMatch`, jednakowe we wszystkich wierszach słowa). Sprawdza przy tym, że reguła z sekcji „Kolumny” daje `Word_Length` dla każdego słowa, które ma tę wartość, i zatrzymuje się, jeśli tak nie jest. Dane okulograficzne nie podają długości ani przewidywalności dla 30 słów: 27 słów z pustymi polami i 3 słów, których w tych danych nie ma. Dla tych 30 słów:
   - długość odtwarzamy tą samą regułą. Dla 27 słów stosujemy ją do kolumny `Word` danych okulograficznych, a dla 3 słów, których w tych danych nie ma, do słowa z norm. Słowa z norm nie używamy dla pozostałych 27, bo artykuł opisuje je jako zapisane m.in. bez form ściągniętych, a w plikach słowa z apostrofem mają w normach mniej znaków niż w tekście: reguła zastosowana do słów z norm daje wartość ze źródła tylko dla 2608 z 2658 słów. W trzech słowach spoza danych okulograficznych słowo z norm zgadza się ze słowem w tekście zapisanym w pliku norm, jeśli pominąć pięć znaków reguły;
   - w jednym z tych słów (`QID1305`) oba pliki mają zapis `0.9`, a tekst w pliku norm i etykieta obszaru słowa w danych okulograficznych — `90%`. Reguła zastosowana do zapisu `0.9` daje długość 2. Nie wiadomo, czy w źródle liczono by znak `%`, bo nie ma go w żadnym słowie, które ma długość w źródle. Dlatego 2 to wynik reguły dla zapisu w plikach, a nie sprawdzona długość słowa wyświetlonego osobom czytającym;
   - przewidywalność obliczamy z norm tak, jak definiuje ją artykuł: suma liczb odpowiedzi zgodnych ze słowem bez rozróżniania wielkości liter, podzielona przez liczbę wszystkich odpowiedzi na to słowo. Ta sama odpowiedź bywa w normach zapisana w kilku wierszach. Sumujemy je, bo tak jest liczona miara w źródle: w 279 z 293 słów, które mają taką miarę i takie wiersze, miara ze źródła jest równa tej sumie. Dla słów, które mają miarę ze źródła, to samo obliczenie daje prawie te same wartości: korelacja 0,9999, największa różnica 0,05. Wśród 30 słów 23 mają przewidywalność 0, a największa wynosi 0,1905. Trzy słowa zapisane w normach z kropką mają przewidywalność 0 bez względu na kropkę: żadna odpowiedź nie jest równa słowu ani z kropką, ani bez niej.

   Przewidywalność jest zaokrąglona do czterech miejsc po przecinku i musi leżeć między 0 a 1.
4. Zostawia wiersze osób `Sub01`–`Sub20`, w kolejności z pliku okulograficznego. Liczba osób wynika z limitu 1 MB dla plików przechowywanych w repozytorium kursu: 20 to największa wielokrotność 10, przy której `fixations.csv` się w nim mieści (przy 30 osobach plik miałby 1 253 595 B). `IA_SKIP` zapisuje jako `skipped`, a `IA_FIRST_FIXATION_DURATION` jako `first_fixation_ms`, z pustym polem tam, gdzie w źródle brakuje wartości.

W pliku `fixations.csv` każda osoba ma 58 wierszy bez identyfikatora: 55 pierwszych słów tekstów, 2 słowa bez identyfikatora w źródle (w tekstach 36 i 55) i 1 wiersz z identyfikatorem usuniętym w kroku 2.

Skrypt nie kopiuje żadnej kolumny z tekstem i sprawdza, że w wynikach są tylko kolumny z tabel w sekcji „Kolumny”, a identyfikatory mają postać `QID` albo `Q` i liczba. Każde uruchomienie daje te same bajty. Polecenie, uruchamiane z katalogu kursu, po pobraniu obu plików oryginalnych do osobnego katalogu:

```
uv run --locked python scripts/prepare_lab07_provo.py --norms ŚCIEŻKA/Provo_Corpus-Predictability_Norms.csv --eyetracking ŚCIEŻKA/Provo_Corpus-Eyetracking_Data.csv
```

Polecenie `uv run --locked python scripts/prepare_lab07_provo.py --help` wypisuje adresy, rozmiary i sumy kontrolne plików oryginalnych.

## Ograniczenia

- Przewidywalność zmierzono u innych osób niż ruchy oczu. Opisuje ona, jak przewidywalne było słowo dla osób z testu uzupełniania, a nie dla osoby, która je czytała.
- Dane są po usunięciu fiksacji krótszych niż 80 ms i dłuższych niż 800 ms. Wiersz bez czasu pierwszej fiksacji nie musi więc oznaczać, że podczas badania wzrok ani razu nie zatrzymał się na słowie.
- Pliki zawierają dane 20 z 84 osób. Dla pozostałych osób wyniki byłyby nieco inne.
- W źródle są niezgodności przy dopasowaniu pomiarów do słów tekstu (sekcja „Przygotowanie”). Długość 30 słów odtwarzamy regułą odczytaną z danych, a ich przewidywalność obliczamy z norm, więc te wartości nie pochodzą ze źródła.
- Bez tekstów nie da się sprawdzić, jakie to słowa, ani dodać ich innych cech, np. częstości w języku.
