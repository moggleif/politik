"""Stegen i xlsx_lasare, ett i taget, med påhittade celler."""

import unittest
import xml.etree.ElementTree as ET

from stod import ladda

xlsx = ladda("xlsx_lasare")
M = xlsx.NS["m"]


def cell(innehall: str, **attr) -> ET.Element:
    attribut = "".join(f' {k}="{v}"' for k, v in attr.items())
    return ET.fromstring(f'<c xmlns="{M}"{attribut}>{innehall}</c>')


class TestSteg(unittest.TestCase):
    def test_cellens_varde(self):
        self.assertEqual(xlsx.cellvarde(cell("<v>7</v>"), []), "7")
        self.assertEqual(xlsx.cellvarde(cell("<v>1</v>", t="s"), ["a", "b"]), "b")
        self.assertEqual(xlsx.cellvarde(cell("<is><t>x</t><t>y</t></is>", t="inlineStr"), []), "xy")

    def test_cell_utan_varde(self):
        self.assertFalse(xlsx.har_varde(cell("", r="B1")))
        self.assertTrue(xlsx.har_varde(cell("<is><t/></is>", t="inlineStr")))

    def test_rad_utan_referens_tar_ordningen(self):
        rad = ET.fromstring(f'<row xmlns="{M}"><c><v>1</v></c><c r="C1"><v>3</v></c></row>')
        self.assertEqual(xlsx.radens_celler(rad, []), ["1", None, "3"])


if __name__ == "__main__":
    unittest.main()
