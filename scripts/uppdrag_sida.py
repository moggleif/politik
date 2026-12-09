"""HTML-tolken åt hamta_uppdrag.py: rubriker, länkar och tabeller (med
länken i varje cell) ur en sida i förtroendemannaregistret."""

from html.parser import HTMLParser

RUBRIKTAGGAR = ("h1", "h2", "h3")
CELLTAGGAR = ("td", "th")
# tagg -> den del av sidan den börjar eller slutar
DELAR = {**{t: "rubrik" for t in RUBRIKTAGGAR}, **{t: "cell" for t in CELLTAGGAR},
         "table": "tabell", "tr": "rad", "a": "lank"}

def hopslagen(text: str) -> str:
    return " ".join(text.split())


class Sida(HTMLParser):
    """Plockar rubriker, brödsmulor och tabeller (med länkarna i cellerna).

    Läget är den rubrik, tabell, rad, cell och länk som är öppen just nu;
    varje tagg har en liten funktion som öppnar och en som stänger sin del.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rubriker = []          # (nivå, text)
        self.tabeller = []          # {"rubrik", "id", "rader": [[(text, href)]]}
        self.lankar = []            # (href, text)
        self._rub = None
        self._senaste_rubrik = ""
        self._tabell = None
        self._rad = None
        self._cell = None
        self._lank = None

    def handle_starttag(self, tag, attrs):
        if tag in DELAR:
            getattr(self, "_oppna_" + DELAR[tag])(tag, dict(attrs))

    def handle_endtag(self, tag):
        if tag in DELAR:
            getattr(self, "_stang_" + DELAR[tag])()

    def handle_data(self, data):
        if self._rub is not None:
            self._rub[1] += data
        if self._cell is not None:
            self._cell["text"] += data
        if self._lank is not None:
            self._lank[1] += data

    def _oppna_rubrik(self, tag, _a):
        self._rub = [tag, ""]

    def _oppna_tabell(self, _tag, a):
        self._tabell = {"rubrik": self._senaste_rubrik, "id": a.get("id"), "rader": []}

    def _oppna_rad(self, _tag, _a):
        if self._tabell is not None:
            self._rad = []

    def _oppna_cell(self, _tag, _a):
        if self._rad is not None:
            self._cell = {"text": "", "href": None}

    def _oppna_lank(self, _tag, a):
        self._lank = [a.get("href"), ""]
        if self._cell is not None and self._cell["href"] is None:
            self._cell["href"] = a.get("href")

    def _stang_rubrik(self):
        if self._rub:
            text = hopslagen(self._rub[1])
            self.rubriker.append((self._rub[0], text))
            self._senaste_rubrik = text
            self._rub = None

    def _stang_cell(self):
        if self._cell is not None:
            self._rad.append((hopslagen(self._cell["text"]), self._cell["href"]))
            self._cell = None

    def _stang_rad(self):
        if self._rad:
            self._tabell["rader"].append(self._rad)
        self._rad = None

    def _stang_tabell(self):
        if self._tabell is not None:
            self.tabeller.append(self._tabell)
            self._tabell = None

    def _stang_lank(self):
        if self._lank is not None:
            self.lankar.append((self._lank[0], hopslagen(self._lank[1])))
            self._lank = None


def tolka(html: str) -> Sida:
    s = Sida()
    s.feed(html)
    return s
