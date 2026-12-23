import copy
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.mix import compare_mix, verify_handoff

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples/target-mix.json"


class DecisionChecks(unittest.TestCase):
    def setUp(self):
        self.source = json.loads(FIXTURE.read_text())

    def test_mix_reversal_cli_and_switching_value(self):
        data = subprocess.check_output([sys.executable, "-m", "tools.mix", FIXTURE], cwd=ROOT)
        result = json.loads(data)
        arms = result["arms"]
        self.assertEqual([arms[k]["raw_minor_per_assigned"] for k in "AB"], [[1120,1],[1880,1]])
        self.assertEqual([arms[k]["target_minor_per_assigned"] for k in "AB"], [[1440,1],[1240,1]])
        self.assertEqual(result["A_minus_B_after_switch_minor"],[30000,1])
        self.assertEqual(result["B_change_minor_per_target_to_tie"],[500,1])

    def test_empty_target_group_stops_full_target_estimate(self):
        self.source["groups"][1]["B"] = {"assigned":0,"net_minor":0}
        result = compare_mix(self.source)
        self.assertEqual(result["arms"]["B"]["target_accounts_supported"],36)
        self.assertIsNone(result["arms"]["B"]["target_minor_per_assigned"])
        self.assertIsNone(result["B_change_minor_per_target_to_tie"])
        self.assertEqual(result["arms"]["B"]["raw_minor_per_assigned"],[600,1])

    def test_zero_weight_and_negative_contribution(self):
        self.source["groups"][1].update(target=0,B={"assigned":0,"net_minor":0})
        self.source["groups"][0]["B"]["net_minor"] = -1
        result = compare_mix(self.source)
        self.assertEqual(result["arms"]["B"]["target_minor_per_assigned"],[-1,20])

    def test_scaling_target_dilutes_one_time_cost(self):
        for group in self.source["groups"]:
            group["target"] *= 2
        self.source["groups"].reverse()
        self.assertEqual(compare_mix(self.source)["B_change_minor_per_target_to_tie"],[350,1])

    def test_bad_inputs(self):
        for key, value in (("groups",[]),("window",""),("switch_minor",True),("currency","INR")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                compare_mix({**self.source,key:value})
        for key, value in (("group"," single-site "),("target",-1),("A",{}),
                           ("B",{"assigned":0,"net_minor":10}),("A",{"assigned":1,"net_minor":1.5})):
            source = copy.deepcopy(self.source)
            source["groups"][1][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                compare_mix(source)
        for g in self.source["groups"]:
            g["target"] = 0
        with self.assertRaises(ValueError):
            compare_mix(self.source)

    def test_invalid_cli_has_no_partial_result(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"bad.json"
            path.write_text('{"version":"mix-1","version":"other"}')
            proc = subprocess.run([sys.executable,"-m","tools.mix",path],cwd=ROOT,capture_output=True)
            self.assertEqual((proc.returncode,proc.stdout),(2,b""))
            self.assertIn(b"Duplicate",proc.stderr)

    def test_missing_cell_bounds(self):
        w = Fraction(1,4)
        a = (1-w)*10 + w*14
        self.assertEqual(a,11)
        self.assertEqual([(1-w)*12 + w*x - a for x in (-8,16)],[-4,2])
        self.assertEqual((a-(1-w)*12)/w,8)

    def test_information_ceiling_and_cash(self):
        p = Fraction(1,4)
        launch = p*960 - (1-p)*240
        informed = p*960
        ceiling = informed-max(0,launch)
        self.assertEqual((launch,informed,ceiling,Fraction(240,960+240)),(60,240,180,Fraction(1,5)))
        self.assertEqual((400-100-150,400-220-100,150-(400-220-100)),(150,80,70))
        self.assertLess(ceiling,220)

    def test_handoff_rejects_wrong_levels_with_correct_difference(self):
        fixture = ROOT / "examples/target-mix-handoff.json"
        valid = json.loads(fixture.read_text())
        out = subprocess.check_output([sys.executable,"-m","tools.mix",FIXTURE,"--verify-handoff",fixture],cwd=ROOT)
        self.assertEqual(json.loads(out)["verified_handoff_minor"]["B_after_switch_minor"],[56400,1])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"proposed.json"
            for delta in (2400,-4800):
                wrong = {k:(v if k.startswith("A_minus") else v+delta) for k,v in valid.items()}
                path.write_text(json.dumps(wrong))
                proc = subprocess.run([sys.executable,"-m","tools.mix",FIXTURE,"--verify-handoff",path],
                                      capture_output=True,cwd=ROOT)
                self.assertEqual((proc.returncode,proc.stdout),(2,b""))
                self.assertIn(b"hold the handoff",proc.stderr)

    def test_handoff_requires_four_exact_supported_amounts(self):
        valid = json.loads((ROOT/"examples/target-mix-handoff.json").read_text())
        result = compare_mix(self.source)
        for value in (True,"864",[86400,0],[86400.0,1],None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                verify_handoff(result,{**valid,"A_before_switch_minor":value})
        self.assertEqual(verify_handoff(result,{k:[v*2,2] for k,v in valid.items()}),
                         verify_handoff(result,valid))
        with self.assertRaises(ValueError):
            verify_handoff(result,{})
        self.source["groups"][0]["B"] = {"assigned":0,"net_minor":0}
        with self.assertRaises(ValueError):
            verify_handoff(compare_mix(self.source),valid)
