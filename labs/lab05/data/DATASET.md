# Dane Lab05: słownictwo dzieci w wieku od 18 do 36 miesięcy

Liczba słów, które mówią dzieci w wieku od 18 do 36 miesięcy, według formularzy wypełnionych przez rodziców. Formularz to „Słowa i zdania”, część polskiego narzędzia IRMIK (Inwentarze Rozwoju Mowy i Komunikacji). Zawiera listę 670 słów, a rodzic zaznacza na niej słowa, które dziecko mówi. Każdy wiersz tabeli to jeden wypełniony formularz o jednym dziecku. Dane pochodzą z otwartego repozytorium Wordbank, do którego przekazał je Grzegorz Krajewski (Uniwersytet Warszawski) jako zbiór `Polish_Norming`.

## Pliki

| Plik | Opis |
|---|---|
| `children.csv` | Plik używany w notebooku Lab05: jeden wiersz na formularz. Kolumny są rozdzielone przecinkami. Powstał z pliku oryginalnego Wordbank (sekcja „Przygotowanie”). |
| `LICENSE` | Tekst licencji Creative Commons Attribution 4.0 International (CC BY 4.0). |

Rozmiar i suma kontrolna SHA-256 pliku `children.csv` są w pliku [`labs/data-manifest.json`](../../data-manifest.json).

Pliku oryginalnego nie ma w repozytorium. To plik binarny w formacie Parquet z odpowiedzią na każde słowo listy w każdym formularzu, a do pracy z notebookiem wystarczy liczba słów na formularz. Gdzie go pobrać i jak go sprawdzić, opisuje sekcja „Źródło”.

## Źródło

- Repozytorium Wordbank: Frank, M. C., Braginsky, M., Yurovsky, D., i Marchman, V. A. (2017). Wordbank: an open repository for developmental vocabulary data. *Journal of Child Language*, 44(3), 677–694. <https://doi.org/10.1017/S0305000916000209>. Dane bibliograficzne sprawdzone w rejestrze DOI Crossref 24 grudnia 2026 r.
- Zbiór w Wordbank: `Polish_Norming`, formularz „Słowa i zdania” (w Wordbank: język Polish, formularz WS), przekazany przez Grzegorza Krajewskiego (University of Warsaw). Tabela zbiorów Wordbank (<https://wordbank.stanford.edu/contributors.html>, sprawdzone 24 grudnia 2026 r.) podaje dla niego 2586 formularzy i jako publikację do cytowania podręcznik IRMIK.
- Podręcznik IRMIK: Smoczyńska, M., Krajewski, G., Łuniewska, M., Haman, E., Bulkowski, K., i Kochańska, M. (2015). *Inwentarze rozwoju mowy i komunikacji (IRMIK): Słowa i gesty, Słowa i zdania. Podręcznik*. Warszawa: Instytut Badań Edukacyjnych. ISBN 978-83-65115-49-2. Dane bibliograficzne sprawdzone w katalogu Biblioteki Narodowej 24 grudnia 2026 r. Treści podręcznika nie sprawdzaliśmy, bo nie mieliśmy do niego dostępu.

Wordbank prosi o cytowanie publikacji opisujących użyte zbiory i artykułu o repozytorium (cytat z FAQ, <https://wordbank.stanford.edu/faq>): „Please cite publications for the specific datasets you use, as well as our 2017 Journal of Child Language paper on the dataset”.

Plik oryginalny pochodzi ze strony danych Wordbank (<https://langcog.github.io/wordbank-datapage/>, repozytorium `langcog/wordbank-datapage` w serwisie GitHub), z wydania danych v3.5 (commit `66c669c`, 19 grudnia 2026 r.). Zawartość pliku zmieniło ostatnio wydanie v3.4 (commit `0bdd1bd`, 20 października 2026 r.); w wydaniu v3.5 plik się nie zmienił.

| Plik | Adres do pobrania | Rozmiar | SHA-256 |
|---|---|---|---|
| `polish_ws.parquet` | <https://github.com/langcog/wordbank-datapage/raw/66c669c520122d4947093f366d1cef1c0f3949cd/slices/responses/polish_ws.parquet> | 302 370 B | `0408c8efcf1c975873b4a4c177687b84a0d416cf44d52c8fe2d19b46c6bd90cf` |

Plik pobrano 21 grudnia 2026 r. Skrót, którym serwis GitHub oznacza ten plik w wydaniu v3.5 (`13ea5ae`), zgadza się z pobranym plikiem (sprawdzone 24 grudnia 2026 r.).

## Licencja

Licencję podaje Wordbank (sprawdzone 24 grudnia 2026 r.):

- FAQ Wordbank (<https://wordbank.stanford.edu/faq>), cytat: „Unless otherwise stated, Wordbank and its datasets are licensed under a Creative Commons Attribution 4.0 International License, CC BY 4.0”, czyli że Wordbank i jego zbiory są udostępniane na licencji CC BY 4.0, chyba że podano inaczej. Według FAQ zbiory z innymi warunkami (CC BY-NC 4.0) są oznaczone w tabeli zbiorów;
- tabela zbiorów Wordbank (<https://wordbank.stanford.edu/contributors.html>), wiersz zbioru `Polish_Norming` dla formularza WS: licencja „CC-BY”.

Repozytorium `langcog/wordbank-datapage`, z którego pochodzi plik oryginalny, ma w pliku `LICENSE` licencję MIT (sprawdzone 24 grudnia 2026 r.). Ten plik nie wymienia danych osobno; warunki dla zbiorów danych podaje Wordbank w FAQ i w tabeli zbiorów, cytowanych wyżej. Przyjmujemy licencję CC BY 4.0.

CC BY 4.0 pozwala kopiować, rozpowszechniać i zmieniać materiał w dowolnym celu pod warunkiem uznania autorstwa: podania autorów, odesłania do źródła i do licencji oraz zaznaczenia, czy materiał zmieniono. Spełniamy te warunki tak:

- autorzy, źródło i licencja są podane w tym pliku i w opisie danych w notebooku;
- tabela `children.csv` jest zmienionym materiałem: zamiast odpowiedzi na każde słowo zawiera liczbę słów na formularz, ma wybrane kolumny, nowe nazwy wartości i połączone kategorie kolejności urodzenia (sekcja „Przygotowanie”);
- pełny tekst licencji jest w pliku [`LICENSE`](LICENSE). Zgodnie z licencją autorzy udostępniają materiał w stanie, w jakim jest, bez gwarancji (sekcja 5 licencji).

## Kolumny

Każdy wiersz to jeden formularz o jednym dziecku. W pliku jest 2586 wierszy z danymi i pierwszy wiersz z nazwami kolumn (nagłówek). Nazwy kolumn i wartości nadaliśmy sami.

| Kolumna | Znaczenie | Wartości w pliku |
|---|---|---|
| `age` | wiek dziecka w miesiącach w chwili wypełnienia formularza | liczby całkowite od 18 do 36 (19 wartości); w każdym wieku od 103 do 158 dzieci |
| `sex` | płeć dziecka podana w formularzu: `female` — dziewczynka, `male` — chłopiec | `female` (1291 dzieci), `male` (1295) |
| `birth_order` | kolejność urodzenia dziecka: `first` — pierwsze, `second` — drugie, `third_or_later` — trzecie albo dalsze | `first` (1360 dzieci), `second` (874), `third_or_later` (342); puste pole u 10 dzieci |
| `words` | liczba słów z listy 670 słów formularza, które według rodzica dziecko mówi | liczby całkowite od 0 do 670 |

Puste pole w kolumnie `birth_order` oznacza, że w pliku oryginalnym nie ma informacji o kolejności urodzenia. W pozostałych kolumnach nie ma brakujących wartości. Kategoria `third_or_later` łączy dzieci, które były trzecie, czwarte i dalsze, aż do dziewiątego, bo osobno te kategorie byłyby bardzo małe: nawet połączona kategoria `third_or_later` liczy w jednym miesiącu wieku od 8 do 28 dzieci.

Kolejność wierszy to kolejność numerów formularzy w Wordbank. Nie jest uporządkowana według wieku.

## Pomiar

- IRMIK składa się z dwóch formularzy dla rodziców. Według komunikatu prasowego Instytutu Badań Edukacyjnych z 16 stycznia 2016 r. (<https://www.ibe.edu.pl/images/download/dysleksja_i_problemy_z_mowieniem_informacja_prasowa.pdf>), cytat: „IRMIK tworzą dwa kwestionariusze rodzicielskie: Słowa i Gesty SIG oraz Słowa i Zdania SIZ. Pierwszy jest przeznaczony dla dzieci w wieku 8-18 miesięcy, drugi dla dzieci w wieku 18-36 miesięcy. Kwestionariusze, które zawierają listy słów, są wypełniane przez rodziców (głównego opiekuna) dziecka, ewentualnie z pomocą diagnosty (psychologa, pedagoga, logopedy).”
- Wordbank gromadzi dane z takich formularzy w wielu językach (cytat z FAQ): „Wordbank is a site for archiving, sharing, and exploring anonymized MacArthur-Bates Communicative Development Inventory (CDIs) data from the original English form and from CDI adaptations in many languages”, czyli z oryginalnego angielskiego inwentarza CDI i jego wersji w innych językach.
- W pliku oryginalnym każdy formularz ma odpowiedź dla każdego z 670 słów listy (Wordbank oznacza wszystkie pozycje listy jako słowa). Odpowiedź to prawda albo fałsz w kolumnie `produces`: czy dziecko mówi dane słowo według formularza. Kolumna `words` to liczba odpowiedzi „prawda” w formularzu.
- Kolumna `words` mówi, ile słów z tej listy rodzic zaznaczył. Nie jest liczbą wszystkich słów, które dziecko zna albo mówi: lista ma 670 słów, więc wynik 670 oznacza zaznaczenie wszystkich słów listy.

Listy słów nie publikujemy.

## Formularze w zbiorze

W pliku oryginalnym Wordbank oznacza 2297 formularzy jako należące do próby normalizacyjnej (kolumna `is_norming`, wartość prawda), a 289 jako spoza niej (fałsz). Próba normalizacyjna to grupa dzieci, na której podstawie ustala się normy narzędzia, czyli wyniki typowe w danym wieku. Kryterium tego podziału dokumentacja Wordbank nie opisuje, a podręcznika IRMIK nie sprawdzaliśmy (sekcja „Źródło”). Wordbank używa tej kolumny jako filtra „Norming data only” (tylko dane normalizacyjne), domyślnie wyłączonego, w zestawieniach na swojej stronie (<https://wordbank.stanford.edu/norms.html>, sprawdzone 24 grudnia 2026 r.). W `children.csv` są wszystkie 2586 formularze, bez kolumny `is_norming`. Percentyle obliczone z `children.csv` opisują więc te formularze i nie są normami IRMIK.

O swoich zestawieniach percentyli Wordbank pisze (<https://wordbank.stanford.edu/norms.html>), cytat: „These are empirical quantiles of the archive's convenience sample, smoothed over adjacent ages, with age-by-group cells under 10 children hidden — a useful descriptive picture, but not clinical norms”, czyli że są to kwantyle z próby zebranej w archiwum, wygładzone między sąsiednimi miesiącami, przydatne do opisu, ale niebędące normami klinicznymi.

Komunikat prasowy IBE z 16 stycznia 2016 r. (sekcja „Pomiar”) podaje, cytat: „Wszystkie narzędzia testowe cechują się wysokimi parametrami psychometrycznymi i zostały znormalizowane w roku 2014 na reprezentatywnej ogólnopolskiej próbie 3196 dzieci.” Zdanie dotyczy wszystkich narzędzi opisanych w komunikacie. Komunikat nie podaje, ile dzieci objęła próba formularza „Słowa i zdania”, a liczba 3196 nie jest równa ani 2297, ani 2586. Nie wiemy więc, jak formularze w Wordbank mają się do próby normalizacyjnej IRMIK, i nie opisujemy próby w `children.csv` jako reprezentatywnej.

W pliku przekazanym do Wordbank (repozytorium importu danych `langcog/wordbank-import`, commit `af75e8a`, plik `raw_data/Polish_WS/PolishWS_Norming_data.csv`, sprawdzone 24 grudnia 2026 r.) kolumna `child_id`, identyfikator dziecka, ma 2586 różnych wartości, po jednej na formularz. Nie ma więc w nich kolejnych pomiarów, które można przypisać temu samemu dziecku, i można je analizować tylko jako dane przekrojowe. Różne identyfikatory nie dowodzą jednak, że żadne dziecko nie zostało zbadane dwa razy, a dostępna nam dokumentacja tego nie opisuje.

## Przygotowanie

Plik `children.csv` powstał z pliku `polish_ws.parquet` skryptem [`scripts/prepare_lab05_children.py`](../../../scripts/prepare_lab05_children.py). Plik oryginalny ma jeden wiersz na formularz i słowo: 2586 formularzy po 670 słów.

Skrypt:

1. sprawdza sumę kontrolną SHA-256 pliku oryginalnego i przerywa pracę, gdy pliku brakuje albo różni się od opublikowanej wersji;
2. sprawdza, że plik zawiera 2586 formularzy, każdy z dokładnie jedną odpowiedzią dla każdego z 670 słów, że kolumna `produces` zawiera tylko wartości prawda i fałsz oraz że wiek, płeć, kolejność urodzenia i oznaczenie `is_norming` są takie same we wszystkich wierszach formularza;
3. sprawdza, że 2297 formularzy jest oznaczonych jako należące do próby normalizacyjnej, a 289 jako spoza niej;
4. w każdym formularzu liczy odpowiedzi „prawda” w kolumnie `produces`;
5. zapisuje płeć jako `female` albo `male` (w pliku oryginalnym `Female`, `Male`), a kolejność urodzenia jako `first`, `second` albo `third_or_later` (w pliku oryginalnym od `First` do `Ninth`); brak kolejności urodzenia zapisuje jako puste pole;
6. zapisuje kolumny `age`, `sex`, `birth_order` i `words`, w kolejności numerów formularzy.

W `children.csv` nie ma numerów formularzy, odpowiedzi na poszczególne słowa, listy słów, wykształcenia opiekuna ani oznaczenia `is_norming`.

Polecenie, które prowadzący uruchamia w katalogu kursu po pobraniu pliku oryginalnego (ścieżka do pobranego pliku zamiast `ŚCIEŻKA`):

```text
uv run --locked python scripts/prepare_lab05_children.py --data ŚCIEŻKA/polish_ws.parquet
```

Skrypt nadpisuje plik `labs/lab05/data/children.csv`. Ponowne uruchomienie daje identyczny plik.

## Ograniczenia

- Liczba słów pochodzi z raportu rodzica: rodzic zaznacza słowa, które według niego dziecko mówi. Inna osoba, np. opiekun w żłobku, mogłaby zaznaczyć inne słowa.
- Lista ma 670 słów. Formularz nie odróżnia dziecka, które mówi wszystkie słowa listy, od dziecka, które mówi ich znacznie więcej.
- Nie znamy kryterium, które dzieli formularze na 2297 w próbie normalizacyjnej i 289 spoza niej (sekcja „Formularze w zbiorze”). Percentyle z `children.csv` nie są normami IRMIK i nie służą do diagnozy.
- Kategoria `third_or_later` łączy różne sytuacje rodzinne. U 10 dzieci nie ma informacji o kolejności urodzenia.
- Dane można analizować tylko jako przekrojowe: każdy formularz ma inny identyfikator dziecka i dane nie łączą pomiarów tego samego dziecka w różnym wieku. Z tych danych nie da się odczytać, jak zmienia się słownik jednego dziecka.
- Dane nie identyfikują dzieci: zawierają tylko wiek w miesiącach, płeć, kolejność urodzenia i liczbę słów. Wordbank opisuje swoje dane jako zanonimizowane (FAQ, cytat): „All of the data in Wordbank are completely anonymized”.
