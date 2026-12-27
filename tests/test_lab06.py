"""Facts of Lab06, computed independently from the data file.

The data file, labs/lab06/data/words.csv, is not in the repository: the
notebook downloads the spreadsheet and makes it on the student's computer.
The tests of facts run only where it has been made (by running the notebook),
and are skipped elsewhere, e.g. in CI; the tests of the data preparation
section run everywhere.

Numbers stated in the text match the data and what the code prints; every
correlation is computed both from its definition, written out below without
pandas, and by pandas; the groups of words are the ones the text describes;
the plots have the points, lines, styles and axes the text describes; the
expected results of the tasks follow from the data, and the tolerances
accept a correlation rounded to two decimal places but reject the mistakes
the hints name.
"""

import math
import re
from itertools import combinations

import pandas as pd
import pytest

from lab06_tools import words_data
from notebook_tools import LAB06, LABS, cell_by_id, checks_in, executed, printed_text, read

DATA = LABS / "lab06" / "data" / "words.csv"
SCALES = ["valence", "arousal", "dominance", "origin", "significance", "concreteness", "imageability", "age_of_acquisition"]


def polish(number, decimals):
    return f"{number:.{decimals}f}".replace(".", ",").replace("-", "−")


def pearson(x, y):
    """The definition of the correlation coefficient, written out without pandas."""
    x, y = list(x), list(y)
    mean_x, mean_y = sum(x) / len(x), sum(y) / len(y)
    products = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y))
    squares_x = sum((a - mean_x) ** 2 for a in x)
    squares_y = sum((b - mean_y) ** 2 for b in y)
    return products / math.sqrt(squares_x * squares_y)


def mean(values):
    values = list(values)
    return sum(values) / len(values)


@pytest.fixture(scope="module")
def table():
    if not DATA.exists():
        pytest.skip("labs/lab06/data/words.csv is made by the Lab06 notebook; it is not in the repository")
    data = words_data()
    assert (DATA.stat().st_size, data.sha256(DATA)) == (data.WORDS_BYTES, data.WORDS_SHA256), "words.csv differs from the table the notebook makes"
    return pd.read_csv(DATA)


@pytest.fixture(scope="module")
def columns(table):
    """Each column as a plain list of numbers."""
    return {name: list(table[name]) for name in SCALES}


@pytest.fixture(scope="module")
def r(columns):
    """Correlations of all pairs of scales, from the definition; both orders."""
    values = {}
    for first, second in combinations(SCALES, 2):
        values[first, second] = values[second, first] = pearson(columns[first], columns[second])
    return values


@pytest.fixture(scope="module")
def emotionality(columns):
    return [abs(value - 5) for value in columns["valence"]]


@pytest.fixture(scope="module")
def groups(columns):
    """Positions of the words in the three groups of valence, chosen without pandas."""
    valence = columns["valence"]
    return {
        "negative": [i for i, value in enumerate(valence) if value < 3],
        "neutral": [i for i, value in enumerate(valence) if 4 < value < 6],
        "positive": [i for i, value in enumerate(valence) if value > 7],
    }


@pytest.fixture(scope="module")
def notebook():
    return executed(LAB06)


def text(notebook, cell_id):
    return cell_by_id(notebook, cell_id).source


def printed_numbers(notebook, cell_id):
    return [[float(number) for number in line.split()] for line in printed_text(notebook, cell_id).splitlines()]


def drawn(cell_id, namespace):
    """Run a plotting cell without showing the plot; return the figure."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.close("all")
    exec(text(read(LAB06), cell_id).replace("plt.show()", ""), {"plt": plt, "pd": pd, **namespace})
    return plt.gcf()


def scatter_plot(cell_id, table):
    """Points, lines (x data, y data, style, label), legend, limits and axis labels of a scatter plot cell."""
    import matplotlib.pyplot as plt

    axes = drawn(cell_id, {"words": table}).axes[0]
    points = axes.collections[0].get_offsets()
    plot = {
        "x": list(points[:, 0]),
        "y": list(points[:, 1]),
        "size": list(axes.collections[0].get_sizes()),
        "lines": [(list(line.get_xdata()), list(line.get_ydata()), line.get_linestyle(), line.get_label()) for line in axes.get_lines()],
        "legend": [entry.get_text() for entry in axes.get_legend().get_texts()],
        "limits": (axes.get_xlim(), axes.get_ylim()),
        "labels": (axes.get_xlabel(), axes.get_ylabel()),
    }
    plt.close("all")
    return plot


def test_lab06_data_description_matches_the_data(table, columns, notebook):
    description = text(notebook, "data-description")
    assert list(table.columns) == ["word_pl", "word_en", *SCALES]
    assert f"Tabela ma {len(table)} wierszy i {len(table.columns)} kolumn." in description
    assert table["word_pl"].is_unique and f"| {table['word_pl'].nunique()} różnych słów i wyrażeń |" in description
    rows = {line.split("|")[1].strip(): line for line in description.splitlines() if line.startswith("| `")}
    assert list(rows) == [f"`{name}`" for name in table.columns]
    for name in SCALES:
        unit = " lat" if name == "age_of_acquisition" else ""
        assert rows[f"`{name}`"].endswith(f"| od {polish(min(columns[name]), 2)} do {polish(max(columns[name]), 2)}{unit} |"), name
    for name in SCALES[:-1]:
        assert "| 1 — " in rows[f"`{name}`"] and "| 9 — " in rows[f"`{name}`"]
    assert "| 3 lata | 18 lat |" in rows["`age_of_acquisition`"]
    assert min(min(columns[name]) for name in SCALES[:-1]) >= 1 and max(max(columns[name]) for name in SCALES[:-1]) <= 9
    assert 3 <= min(columns["age_of_acquisition"]) and max(columns["age_of_acquisition"]) <= 18
    assert "| 1 — konkretne | 9 — abstrakcyjne |" in rows["`concreteness`"] and "| 1 — trudno | 9 — łatwo |" in rows["`imageability`"]
    assert table.notna().all().all() and "W tabeli nie ma brakujących wartości." in description
    assert "na zewnątrz" in set(table["word_pl"]) and "np. „na zewnątrz”" in description
    assert all(f"{value:.2f}" == f"{round(value, 2):.2f}" and abs(value - round(value, 2)) < 1e-9 for name in SCALES for value in columns[name])
    assert "zaokrąglone do dwóch miejsc po przecinku" in description
    assert "Lista obejmuje prawie 5 tysięcy słów" in description and len(table) < 5000


def test_lab06_data_preparation_comes_before_the_data_is_read():
    notebook = read(LAB06)
    ids = [cell.id for cell in notebook.cells]
    order = ["data-description", "data-preparation", "data-preparation-code", "part-a", "read-data", "read-data-code"]
    assert [ids.index(cell_id) for cell_id in order] == sorted(ids.index(cell_id) for cell_id in order)
    assert ids.index("data-preparation-code") == ids.index("data-preparation") + 1
    cell = cell_by_id(notebook, "data-preparation-code")
    assert cell.metadata.get("jupyter", {}).get("source_hidden") is True
    comment, *code = cell.source.splitlines()
    assert comment.startswith("# Kod techniczny:") and "Wystarczy uruchomić tę komórkę" in comment
    assert code == ["from words_data import prepare_data", "", "prepare_data()"]
    assert "[Przygotowanie danych](#cell-id=data-preparation)" in text(notebook, "read-data")


def megabytes(size):
    return "ok. " + f"{size / 1_000_000:.1f}".replace(".", ",") + " MB"


def test_lab06_data_preparation_says_what_happens_and_what_to_do():
    """What the student needs before agreeing to the download, and what to do when it fails."""
    data = words_data()
    notebook = read(LAB06)
    preparation = text(notebook, "data-preparation")
    assert preparation.startswith("## Przygotowanie danych\n\nMateriały kursu pobrane w Lab00 nie zawierają danych do tego laboratorium.")
    assert "Zbiór ANPW_R, którego autorem jest Kamil K. Imbir" in preparation
    assert f"([strona arkusza]({data.SHEET_PAGE}))" in preparation and "repozytorium Figshare" in preparation
    assert f"Arkusz ma {megabytes(data.SHEET_BYTES)}, a tabela `words.csv` {megabytes(data.WORDS_BYTES)}." in preparation
    assert "Połączenie z internetem jest potrzebne tylko raz" in preparation and "komórka zapyta o pobranie ponownie" in preparation
    assert "zapisane na twoim komputerze, w katalogu `labs/lab06/data`" in preparation
    assert "niczego nie pobiera. Laboratorium działa wtedy bez internetu." in preparation
    assert "Wpisz w nim `tak` i naciśnij Enter" in preparation and "Po innej odpowiedzi nic nie zostanie pobrane" in preparation
    assert "Jeśli uruchomisz cały notebook naraz, zatrzyma się na tym pytaniu" in preparation
    assert "**sumę kontrolną**" in preparation
    assert "Nie udostępniaj ich dalej" in preparation and "`data/DATASET.md`" in preparation
    assert "Komórka wyświetli komunikat z opisem przeszkody i z tym, co zrobić dalej." in preparation
    assert "Jeśli to nie pomoże albo komunikat odsyła do przeglądarki, pobierz arkusz w przeglądarce." in preparation
    assert "Najczęściej" not in preparation, "the text does not guess which problem is the most common"
    assert f"Kliknij adres <{data.SHEET_URL}>" in preparation and "przeciągnij do niego pobrany plik" in preparation
    assert f"otwórz [stronę arkusza]({data.SHEET_PAGE}) i kliknij na niej Download" in preparation
    assert "Nazwy pliku nie trzeba zmieniać" in preparation and "`words_data.py`" in preparation
    description = text(notebook, "data-description")
    assert "Materiały kursu nie zawierają kopii zbioru" in description and "Kamil K. Imbir" in description
    assert "CC BY" not in description, "the notebook does not state a licence for the data"


def test_lab06_question_in_the_cell_matches_the_text(tmp_path, capsys):
    """The question that the preparation cell asks is the one the text tells students to answer."""
    data = words_data()
    asked = []
    with pytest.raises(data.DataNotReady):
        data.prepare_data(tmp_path, ask=lambda question: asked.append(question) or "nie")
    assert asked == ["Czy pobrać arkusz teraz? Wpisz „tak” i naciśnij Enter:"]
    assert megabytes(data.SHEET_BYTES) in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


def test_lab06_vocabulary_notice_comes_before_the_data_is_shown():
    notebook = read(LAB06)
    ids = [cell.id for cell in notebook.cells]
    notice = (
        "Lista obejmuje prawie 5 tysięcy słów języka polskiego, także dotyczących trudnych tematów, takich jak choroba, "
        "przemoc, śmierć czy seksualność. Słowa w przykładach wybraliśmy spośród tych, które nie dotyczą trudnych tematów."
    )
    assert notice in text(notebook, "data-description")
    assert ids.index("data-description") < ids.index("read-data-code")
    code = "\n".join(cell.source for cell in notebook.cells if cell.cell_type == "code")
    for extreme in ["sort_values", "nlargest", "nsmallest", "idxmax", "idxmin", ".max()", ".min()", "head(", "tail("]:
        assert extreme not in code, "no listing of the most extreme words"
    assert set(re.findall(r'words\["word_pl"\] == "([^"]+)"', code)) == {"łyżka", "nadzieja"}


def test_lab06_table_and_example_words_match_the_data(table, notebook):
    shown_table = cell_by_id(notebook, "read-data-code").outputs[0]["data"]["text/html"]
    assert f"{len(table)} rows × {len(table.columns)} columns" in shown_table
    description = text(notebook, "table-description")
    assert f"`{len(table)} rows × {len(table.columns)} columns`" in description
    assert (table["word_pl"].iloc[0], table["word_pl"].iloc[-1]) == ("aborcja", "żywy")
    assert "od słowa „aborcja” do słowa „żywy”" in description

    words = table.set_index("word_pl")
    spoon, hope = words.loc["łyżka"], words.loc["nadzieja"]
    for cell_id, row in [("spoon-code", spoon), ("hope-code", hope)]:
        shown = cell_by_id(notebook, cell_id).outputs[0]["data"]["text/plain"]
        assert f"{row['concreteness']:.2f}" in shown and f"{row['imageability']:.2f}" in shown
    answer = text(notebook, "scale-direction-answer")
    assert (
        f"„Łyżka” ma `concreteness` {polish(spoon['concreteness'], 2)}, czyli blisko początku skali, "
        f"i `imageability` {polish(spoon['imageability'], 2)}, a „nadzieja” — {polish(hope['concreteness'], 2)} i {polish(hope['imageability'], 2)}."
    ) in answer
    assert spoon["concreteness"] < 2 < 7 < hope["concreteness"] and spoon["imageability"] > hope["imageability"]
    assert abs(spoon["valence"] - 5) < 1 and abs(hope["valence"] - 5) < 2.5, "example words are not extreme"


def test_lab06_scatter_plots_show_the_columns_and_lines_the_text_describes(table, columns):
    plots = {
        "valence-dominance-plot-code": ("valence", "dominance"),
        "negative-correlation-code": ("concreteness", "imageability"),
        "valence-arousal-code": ("valence", "arousal"),
        "near-zero-correlation-code": ("valence", "origin"),
    }
    names = {"valence": "Walencja", "dominance": "Dominacja", "concreteness": "Konkretność", "imageability": "Wyobrażalność", "arousal": "Pobudzenie", "origin": "Pochodzenie"}
    for cell_id, (x, y) in plots.items():
        plot = scatter_plot(cell_id, table)
        assert plot["x"] == columns[x] and plot["y"] == columns[y] and set(plot["size"]) == {4}
        assert plot["limits"] == ((1, 9), (1, 9))
        assert plot["labels"][0].startswith(names[x]) and plot["labels"][1].startswith(names[y])
        assert plot["legend"] == [line[3] for line in plot["lines"]]
        if cell_id in ("valence-dominance-plot-code", "negative-correlation-code"):
            vertical, horizontal = plot["lines"]
            assert vertical[0] == pytest.approx([mean(columns[x])] * 2) and vertical[2] == "--"
            assert horizontal[1] == pytest.approx([mean(columns[y])] * 2) and horizontal[2] == ":"
        else:
            (middle,) = plot["lines"]
            assert middle[0] == [5, 5] and middle[2] == "--" and middle[3] == "środek skali walencji (5)"


def quadrants(x, y):
    """Points in the two quadrants of a positive relation and in the other two."""
    mean_x, mean_y = mean(x), mean(y)
    same = sum((a - mean_x) * (b - mean_y) > 0 for a, b in zip(x, y))
    opposite = sum((a - mean_x) * (b - mean_y) < 0 for a, b in zip(x, y))
    return same, opposite


def test_lab06_correlations_in_part_a_match_the_data(table, columns, r, notebook):
    pairs = [
        ("corr-code", "valence", "dominance"),
        ("negative-correlation-r-code", "concreteness", "imageability"),
        ("valence-arousal-r-code", "valence", "arousal"),
    ]
    for cell_id, first, second in pairs:
        (printed,) = printed_numbers(notebook, cell_id)[0]
        assert printed == pytest.approx(r[first, second], abs=1e-12)
        assert printed == pytest.approx(table[first].corr(table[second]), abs=1e-12)
    assert "Pojawi się liczba bliska 0,693." in text(notebook, "corr-method-intro") and polish(r["valence", "dominance"], 3) == "0,693"
    assert "Korelacja walencji z dominacją wynosi ok. 0,69." in text(notebook, "corr-interpretation")
    assert polish(r["concreteness", "imageability"], 3) == "−0,800" and "liczba bliska −0,800" in text(notebook, "negative-correlation-reading")
    interpretation = text(notebook, "negative-correlation-interpretation")
    assert "Korelacja wynosi ok. −0,80." in interpretation and "0,80, jest większa niż 0,69" in interpretation
    assert polish(r["valence", "arousal"], 3) == "−0,464" and "liczba bliska −0,464" in text(notebook, "valence-arousal-reading")
    assert "Korelacja wynosi ok. −0,46." in text(notebook, "valence-arousal-correlation")

    same, opposite = quadrants(columns["valence"], columns["dominance"])
    assert same > 2.5 * opposite, "the text says clearly more points lie in the quadrants of a positive relation"
    same, opposite = quadrants(columns["concreteness"], columns["imageability"])
    assert opposite > 0.8 * len(table), "the text says most points lie in the quadrants of a negative relation"


def test_lab06_groups_of_valence_match_the_data(table, columns, groups, notebook):
    sizes = {name: len(positions) for name, positions in groups.items()}
    assert sizes == {"negative": 404, "neutral": 2588, "positive": 218}
    by_distance = [i for i, value in enumerate(columns["valence"]) if abs(value - 5) < 1]
    assert by_distance == groups["neutral"], "distance less than 1 from 5 means valence above 4 and below 6"
    assert printed_text(notebook, "valence-groups-code") == "(404, 10) (2588, 10) (218, 10)\n"
    assert "Pojawi się `(404, 10) (2588, 10) (218, 10)`." in text(notebook, "valence-groups")
    assert "słów bliskich środka jest 2588, a wyraźnie pozytywnych tylko 218" in text(notebook, "group-arousal-intro")

    arousal = {name: mean(columns["arousal"][i] for i in positions) for name, positions in groups.items()}
    (printed,) = printed_numbers(notebook, "group-arousal-code")
    assert printed == pytest.approx([arousal["negative"], arousal["neutral"], arousal["positive"]], abs=1e-12)
    stated = [polish(arousal[name], 2) for name in ["negative", "neutral", "positive"]]
    assert stated == ["5,53", "3,71", "4,48"]
    assert "Pojawią się liczby bliskie 5,53, 3,71 i 4,48." in text(notebook, "group-arousal-intro")
    interpretation = text(notebook, "group-arousal-interpretation")
    assert "ok. 5,53, słowa bliskie środka — ok. 3,71, a wyraźnie pozytywne — ok. 4,48" in interpretation
    assert arousal["negative"] > arousal["positive"] > arousal["neutral"]


def test_lab06_shapes_described_in_the_text(columns):
    """U of valence and arousal with a higher negative arm; arc of valence and origin."""
    valence, arousal, origin = columns["valence"], columns["arousal"], columns["origin"]
    left = [i for i, value in enumerate(valence) if value < 5]
    right = [i for i, value in enumerate(valence) if value > 5]
    assert pearson([valence[i] for i in left], [arousal[i] for i in left]) < -0.5
    assert pearson([valence[i] for i in right], [arousal[i] for i in right]) > 0.3
    assert pearson([valence[i] for i in left], [origin[i] for i in left]) > 0.2
    assert pearson([valence[i] for i in right], [origin[i] for i in right]) < -0.2


def test_lab06_emotionality_and_near_zero_correlation(table, columns, emotionality, groups, r, notebook):
    emotionality_arousal = pearson(emotionality, columns["arousal"])
    (printed,) = printed_numbers(notebook, "emotionality-code")[0]
    assert printed == pytest.approx(emotionality_arousal, abs=1e-12)
    assert printed == pytest.approx((table["valence"] - 5).abs().corr(table["arousal"]), abs=1e-12)
    assert polish(emotionality_arousal, 3) == "0,591" and "Pojawi się liczba bliska 0,591." in text(notebook, "transformed-correlation")
    assert (abs(2 - 5), abs(8 - 5), abs(5 - 5)) == (3, 3, 0) and "Słowo z walencją 2 ma emocjonalność 3, tak samo jak słowo z walencją 8" in text(notebook, "transformed-correlation")
    interpretation = text(notebook, "transformed-correlation-interpretation")
    assert "Korelacja emocjonalności z pobudzeniem wynosi ok. 0,59" in interpretation and "(5,53 wobec 4,48)" in interpretation

    printed_r, printed_means = printed_numbers(notebook, "near-zero-r-code")
    assert printed_r == [pytest.approx(r["valence", "origin"], abs=1e-12)]
    origin = {name: mean(columns["origin"][i] for i in positions) for name, positions in groups.items()}
    assert printed_means == pytest.approx([origin["negative"], origin["neutral"], origin["positive"]], abs=1e-12)
    assert [polish(origin[name], 2) for name in ["negative", "neutral", "positive"]] == ["4,88", "5,77", "4,44"]
    assert polish(r["valence", "origin"], 3) == "0,079"
    assert "Pojawi się liczba bliska 0,079, a w drugim wierszu liczby bliskie 4,88, 5,77 i 4,44." in text(notebook, "near-zero-reading")
    interpretation = text(notebook, "near-zero-interpretation")
    assert "Korelacja wynosi ok. 0,08" in interpretation and "(ok. 4,88 i 4,44) niż słowa bliskie środka (ok. 5,77)" in interpretation
    assert origin["neutral"] > max(origin["negative"], origin["positive"])


def test_lab06_correlation_matrix_reading(table, r, notebook):
    shown = cell_by_id(notebook, "correlation-matrix-code").outputs[0]["data"]["text/html"]
    for name in SCALES:
        assert shown.count(f">{name}<") == 2, "every scale names one row and one column"
    rounded = {pair: round(value, 2) for pair, value in r.items()}
    for value in set(rounded.values()):
        assert f">{value:.2f}<" in shown
    assert table.corr(numeric_only=True).shape == (8, 8) and len(list(combinations(SCALES, 2))) == 28
    assert "Osiem skal tworzy 28 różnych par." in text(notebook, "correlation-matrix")
    strongest = max(r, key=lambda pair: abs(r[pair]))
    assert set(strongest) == {"concreteness", "imageability"} and rounded[strongest] == -0.80
    reading = text(notebook, "correlation-matrix-reading")
    assert "najsilniejsza korelacja poza przekątną to −0,80 dla `concreteness` i `imageability`" in reading
    assert rounded["origin", "imageability"] == 0.02 and "korelacja `origin` z `imageability` wynosi 0,02" in reading
    assert rounded["valence", "origin"] == 0.08 and "`valence` i `origin` mają korelację 0,08" in reading
    assert rounded["valence", "arousal"] == -0.46 and "W wierszu `valence` i kolumnie `arousal` stoi −0,46" in reading
    with_significance = {name: r["significance", name] for name in SCALES if name != "significance"}
    assert max(with_significance, key=lambda name: abs(with_significance[name])) == "concreteness"
    assert rounded["significance", "concreteness"] == 0.68 and "Z wagą najsilniej koreluje konkretność: 0,68." in reading


def test_lab06_summary_matches_the_data(table, columns, emotionality, r, notebook):
    summary = text(notebook, "summary")
    assert polish(pearson(emotionality, columns["arousal"]), 2) == "0,59" and "z pobudzeniem wynosi ok. 0,59" in summary
    assert polish(r["valence", "arousal"], 2) == "−0,46" and "(ok. −0,46)" in summary
    assert f"dla {len(table)} słów" in summary
    assert "Korelacja 0,59 nie pokazuje" in text(notebook, "correlation-not-causation")


def test_lab06_checks_are_for_tasks_b1_b2_and_b3():
    notebook = read(LAB06)
    checks = checks_in(notebook)
    assert [arguments["task"] for arguments in checks.values()] == ["B1", "B2", "B3"]
    for arguments in checks.values():
        assert text(notebook, arguments["value"].replace("_", "-")) == f"{arguments['value']} = None"
        assert arguments["hint"] and arguments["tolerance"] == 0.005
    assert "zadań B1, B2 i B3" in text(notebook, "check-function-intro")
    assert "tutaj 0,005. Przyjmie więc też korelację zaokrągloną do dwóch miejsc po przecinku." in text(notebook, "part-b")


def test_lab06_expected_results_follow_from_the_tasks(columns, emotionality, r):
    notebook = read(LAB06)
    checks = {arguments["task"]: arguments for arguments in checks_in(notebook).values()}

    def accepted(check, value):
        return abs(value - check["expected"]) <= check["tolerance"]

    concreteness, imageability = columns["concreteness"], columns["imageability"]
    results = {
        "B1": r["imageability", "age_of_acquisition"],
        "B2": pearson([10 - value for value in concreteness], imageability),
        "B3": pearson(emotionality, columns["origin"]),
    }
    for task, result in results.items():
        check = checks[task]
        assert abs(check["expected"] - result) < 0.0001, task
        assert accepted(check, round(result, 2)), f"{task}: a result rounded to two decimal places is accepted"

    b1 = checks["B1"]
    for mistake in [-results["B1"], r["concreteness", "age_of_acquisition"], r["imageability", "concreteness"], r["valence", "age_of_acquisition"]]:
        assert not accepted(b1, mistake), mistake

    b2 = checks["B2"]
    assert pearson([9 - value for value in concreteness], imageability) == pytest.approx(results["B2"]), "9 - x gives the same correlation"
    for mistake in [r["concreteness", "imageability"], pearson([value - 10 for value in concreteness], imageability)]:
        assert not accepted(b2, mistake), mistake
        assert polish(mistake, 2) == "−0,80", "the hint names the result close to -0,80"

    b3 = checks["B3"]
    for mistake in [r["valence", "origin"], pearson(emotionality, columns["arousal"])]:
        assert not accepted(b3, mistake), mistake
    assert polish(r["valence", "origin"], 2) == "0,08", "the hint names the result close to 0,08"


def test_lab06_task_answers_match_the_data(columns, emotionality, r):
    notebook = read(LAB06)
    assert polish(r["imageability", "age_of_acquisition"], 2) == "−0,51"
    assert "Korelacja wynosi ok. −0,51." in text(notebook, "imageability-age-question")
    reversed_r = pearson([10 - value for value in columns["concreteness"]], columns["imageability"])
    answer = text(notebook, "reversed-scale-question")
    assert polish(reversed_r, 2) == "0,80" and "Korelacja wynosi ok. 0,80, a w Części A wynosiła ok. −0,80" in answer
    assert sorted({10 - value for value in (1, 5, 9)}) == [1, 5, 9] and sorted(9 - value for value in (1, 9)) == [0, 8]
    emotionality_origin = pearson(emotionality, columns["origin"])
    answer = text(notebook, "emotionality-origin-question")
    assert polish(emotionality_origin, 2) == "−0,49" and "Korelacja wynosi ok. −0,49." in answer
    assert "nadal wynosi ok. 0,08" in answer and "na poziomie −0,49" in answer
    assert "korelacja 0,59" in text(notebook, "task-correlation-claim")
    assert "nadal wynosi ok. 0,08" in answer


def test_lab06_part_c_answers_match_the_data(table, columns, emotionality, r, groups, notebook):
    answers = text(notebook, "correlation-questions")
    significance = pearson(emotionality, columns["significance"])
    assert (polish(significance, 2), polish(r["valence", "significance"], 2)) == ("0,51", "0,16")
    assert "Korelacja wagi z emocjonalnością wynosi ok. 0,51, a z walencją ok. 0,16." in answers
    shifted = pearson([abs(value - 5.5) for value in columns["valence"]], columns["arousal"])
    assert polish(shifted, 2) == "0,69" and shifted > pearson(emotionality, columns["arousal"])
    groups_significance = [polish(mean(columns["significance"][i] for i in positions), 2) for positions in groups.values()]
    assert groups_significance == ["4,27", "3,47", "5,24"]
    assert "Średnia waga wynosi ok. 4,27 u słów wyraźnie negatywnych, 3,47 u słów bliskich środka i 5,24 u wyraźnie pozytywnych." in answers
    assert "Korelacja odległości od 5,5 z pobudzeniem wynosi ok. 0,69." in answers and "Wynik będzie wyższy niż 0,59." in answers
    bins = {}
    for start in [3 + step / 2 for step in range(9)]:
        inside = [a for v, a in zip(columns["valence"], columns["arousal"]) if start <= v < start + 0.5]
        bins[start] = mean(inside)
    assert min(bins, key=bins.get) == 5.0, "the least arousing words lie a little above 5, not just below"
    import numpy

    square, linear, _ = numpy.polyfit(columns["valence"], columns["arousal"], 2)
    assert 5 < -linear / (2 * square) < 6

    heatmap = text(notebook, "heatmap-question")
    assert [round(r[pair], 2) for pair in [("significance", "concreteness"), ("significance", "imageability"), ("concreteness", "imageability")]] == [0.68, -0.45, -0.80]
    assert "korelacje ich par wynoszą 0,68, −0,45 i −0,80" in heatmap and "silniejsza niż 0,4 co do wartości bezwzględnej" in heatmap
    trios = [trio for trio in combinations(SCALES, 3) if all(abs(r[pair]) > 0.4 for pair in combinations(trio, 2))]
    assert trios == [("significance", "concreteness", "imageability")], "the question has one answer"
    assert polish(r["arousal", "significance"], 2) == polish(r["arousal", "concreteness"], 2) == "0,38"
    assert "z wagą i z konkretnością ma korelacje 0,38" in heatmap and "prawie biały (0,08)" in heatmap

    import matplotlib.pyplot as plt

    figure = drawn("heatmap-code", {"words": table})
    image = figure.axes[0].get_images()[0]
    labels = [label.get_text() for label in figure.axes[0].get_xticklabels()]
    assert image.get_clim() == (-1, 1) and image.get_cmap().name == "RdBu" and len(figure.axes) == 2
    assert labels == SCALES and [label.get_text() for label in figure.axes[0].get_yticklabels()] == SCALES
    plt.close("all")

    first, second = printed_numbers(notebook, "pearson-formula-code")
    assert first == pytest.approx([r["valence", "dominance"]], abs=1e-12) and second == pytest.approx([r["valence", "dominance"]], abs=1e-12)
    assert "Pojawią się dwie liczby bliskie 0,693" in text(notebook, "pearson-formula")
