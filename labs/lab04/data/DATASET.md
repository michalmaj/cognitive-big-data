# Dane Lab04: oszacowania liczby przedmiotów w słoiku

Oszacowania liczby przedmiotów w szklanym słoiku. Każda osoba widziała jeden słoik i podawała, ile jej zdaniem jest w nim przedmiotów. Słoików było pięć, z różną liczbą przedmiotów: od 54 do 27 852. Badanie przeprowadzili i dane udostępnili A. B. Kao, A. M. Berdahl, A. T. Hartnett, M. J. Lutz, J. B. Bak-Coleman, C. C. Ioannou, X. Giam i I. D. Couzin.

## Pliki

| Plik | Opis |
|---|---|
| `estimates.csv` | Plik używany w notebooku Lab04: jeden wiersz na oszacowanie. Kolumny są rozdzielone przecinkami. Powstał z pięciu plików oryginalnych (sekcja „Przygotowanie”). |
| `raw/rsif20180130_si_003.csv`, `raw/rsif20180130_si_004.csv`, `raw/rsif20180130_si_006.csv`, `raw/rsif20180130_si_007.csv` | Cztery z pięciu plików oryginalnych, bez zmian: oszacowania dla słoików z 54, 139, 5897 i 27 852 przedmiotami. Każdy zawiera jedną kolumnę liczb, bez nagłówka. Wiersze kończy w nich sam znak CR (dawny format komputerów Mac). |
| `raw/rsif20180130_si_002.txt` | Opis plików danych przygotowany przez autorów, po angielsku, bez zmian. |
| `LICENSE` | Tekst licencji Creative Commons Attribution 4.0 International (CC BY 4.0). |

Rozmiary i sumy kontrolne SHA-256 tych plików są w pliku [`labs/data-manifest.json`](../../data-manifest.json).

Piątego pliku oryginalnego, z oszacowaniami dla słoika z 659 przedmiotami, nie ma w repozytorium. Oprócz oszacowań zawiera on wiek, płeć i wykształcenie osób oraz odpowiedzi z dalszej części tamtego badania, które nie są potrzebne w kursie. Gdzie go pobrać i jak go sprawdzić, opisuje sekcja „Źródło”.

## Źródło

- Artykuł opisujący badanie: Kao, A. B., Berdahl, A. M., Hartnett, A. T., Lutz, M. J., Bak-Coleman, J. B., Ioannou, C. C., Giam, X., i Couzin, I. D. (2018). Counteracting estimation bias and social influence to improve the wisdom of crowds. *Journal of the Royal Society Interface*, 15(141), 20180130. <https://doi.org/10.1098/rsif.2018.0130>. Artykuł nie jest w otwartym dostępie.
- Wersja artykułu przed recenzją (preprint), w otwartym dostępie: Kao, A. B., i in. (2018). Counteracting estimation bias and social influence to improve the wisdom of crowds. *bioRxiv*. <https://doi.org/10.1101/288191>. Opisy w tym pliku pochodzą z pierwszej wersji preprintu (`288191v1`), sprawdzonej 23 grudnia 2026 r.
- Repozytorium danych: figshare, kolekcja „Supplementary material from "Counteracting estimation bias and social influence to improve the wisdom of crowds"”, wersja 2. <https://doi.org/10.6084/m9.figshare.c.4064342.v2>. Każdy plik ma w niej osobny rekord.
- Prace Galtona, które przywołują autorzy: klasyczna praca o wspólnych oszacowaniach, Galton, F. (1907). Vox populi. *Nature*, 75(1949), 450–451. <https://doi.org/10.1038/075450a0>, oraz praca, w której według autorów Galton wolał medianę od średniej, Galton, F. (1907). One vote, one value. *Nature*, 75(1948), 414. <https://doi.org/10.1038/075414a0>. Treści obu prac nie sprawdzaliśmy: nie są w otwartym dostępie, a opis poglądu Galtona w notebooku pochodzi z preprintu.

Pliki oryginalne (wszystkie w wersji 2 swoich rekordów):

| Plik w figshare | Słoik (prawdziwa liczba przedmiotów) | Rekord | Adres do pobrania | Rozmiar | SHA-256 |
|---|---|---|---|---|---|
| `rsif20180130_si_002.txt` | opis plików | <https://doi.org/10.6084/m9.figshare.6120671.v2> | <https://ndownloader.figshare.com/files/11094623> | 1294 B | `fd2b159287fb1d46e16cc4f1bf59f5ed76a97841644659b30a26cef62a2e2b79` |
| `rsif20180130_si_003.csv` | 54 | <https://doi.org/10.6084/m9.figshare.6120680.v2> | <https://ndownloader.figshare.com/files/11094632> | 114 B | `ab0bf5cfead93e6114a3e1d0ebbb2402c4a8afb6f9f412e91022b7d0ab2ab12c` |
| `rsif20180130_si_004.csv` | 139 | <https://doi.org/10.6084/m9.figshare.6120674.v2> | <https://ndownloader.figshare.com/files/11094626> | 191 B | `e88c9f6e2c4f518d93c2d5439dbb1c940fcc2b916a19f83c1135923f18d54b3f` |
| `rsif20180130_si_005.csv` | 659 | <https://doi.org/10.6084/m9.figshare.6120683.v2> | <https://ndownloader.figshare.com/files/11094635> | 17 047 B | `8a4cf280ba235939f4dd7fd61420486ba35532b05b64292011a3b0182909dd8d` |
| `rsif20180130_si_006.csv` | 5897 | <https://doi.org/10.6084/m9.figshare.6120665.v2> | <https://ndownloader.figshare.com/files/11094617> | 348 B | `796d987ad7a9719a12b20931e83f9892299bb64271a5538fcf7d7f1ff15b95d2` |
| `rsif20180130_si_007.csv` | 27 852 | <https://doi.org/10.6084/m9.figshare.6120677.v2> | <https://ndownloader.figshare.com/files/11094629> | 309 B | `0688057a3e03324142278c756113a8004eb97f6d04b07d66c651ef1f2c436f4e` |

Pliki pobrano 21 grudnia 2026 r. Sumy kontrolne MD5 podane przez figshare zgadzają się z pobranymi plikami (sprawdzone ponownie 23 grudnia 2026 r.).

## Licencja

Licencję podają metadane rekordów figshare (sprawdzone 23 grudnia 2026 r.):

- interfejs REST serwisu figshare, np. <https://api.figshare.com/v2/articles/6120683>, pole `license` każdego z sześciu rekordów (cytat): `"name": "CC BY 4.0"`, z adresem <https://creativecommons.org/licenses/by/4.0/>;
- rejestr DOI DataCite, np. <https://api.datacite.org/dois/10.6084/m9.figshare.6120683.v2>, pole `rightsList` każdego z sześciu rekordów (cytat): „Creative Commons Attribution 4.0 International”, z adresem <https://creativecommons.org/licenses/by/4.0/legalcode>.

Oba źródła dotyczą wersji 2 każdego z sześciu rekordów wymienionych w sekcji „Źródło”, a więc wszystkich plików, z których korzysta kurs. Artykuł w czasopiśmie nie jest w otwartym dostępie, dlatego go nie kopiujemy, tylko cytujemy razem z preprintem.

CC BY 4.0 pozwala kopiować, rozpowszechniać i zmieniać materiał w dowolnym celu pod warunkiem uznania autorstwa: podania autorów, odesłania do źródła i do licencji oraz zaznaczenia, czy materiał zmieniono. Spełniamy te warunki tak:

- autorzy, źródło i licencja są podane w tym pliku i w opisie danych w notebooku;
- tabela `estimates.csv` jest zmienionym materiałem: pięć plików połączono w jedną tabelę, dodano kolumnę z prawdziwą liczbą przedmiotów, a z pliku słoika z 659 przedmiotami wzięto tylko pierwsze oszacowanie (sekcja „Przygotowanie”); pliki w katalogu `raw/` są niezmienione;
- pełny tekst licencji jest w pliku [`LICENSE`](LICENSE). Zgodnie z licencją autorzy udostępniają materiał w stanie, w jakim jest, bez gwarancji (sekcja 5 licencji).

## Kolumny

Każdy wiersz to oszacowanie jednej osoby. W pliku jest 812 wierszy z danymi i pierwszy wiersz z nazwami kolumn (nagłówek). Nazwy kolumn nadaliśmy sami.

| Kolumna | Znaczenie | Wartości w pliku |
|---|---|---|
| `true_count` | prawdziwa liczba przedmiotów w słoiku, który oceniała osoba | 54 (36 oszacowań), 139 (51), 659 (602), 5897 (69), 27852 (54) |
| `estimate` | oszacowanie osoby: ile jej zdaniem przedmiotów jest w słoiku | liczby całkowite od 32 do 1 200 000 |

W tabeli nie ma brakujących wartości ani kodów specjalnych. Kolejność wierszy: słoiki od najmniejszej do największej liczby przedmiotów, a w obrębie słoika kolejność z pliku autorów. W plikach słoików z 54, 659 i 5897 przedmiotami oszacowania są uporządkowane od najmniejszego do największego, więc kolejność wierszy nie jest kolejnością, w jakiej osoby podawały oszacowania.

## Pomiar

Opis według preprintu (sekcje 2.1 i 2.2):

- Autorzy zbierali oszacowania wśród osób mieszkających w dwóch miejscowościach (cytat): „we recruited members of the community in Princeton, NJ, USA on April 26–28 and May 1, 2012, and in Santa Fe, NM, USA on October 17–20, 2016”, czyli w Princeton (stan New Jersey, USA) w kwietniu i maju 2012 r. i w Santa Fe (stan Nowy Meksyk, USA) w październiku 2016 r.
- Każda osoba widziała jeden słoik (cytat): „Each participant was presented with one jar containing one of the following numbers of objects: 54 (n = 36), 139 (n = 51), 659 (n = 602), 5897 (n = 69), or 27852 (n = 54)”, gdzie n to liczba osób. W innym miejscu autorzy piszą (cytat): „we only showed a single jar to each participant”.
- Za oszacowanie najbliższe prawdy przy każdym słoiku była nagroda pieniężna. Czasu nie ograniczano, a osoby proszono, aby po wykonaniu zadania nie rozmawiały ze sobą (cytat): „No time limit was set, and participants were advised not to communicate with each other after completing the task”.
- Rodzaju przedmiotów preprint nie podaje. Wspomina tylko zdjęcia przedmiotów i słoików (jedno dla trzech mniejszych liczebności, drugie dla dwóch największych), a we wstępie wymienia jako typowe przedmioty w takim zadaniu żelki, gumy do żucia w kulkach i koraliki (ang. *jellybeans, gumballs, or beads*).
- Oszacowania dla słoika z 659 przedmiotami zebrano w Princeton (cytat): „For the experiments run in Princeton (number of objects J = 659)”. Tam po pierwszym oszacowaniu osoba widziała na ekranie rzekomą „średnią” oszacowań innych osób, w rzeczywistości wygenerowaną przez komputer, i mogła podać drugie oszacowanie. Do nagrody liczyło się tylko drugie. `estimates.csv` zawiera tylko pierwsze oszacowanie, podane przed pokazaniem tej informacji.
- Gdzie zebrano oszacowania dla pozostałych czterech słoików, preprint nie podaje.

## Osoby badane

Preprint opisuje osoby badane tylko jako osoby mieszkające w Princeton i Santa Fe (ang. *members of the community*). W pliku słoika z 659 przedmiotami są ich wiek, płeć i wykształcenie, ale nie ma ich w `estimates.csv`. O osobach, które oceniały pozostałe słoiki, dane nie zawierają żadnych informacji. Badanie zatwierdziły komisje etyczne Uniwersytetu Princeton i Santa Fe Institute (preprint, sekcja „Ethics”).

## Przygotowanie

Plik `estimates.csv` powstał z pięciu plików oryginalnych skryptem [`scripts/prepare_lab04_estimates.py`](../../../scripts/prepare_lab04_estimates.py). Opis plików autorów mówi, że prawdziwa liczba przedmiotów jest podana w nazwie pliku (cytat): „The true numerosity corresponding to that file is listed in the filename”, np. `rawData_truth659.csv`. W figshare pliki mają jednak inne nazwy (`rsif20180130_si_003.csv` … `rsif20180130_si_007.csv`), które tej informacji nie zawierają. Prawdziwą liczbę przedmiotów przypisaliśmy więc według liczby oszacowań w pliku: każda z pięciu liczb podanych w preprincie (36, 51, 602, 69 i 54) występuje w dokładnie jednym pliku. Liczbę oszacowań każdego pliku sprawdza skrypt.

Skrypt:

1. sprawdza sumy kontrolne SHA-256 pięciu plików oryginalnych (czterech z katalogu `raw/` i pliku słoika z 659 przedmiotami w lokalnej kopii prowadzącego) i przerywa pracę, gdy któregoś brakuje albo różni się od opublikowanej wersji;
2. czyta każdy plik niezależnie od rodzaju końca wiersza i sprawdza, że każde oszacowanie jest dodatnią liczbą całkowitą;
3. z pliku słoika z 659 przedmiotami bierze tylko kolumnę `GUESS 1`, czyli pierwsze oszacowanie (cytat z opisu autorów): „the initial estimate of the participant, before social information was presented”; sprawdza przy tym nazwy wszystkich kolumn;
4. sprawdza, że w każdym pliku jest tyle oszacowań, ile podaje preprint;
5. zapisuje kolumny `true_count` i `estimate`, słoik po słoiku.

W `estimates.csv` nie ma wieku, płci, wykształcenia, drugich oszacowań, informacji pokazywanej osobom przy słoiku z 659 przedmiotami ani czasów odpowiedzi.

Polecenie, które prowadzący uruchamia w katalogu kursu po pobraniu pliku `rsif20180130_si_005.csv` (ścieżka do pobranego pliku zamiast `ŚCIEŻKA`):

```text
uv run --locked python scripts/prepare_lab04_estimates.py --jar659 ŚCIEŻKA/rsif20180130_si_005.csv
```

Skrypt nadpisuje plik `labs/lab04/data/estimates.csv`. Ponowne uruchomienie daje identyczny plik.

## Wyniki w artykule

Według preprintu (streszczenie) średnia arytmetyczna oszacowań zwykle zawyża prawdziwą liczbę, a mediana ją zaniża (cytat): „We show that the mean tends to overestimate, and the median underestimate, the true value for a wide range of numerosities”. Autorzy wyjaśniają zawyżanie średniej długim prawym ogonem rozkładu oszacowań (cytat): „the arithmetic mean tends to overestimate the true value because the log-normal distribution has a long tail […], which inflates the mean”.

W `estimates.csv` średnia jest większa od prawdziwej liczby w czterech słoikach z pięciu (wszystkich poza słoikiem ze 139 przedmiotami), a mediana — mniejsza w czterech z pięciu (wszystkich poza słoikiem z 54 przedmiotami).

## Ograniczenia

- Pięć słoików, przedmioty nieznanego rodzaju, dwie miejscowości w USA i dwie wersje procedury (przy słoiku z 659 przedmiotami — z drugim oszacowaniem). Przy czterech słoikach oszacowań jest niewiele (od 36 do 69).
- Osoby badane mieszkały w tych miejscowościach i zgłosiły się do konkursu z nagrodą. Poza słoikiem z 659 przedmiotami nie wiadomo o nich nic więcej, a dla czterech słoików nie wiadomo nawet, w której miejscowości ich szukano.
- Osoby proszono, aby nie rozmawiały ze sobą po wykonaniu zadania. Nie wiadomo, czy oszacowania były niezależne, np. czy osoby przychodzące razem nie rozmawiały przed zadaniem.
- Przy słoiku z 659 przedmiotami do nagrody liczyło się drugie oszacowanie, a nie pierwsze, które zawiera `estimates.csv`. Nie wiadomo, czy to zmieniło staranność pierwszego oszacowania.
- Dane nie identyfikują osób: zawierają tylko prawdziwą liczbę przedmiotów i oszacowanie.
