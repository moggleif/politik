"""Meritvärdenas programserier: en serie per program, inte per skola.

Del av scripts/build_meritvarden.py; flyttregeln står i
normalisera_program().
"""

from meritvarden_ar import KORT, medel, satt_statistik
from program import SKOLOR, typ_av


def skolordning(namn):
    return [x["namn"] for x in SKOLOR].index(namn)


def ar_med_medel(rader):
    return {ar_s for u in rader for ar_s, v in u["varden"].items()
            if v["medel"] is not None}


def samla_arsvarden(rader) -> dict:
    """Talen, skolorna och rapportens namn per år, för år med medelvärde."""
    varden = {}
    for u in rader:
        for ar_s, v in u["varden"].items():
            if v["medel"] is None:
                continue
            post = varden.setdefault(ar_s, {"tal": [], "skolor": set(), "namn": None})
            post["tal"].append(v["medel"])
            post["skolor"].add(u["skola"])
            post["namn"] = v.get("namn") or post["namn"]
    return varden


def arsrad(post: dict) -> dict:
    rad = {
        "medel": medel(post["tal"]),
        "antal": len(post["tal"]),
        "skola": " + ".join(KORT[n] for n in sorted(post["skolor"], key=skolordning)),
    }
    if post["namn"]:
        rad["namn"] = post["namn"]
    return rad


def vag_ihop(rader) -> dict:
    """Väger ihop rader till en serie med ett ovägt medelvärde per år."""
    return {ar_s: arsrad(post) for ar_s, post in samla_arsvarden(rader).items()}


def gruppera(per_skola: dict) -> list:
    """Delar upp skolorna i serier: hopslagna om åren inte överlappar."""
    kvar = sorted(per_skola,
                  key=lambda n: (-max(int(a) for a in per_skola[n]), skolordning(n)))
    grupper = []
    while kvar:
        hem = kvar.pop(0)                 # skolan med programmet senast
        grupp, ar_i_grupp = [hem], set(per_skola[hem])
        for annan in list(kvar):
            if not ar_i_grupp & set(per_skola[annan]):
                grupp.append(annan)
                ar_i_grupp |= set(per_skola[annan])
                kvar.remove(annan)
        grupper.append((hem, grupp))
    return grupper


def notera_danamn(varden_i: dict, rader: list, inr: str) -> None:
    """Vilket namn inriktningen gick under de år den hette något annat,
    så att sidan kan skriva ut det vid rätt punkt."""
    tidigare = ((u["inriktning"], ar_s) for u in rader if u["inriktning"] != inr
                for ar_s, v in u["varden"].items() if v["medel"] is not None)
    for namn, ar_s in tidigare:
        da = varden_i[ar_s].setdefault("daNamn", [])
        if namn not in da:
            da.append(namn)
    for rad in varden_i.values():
        if "daNamn" in rad:
            rad["daNamn"] = sorted(rad["daNamn"])


def inriktningsserie(inr: str, rader: list) -> dict:
    varden_i = vag_ihop(rader)
    notera_danamn(varden_i, rader, inr)
    return satt_statistik({
        "namn": inr or "Utan särskild inriktning",
        "inriktning": inr,
        "tidigareNamn": sorted({u["inriktning"] for u in rader
                                if u["inriktning"] != inr}),
        "varden": varden_i,
    })


def inriktningsserier(i_grupp: list) -> list:
    """Inriktningarna under programmet, grupperade på det namn de går under i
    dag. En inriktning som bytt namn blir därmed en obruten serie, och de år
    då två inriktningar sedan slagits ihop till en vägs de ihop precis som
    flera inriktningar annars vägs ihop."""
    per_inriktning = {}
    for u in i_grupp:
        per_inriktning.setdefault(u["inriktningNu"], []).append(u)
    serier = (inriktningsserie(inr, per_inriktning[inr]) for inr in sorted(per_inriktning))
    return [s for s in serier if s["antalArMedMedel"]]


def programserie(namn: str, i_grupp: list, plats: tuple) -> dict:
    """plats är (hem, grupp, flera): hemskolan, gruppens skolor och om
    programmet har mer än en serie."""
    hem, grupp, flera = plats
    varden = vag_ihop(i_grupp)
    return satt_statistik({
        "namn": namn,
        "tidigareNamn": sorted({v["namn"] for v in varden.values() if v.get("namn")}),
        # Skolan skrivs bara ut när programmet gått parallellt på
        # båda skolorna – annars säger den inget läsaren behöver.
        "etikett": namn + (" (%s)" % KORT[hem] if flera else ""),
        "hem": KORT[hem],
        "skolor": [KORT[s] for s in sorted(grupp, key=skolordning)],
        "typ": typ_av(namn),
        "varden": varden,
        "inriktningar": inriktningsserier(i_grupp),
    })


def skolor_per_program(rader: list) -> dict:
    per_skola = {}
    for u in rader:
        ar_s = ar_med_medel([u])
        if ar_s:
            per_skola.setdefault(u["skola"], set()).update(ar_s)
    return per_skola


def programserier(namn: str, rader: list) -> list:
    grupper = gruppera(skolor_per_program(rader))
    return [programserie(namn, [u for u in rader if u["skola"] in grupp],
                         (hem, grupp, len(grupper) > 1))
            for hem, grupp in grupper]


def normalisera_program(utbildningar: list) -> list:
    """Programserier, där ett program som flyttat mellan skolorna kan bli en.

    Kungsbacka flyttar program mellan sina två gymnasieskolor, och en serie
    per skola skulle då brytas mitt i av en organisationsförändring i stället
    för av att utbildningen ändrats. Serien följer därför programmet, inte
    skolan. Regeln är:

      utan samtidighet  Har programmet legat på flera skolor utan att något
                        år finnas på båda, förs åren ihop till en
                        normaliserad serie, med den skola som har
                        programmet i dag som hemvist.

                        Att raderna aldrig sammanfaller i tid är ett mönster
                        i datat, inte ett belägg för att programmet bytt
                        hus: en nedlagd utbildning som senare startas på den
                        andra skolan ser likadan ut. Regeln är alltså en
                        analyskonvention. I dagens data slår den inte ihop
                        någonting, och ett test i
                        tests/test_analyskonventioner_matt.py faller den dag
                        den börjar göra det.
      dubblett          Fanns programmet på båda skolorna samma år är det
                        två utbildningar som konkurrerar om samma sökande.
                        Då hålls skolorna isär, en serie var, och skolans
                        namn skrivs ut i etiketten.

    Inom en och samma skola och år kan programmet ha flera inriktningar. De
    vägs ihop ovägt, av samma skäl som tidigare: rapporterna säger inte hur
    många som antogs, så varje annan vikt vore påhittad.
    """
    per_program = {}
    for u in utbildningar:
        if u["typ"] != "introduktion":
            per_program.setdefault(u["program"], []).append(u)
    program = [s for namn in sorted(per_program)
               for s in programserier(namn, per_program[namn])]
    program.sort(key=lambda p: p["etikett"])
    return program
