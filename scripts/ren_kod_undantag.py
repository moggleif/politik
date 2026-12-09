"""Undantagen från den hårda gränsen i "Ren kod – strikt", skrivna i koden
med ett skäl, som i systerrepona:

  * En Python-funktion som får vara längre har `# undantag: <skäl>` på
    sin def-rad.
  * Ruffs och ESLints gränser undantas på raden verktyget pekar ut, med
    `# noqa: <regel>  # undantag: <skäl>` respektive
    `// eslint-disable-next-line <regel> -- undantag: <skäl>`. De brotten
    lämnar verktygen själva utanför.
  * En fil som får vara längre har en egen rad `# undantag: <skäl>` (i
    JavaScript `// undantag: <skäl>`).

Ett undantag utan skäl räknas inte.
"""

import re

UNDANTAG = re.compile(r"(?:#|//) undantag: \S")
FILUNDANTAG = re.compile(r"^(?:#|//) undantag: \S", re.M)


def har_undantag(brott, texter: dict) -> bool:
    text = texter[brott.fil]
    if brott.matt == "fil":
        return bool(FILUNDANTAG.search(text))
    if brott.matt == "funktion" and brott.fil.endswith(".py"):
        return bool(UNDANTAG.search(text.splitlines()[brott.rad - 1]))
    return False


def utan_undantag(brott: list, texter: dict) -> list:
    return [b for b in brott if not har_undantag(b, texter)]
