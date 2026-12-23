# Dane Lab03: rotacja umysłowa

Wyniki zadania rotacji umysłowej, w którym 54 osoby studiujące psychologię decydowały, czy dwie figury zbudowane z sześcianów, obrócone względem siebie, są takie same. Każdy wiersz tabeli to jedna próba: jedna para figur pokazana jednej osobie i jej odpowiedź. Badanie przeprowadzili i dane udostępnili Giorgio Ganis i Rogier A. Kievit. Z tego samego źródła pochodzą dwa obrazy z parami figur, pokazane w demonstracji na początku notebooka.

## Pliki

| Plik | Opis |
|---|---|
| `rotation.csv` | Plik używany w notebooku Lab03: jeden wiersz na próbę. Kolumny są rozdzielone przecinkami. Powstał z archiwum oryginalnych plików autorów (sekcja „Przygotowanie”). |
| `figure_pair_1.jpg` | Obraz z parą tych samych figur, kąt obrotu 100°. Plik oryginalny autorów, bez zmian (sekcja „Obrazy”). |
| `figure_pair_2.jpg` | Obraz z parą lustrzaną, kąt obrotu 100°. Plik oryginalny autorów, bez zmian. |
| `LICENSE` | Tekst licencji Creative Commons Attribution 4.0 International (CC BY 4.0). |

Rozmiary i sumy kontrolne SHA-256 tych plików są w pliku [`labs/data-manifest.json`](../../data-manifest.json).

Archiwów oryginalnych nie ma w repozytorium, bo mają ok. 1,7 MB i ok. 30 MB. Do pracy z notebookiem nie są potrzebne. Gdzie je pobrać i jak je sprawdzić, opisuje sekcja „Źródło”.

## Źródło

- Artykuł opisujący badanie i dane: Ganis, G., i Kievit, R. A. (2015). A New Set of Three-Dimensional Shapes for Investigating Mental Rotation Processes: Validation Data and Stimulus Set. *Journal of Open Psychology Data*, 3(1), e3. <https://doi.org/10.5334/jopd.ai>.
- Repozytorium danych i obrazów: figshare, Ganis, G., i Kievit, R. (2016). A new set of three-dimensional shapes for investigating mental rotation processes: validation data and stimulus set. Wersja 13. <https://doi.org/10.6084/m9.figshare.1045385.v13>.
- Praca, od której pochodzi zadanie: Shepard, R. N., i Metzler, J. (1971). Mental rotation of three-dimensional objects. *Science*, 171(3972), 701–703. <https://doi.org/10.1126/science.171.3972.701>.

Autorzy proszą w opisie rekordu figshare (cytat): „Please cite this paper whenever reusing the stimuli or data”, czyli o cytowanie artykułu przy każdym wykorzystaniu bodźców albo danych.

Pliki oryginalne, z których powstały pliki Lab03 (oba z rekordu figshare w wersji 13):

| Plik w figshare | Identyfikator pliku | Adres do pobrania | Rozmiar | SHA-256 |
|---|---|---|---|---|
| `Behavioural_data.zip` | 3702010 | <https://ndownloader.figshare.com/files/3702010> | 1 747 699 B | `3b56dde3defc36d54c85b671f83ade2f7ded685b326be973583ad115bb994e03` |
| `All stimuli as jpg .zip` | 3191717 | <https://ndownloader.figshare.com/files/3191717> | 30 364 670 B | `bd64561ec9c9cc57b69780554c825f2b734e105c0fa37f96f0556bb4bfd691b4` |

Rekord zawiera dwa pliki o nazwie `Behavioural_data.zip`. Użyliśmy nowszego (identyfikator 3702010). Starszy (1878093) zawiera te same dane prób, ale bez pliku z opisem danych. Pliki pobrano 21 grudnia 2026 r. Sumy kontrolne MD5 podane przez figshare zgadzają się z pobranymi plikami.

## Licencja

Licencję podają metadane rekordu figshare (sprawdzone 22 grudnia 2026 r.):

- interfejs OAI-PMH serwisu figshare (<https://api.figshare.com/v2/oai?verb=GetRecord&metadataPrefix=oai_dc&identifier=oai:figshare.com:article/1045385>), rekord `10.6084/m9.figshare.1045385.v13` (cytat): `<dc:rights>CC BY 4.0</dc:rights>`;
- rejestr DOI DataCite (<https://api.datacite.org/dois/10.6084/m9.figshare.1045385.v13>), pole `rightsList` (cytat): „Creative Commons Attribution 4.0 International”, z adresem <https://creativecommons.org/licenses/by/4.0/legalcode>.

Oba źródła dotyczą rekordu 1045385 w wersji 13, a z tej wersji pochodzą oba użyte pliki: archiwum z danymi (identyfikator 3702010) i archiwum z obrazami (3191717), wymienione w sekcji „Źródło”. Licencja jest przypisana do całego rekordu, czyli do wszystkich jego plików, a opis obrazów w rekordzie (`README_stimuli.txt`) nie podaje innych warunków. Artykuł w *Journal of Open Psychology Data* nie podaje licencji danych, tylko ich położenie (rekord figshare) i informację (cytat): „Both the stimuli (N=384) and the raw behavioural data (N=54) are made freely available to the community for further use and analysis”, czyli że bodźce i surowe dane behawioralne udostępniono do dalszego wykorzystania i analiz.

**Rozbieżność w metadanych.** Interfejs REST serwisu figshare (<https://api.figshare.com/v2/articles/1045385>) zwraca dla tego rekordu puste pole licencji (sprawdzone 21 i 22 grudnia 2026 r.). Licencję CC BY 4.0 podają natomiast metadane OAI-PMH tego samego serwisu i rejestr DataCite, a puste pole w interfejsie REST nie wskazuje innej licencji. Przyjmujemy licencję CC BY 4.0.

**Strona rekordu.** Strony rekordu w serwisie figshare (<https://figshare.com/articles/dataset/A_new_set_of_three_dimensional_stimuli_for_investigating_mental_rotation_processes/1045385/13>) nie udało się otworzyć: przy próbach automatycznego pobrania 21 i 22 grudnia 2026 r. serwer odpowiadał błędem HTTP 403 (odmowa dostępu). Licencję odczytano więc nie ze strony, tylko z metadanych wymienionych wyżej.

CC BY 4.0 pozwala kopiować, rozpowszechniać i zmieniać materiał w dowolnym celu pod warunkiem uznania autorstwa: podania autorów, odesłania do źródła i do licencji oraz zaznaczenia, czy materiał zmieniono. Spełniamy te warunki tak:

- autorzy, źródło i licencja są podane w tym pliku, w opisie danych w notebooku i pod obrazami w notebooku;
- tabela `rotation.csv` jest zmienionym materiałem: inny format, wybrane kolumny i nowe nazwy kolumn (sekcja „Przygotowanie”); obrazy są niezmienione;
- pełny tekst licencji jest w pliku [`LICENSE`](LICENSE). Zgodnie z licencją autorzy udostępniają materiał w stanie, w jakim jest, bez gwarancji (sekcja 5 licencji).

## Kolumny

Każdy wiersz to jedna próba. W pliku są 5184 wiersze z danymi (54 osoby po 96 prób) i pierwszy wiersz z nazwami kolumn (nagłówek). Nazwy kolumn nadaliśmy sami.

| Kolumna | Znaczenie | Wartości w pliku |
|---|---|---|
| `participant` | numer osoby badanej, z nazwy pliku autorów (`sub1.xlsx` … `sub54.xlsx`). To etykieta, a nie wynik pomiaru. | liczby całkowite od 1 do 54, każda w 96 wierszach |
| `trial` | numer próby w sesji danej osoby, w kolejności wykonania | od 1 do 96 |
| `pair_type` | rodzaj pary: `same` — para tych samych figur, `mirror` — para lustrzana | `same` (2592 próby), `mirror` (2592) |
| `angle` | kąt obrotu prawej figury względem lewej, w stopniach | 0, 50, 100, 150 (po 1296 prób) |
| `rt_ms` | czas reakcji w milisekundach: od pokazania pary figur do naciśnięcia klawisza | liczby całkowite od 18 do 7466; puste pole w 91 próbach |
| `correct` | czy odpowiedź była poprawna: 1 — tak, 0 — nie (także brak odpowiedzi) | 1 (4602 próby), 0 (582) |

Puste pola w kolumnie `rt_ms` mają dwie przyczyny:

- w 90 próbach osoba nie odpowiedziała w limicie 7500 ms. Autorzy zapisali w nich zamiast czasu i klawisza `N/A` i opisali je tak (cytat z pliku opisu danych): „Failures to respond within the time limit are coded as N/A and are considered incorrect responses”, czyli brak odpowiedzi w limicie czasu oznaczono jako N/A i uznano za odpowiedź błędną;
- w 1 próbie (osoba 2, próba 18) plik autorów zawiera naciśnięty klawisz (odpowiedź błędną), ale zamiast czasu `N/A`. Przyczyny nie znamy.

Wszystkie 91 prób z pustym polem `rt_ms` mają w kolumnie `correct` wartość 0. W pozostałych kolumnach nie ma brakujących wartości.

W parach lustrzanych kąt jest umowny. Prawej figury nie da się w nich nałożyć na lewą obrotem wokół osi pionowej, więc autorzy przypisali parze lustrzanej kąt pary tych samych figur, z której ją utworzyli (artykuł, sekcja o bodźcach).

## Pomiar

Opis według artykułu (sekcje „Materials” i „Procedure”):

- Zestaw liczy 384 obrazy. Każdy obraz pokazuje na czarnym tle dwie figury z białych sześcianów: po lewej figurę w pozycji wyjściowej, po prawej figurę obróconą wokół osi pionowej o 0°, 50°, 100° albo 150°. W parach tych samych figur prawa figura to lewa po obrocie. W parach lustrzanych (autorzy nazywają je też parami różnych figur, ang. *different*) prawa figura jest częściowo lustrzanym odbiciem: autorzy tworzyli ją z pary tych samych figur, często odwracając jedno z końcowych ramion, tak aby żaden obrót wokół osi pionowej nie nakładał jej na lewą.
- W badaniu użyto 96 obrazów: 12 z 48 figur wyjściowych, każda przy czterech kątach, w parze tych samych figur i w parze lustrzanej.
- Każda osoba była badana sama, w odległości ok. 60 cm od ekranu komputera. Po pisemnej instrukcji, przykładzie i powtórzeniu instrukcji własnymi słowami wykonała 12 prób treningowych z obrazami, których nie użyto w badaniu, z informacją zwrotną o poprawności odpowiedzi.
- Potem wykonała 96 prób w dwóch blokach po 48. W każdym bloku każdy kąt występował tak samo często, a połowę prób stanowiły pary tych samych figur. Autorzy piszą, że kolejność prób była losowa, z tym że nie więcej niż trzy pary tego samego rodzaju następowały po sobie.
- Każda próba zaczynała się od pustego ekranu na 250 ms. Potem pojawiał się obraz i pozostawał na ekranie do odpowiedzi, najdłużej 7500 ms. Osoba naciskała ręką dominującą klawisz „b”, gdy uznała figury za takie same, albo „n”, gdy uznała je za różne. Instrukcja prosiła o odpowiedź jak najszybszą, bez utraty dokładności.

Kolejność 96 prób jest w plikach autorów taka sama u wszystkich 54 osób. Każde połączenie kąta i rodzaju pary występuje po 6 razy w próbach 1–48 i po 6 razy w próbach 49–96. Jak powstała wspólna kolejność, artykuł nie podaje.

## Osoby badane

Według artykułu (sekcja „Participants”): 54 osoby, 31 kobiet, średni wiek 22,3 roku (odchylenie standardowe 4 lata), wszystkie praworęczne, bez zaburzeń neurologicznych i psychiatrycznych, z prawidłowym albo skorygowanym wzrokiem. W innym miejscu artykuł opisuje je jako osoby studiujące psychologię (ang. *psychology students*). Za udział otrzymały 10 dolarów albo zaliczenie części zajęć (ang. *class credit*). Badanie zatwierdziła komisja etyczna Wydziału Sztuk i Nauk Uniwersytetu Harvarda.

Dane demograficzne (wiek i płeć każdej osoby) są w archiwum autorów w osobnym pliku, ale nie ma ich w `rotation.csv`.

## Przygotowanie

Plik `rotation.csv` powstał z archiwum `Behavioural_data.zip` skryptem [`scripts/prepare_lab03_rotation.py`](../../../scripts/prepare_lab03_rotation.py). Archiwum zawiera 54 skoroszyty Excel `sub1.xlsx` … `sub54.xlsx`, po jednym na osobę. Każdy ma jeden arkusz: trzy wiersze informacji technicznych programu PsyScope, wiersz nazw kolumn (`Trial`, `Condition`, `Time`, `response`, `correct`, `angle`, `correct/incorrect`), 96 wierszy prób, a pod nimi i obok nich obliczenia autorów (średnie, odchylenia standardowe i liczby błędów).

Skrypt:

1. sprawdza sumę kontrolną SHA-256 archiwum i przerywa pracę, gdy pliku brakuje albo różni się od opublikowanej wersji;
2. w każdym skoroszycie znajduje wiersz nazw kolumn i bierze 96 wierszy prób pod nim (kolumny A–G); sprawdza, że pod próbami w kolumnach A–F nie ma już innych wartości;
3. wyznacza rodzaj pary z nazwy pliku obrazu w kolumnie `Condition`: nazwa zaczynająca się od `R` oznacza parę lustrzaną (`mirror`), pozostałe — parę tych samych figur (`same`);
4. sprawdza zgodność danych: kąt z kolumny `angle` jest taki sam jak w nazwie pliku obrazu, oczekiwany klawisz to „b” dla par tych samych figur i „n” dla par lustrzanych, a kolumna `correct/incorrect` jest równa 1 dokładnie wtedy, gdy naciśnięty klawisz jest klawiszem oczekiwanym;
5. zapisuje czas z kolumny `Time` jako liczbę całkowitą, a `N/A` jako puste pole;
6. zapisuje kolumny `participant`, `trial`, `pair_type`, `angle`, `rt_ms` i `correct`, w kolejności osób i prób.

**Rozbieżność w opisie danych autorów.** Plik opisu danych w archiwum podaje (cytat): „Column D: Correct (desired) response; Column E: Actual response”, czyli że kolumna D zawiera odpowiedź oczekiwaną, a kolumna E — odpowiedź osoby. Nazwy kolumn w skoroszytach i same dane wskazują odwrotnie: kolumna D (`response`) zawiera `[N/A]` przy braku odpowiedzi, a kolumna E (`correct`) zawiera zawsze „b” dla par tych samych figur i „n” dla par lustrzanych. Skrypt opiera się na zawartości kolumn, a nie na opisie, i sprawdza ją w punkcie 4.

W `rotation.csv` nie ma nazw plików obrazów, naciśniętych klawiszy, obliczeń autorów z arkuszy ani danych demograficznych.

Skrypt czyta skoroszyty Excel pakietem openpyxl, którego nie ma w środowisku kursu, bo studenci go nie potrzebują. Polecenie, które prowadzący uruchamia w katalogu kursu po pobraniu archiwum (ścieżka do pobranego pliku zamiast `ŚCIEŻKA`):

```text
uv run --locked --with openpyxl==3.1.5 python scripts/prepare_lab03_rotation.py --data ŚCIEŻKA/Behavioural_data.zip
```

Skrypt nadpisuje plik `labs/lab03/data/rotation.csv`. Ponowne uruchomienie daje identyczny plik.

## Obrazy

Pliki `figure_pair_1.jpg` i `figure_pair_2.jpg` to niezmienione pliki `1_100.jpg` i `1_100_R.jpg` z archiwum `All stimuli as jpg .zip` (katalog `All stimuli as jpg ` ze spacją na końcu nazwy). Zmieniliśmy tylko ich nazwy, aby nazwa pliku nie zdradzała odpowiedzi w demonstracji. Oba obrazy pokazują figurę nr 1 zestawu (ciąg sześcianów `2_3_3_2_A` w tabeli 2 artykułu) przy kącie 100°: `1_100.jpg` w parze tych samych figur, a `1_100_R.jpg` w parze lustrzanej. Figura nr 1 należy do 12 figur użytych w badaniu (tabela 2 artykułu wyróżnia je pogrubieniem); w plikach prób te obrazy mają nazwy `2_3_3_2_0Y100.pct` i `R2_3_3_2_0Y100.pct`.

| Plik w kursie | Plik w archiwum | Rozmiar | SHA-256 |
|---|---|---|---|
| `figure_pair_1.jpg` | `1_100.jpg` | 75 249 B | `d6ddfc838a954a30040202eba8b3f9924c885bff85d13bd6b67e8a7a94d63d38` |
| `figure_pair_2.jpg` | `1_100_R.jpg` | 70 487 B | `609b9746539dc3e4d2bb85f9337952eff6b3d75339deeb295767dd17e4bf462e` |

## Wyniki w artykule

Notebook porównuje wyniki obliczone z `rotation.csv` z wynikami autorów. Według artykułu (sekcja „Quality control”):

- wyniki dla czterech kątów podano razem dla obu rodzajów par (cytat): „Figure 2 and Table 1 show the average response times (RTs) and error rates for the four angles of rotation (with data from same and different trials collapsed)”;
- średnie czasy reakcji w tabeli 1 artykułu wynoszą 1801, 2415, 3026 i 3191 ms dla kątów 0°, 50°, 100° i 150°;
- do analiz weszły tylko poprawne odpowiedzi, bez czasów odbiegających od średniej (cytat): „Only correct trials went into the analyses and trials were removed from the analyses for each participant if they were not within plus or minus two standard deviations of the mean, calculated for each level of rotation and trial type separately (less than 2%)”;
- kształt wzrostu autorzy opisują tak (cytat): „This increase is largely linear, but there is a flattening out of the RTs at the largest angle of rotation (150 degrees), which explains the presence of a quadratic component”, czyli wzrost jest w dużej mierze liniowy, ale przy kącie 150° czasy rosną słabiej.

## Ograniczenia

- Osobami badanymi były 54 praworęczne osoby studiujące psychologię, które wzięły udział w badaniu za 10 dolarów albo zaliczenie części zajęć. Wyników nie można bez zastrzeżeń uogólniać na inne osoby.
- Użyto 12 figur, czterech kątów i obrotów tylko wokół osi pionowej.
- Kolejność prób była taka sama u wszystkich osób, więc ewentualnego wpływu kolejności nie da się oddzielić od wpływu kąta i rodzaju pary.
- Limit czasu wynosił 7500 ms. Najwolniejszych decyzji nie znamy: próby bez odpowiedzi w limicie mają puste pole czasu i są zapisane jako błędne. Najwięcej takich prób (39 z 90) było przy kącie 150°.
- W parach lustrzanych kąt jest umowny (sekcja „Kolumny”). Według artykułu w parach lustrzanych figur 29 i 48, które też użyto w badaniu, prawą figurę można nałożyć na lewą obrotem wokół innej osi niż pionowa. Odpowiedź „różne” jest w nich zapisana jako poprawna. Dotyczy to 8 z 48 par lustrzanych u każdej osoby (2 figury, 4 kąty).
- 6 prób ma czas krótszy niż 200 ms (od 18 do 145 ms). Wszystkie są zapisane jako błędne. Autorzy ich nie opisują.
- Autorzy w swoich analizach uwzględnili tylko poprawne odpowiedzi i usunęli czasy odbiegające od średniej danej osoby (osobno dla każdego kąta i rodzaju pary) o więcej niż dwa odchylenia standardowe. `rotation.csv` zawiera wszystkie próby, bez usuwania, więc średnie obliczone z niego różnią się od średnich w artykule.
- Dane nie identyfikują osób: zawierają tylko numer osoby, numer próby i wyniki prób.
