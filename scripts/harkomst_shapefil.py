"""Läser valdistriktskartornas shapefil åt hamta_harkomst.py: attribut-
tabellen (.dbf) och polygonerna (.shp).

Formatet är dokumenterat och enkelt, och bara polygoner behövs. Ett
eget beroende (pyshp, geopandas) för två filer vore en tyngre sak att
underhålla än raderna nedan.
"""

import struct


def falten(raa: bytes) -> list:
    """(namn, längd) för attributtabellens fält."""
    falt, pos = [], 32
    while raa[pos] != 0x0D:
        namn = raa[pos:pos + 11].split(b"\0")[0].decode("utf-8")
        falt.append((namn, raa[pos + 16]))
        pos += 32
    return falt


def dbf_post(rad: bytes, falt: list) -> dict:
    post, off = {}, 1
    for namn, langd in falt:
        post[namn] = rad[off:off + langd].decode("utf-8").strip()
        off += langd
    return post


def las_dbf(raa: bytes) -> list:
    """Attributtabellen som en lista dictar. Filen är UTF-8 (.cpg)."""
    antal, huvudlangd, postlangd = struct.unpack("<IHH", raa[4:12])
    falt = falten(raa)
    return [dbf_post(raa[huvudlangd + i * postlangd:][:postlangd], falt) for i in range(antal)]


def polygon(innehall: bytes) -> list:
    """Ringarna i en polygon (typ 5); andra former ger en tom lista."""
    if struct.unpack("<I", innehall[0:4])[0] != 5:
        return []
    delar, punkter = struct.unpack("<II", innehall[36:44])
    index = list(struct.unpack(f"<{delar}I", innehall[44:44 + 4 * delar]))
    p0 = 44 + 4 * delar
    koord = struct.unpack(f"<{punkter * 2}d", innehall[p0:p0 + 16 * punkter])
    index.append(punkter)
    return [[(koord[2 * k], koord[2 * k + 1]) for k in range(index[d], index[d + 1])]
            for d in range(delar)]


def las_shp(raa: bytes) -> list:
    """En lista ringar per form: [[(x, y), ...], ...]. Andra former än
    polygoner (typ 5) ger en tom lista och hoppas över."""
    former, pos = [], 100
    while pos < len(raa):
        _, langd = struct.unpack(">II", raa[pos:pos + 8])
        former.append(polygon(raa[pos + 8:pos + 8 + langd * 2]))
        pos += 8 + langd * 2
    return former
