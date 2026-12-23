import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction

from tools.offer import compare

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/offer.json"


class Offers(unittest.TestCase):
    def setUp(self):
        self.record = json.loads(SOURCE.read_text())
        self.arm = self.record["arms"]["B"]

    def test_cli_matches_lifecycle(self):
        output = subprocess.check_output([sys.executable, ROOT / "tools/offer.py", SOURCE], text=True)
        result = json.loads(output)
        self.assertEqual(result["case_id"], "D10")
        a, b = result["arms"]["A"], result["arms"]["B"]
        self.assertEqual(Fraction(*a["per_assigned_minor"]), 950)
        self.assertEqual(Fraction(*b["per_assigned_minor"]), 600)
        self.assertEqual(Fraction(*b["adverse_per_assigned_minor"]), 225)
        self.assertEqual(Fraction(*b["paid_conversion"]), Fraction(1,4))
        self.assertEqual((a["contribution_minor"], b["adverse_minor"]), (22800,5400))

    def test_missing_exposure_preserves_known_result(self):
        self.arm["additional_refundable_minor"] = None
        result = compare(self.record)["arms"]["B"]
        self.assertEqual(result["contribution_minor"], 14400)
        self.assertIsNone(result["adverse_per_assigned_minor"])

    def test_zero_assignments_with_incurred_spend(self):
        self.arm.update(dict.fromkeys(self.arm, 0))
        self.arm["acquisition_minor"] = 300
        result = compare(self.record)["arms"]["B"]
        self.assertIsNone(result["paid_conversion"])
        self.assertIsNone(result["per_assigned_minor"])
        self.assertEqual(result["contribution_minor"], -300)

    def test_unrounded_fraction_and_full_return(self):
        self.arm.update(assigned=13,refunded_minor=54000,additional_refundable_minor=0)
        self.assertEqual(compare(self.record)["arms"]["B"]["per_assigned_minor"], [-21600,13])

    def test_zero_value_cannot_be_a_paid_commitment(self):
        for gross in (0, 5):
            self.arm.update(earned_minor=gross, refunded_minor=0, additional_refundable_minor=0)
            with self.subTest(gross=gross), self.assertRaises(ValueError):
                compare(self.record)

    def test_invalid_fields_and_types(self):
        for changes in ({"paid":25},{"paid":True},{"paid":2.2},{"paid":-1},{"paid":0},
                        {"refunded_minor":54001},{"additional_refundable_minor":36001},
                        {"earned_minor":None},{"accidental_fee":20}):
            record = copy.deepcopy(self.record)
            record["arms"]["B"].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                compare(record)
        del self.arm["delivery_minor"]
        with self.assertRaises(ValueError):
            compare(self.record)

    def test_reject_unknown_contract_or_currency(self):
        for key, value in (("version","offer-2"),("window",""),("currency","EUR"),
                           ("minor_per_unit",100.0),("case_id",None),("arms",[])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                compare({**self.record,key:value})

    def test_cli_failure_has_no_partial_output(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "input.json"
            for invalid in ('{"a":1,"a":2}', '[', 'null', '[]'):
                file.write_text(invalid)
                proc = subprocess.run([sys.executable,ROOT/"tools/offer.py",file],capture_output=True)
                self.assertEqual((proc.returncode, proc.stdout), (2,b""))
                self.assertEqual(file.read_text(), invalid)
