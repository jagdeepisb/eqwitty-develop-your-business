import unittest
from tools.decision_check import pilot_fits


class Pilot(unittest.TestCase):
    def test_scope(self):
        def fits(trials=5, limit=100, approved=True, known=True):
            return pilot_fits(trials, 4, 20, 100, limit, authorised=approved, location_verified=known)
        self.assertTrue(fits())
        self.assertFalse(fits(6))
        self.assertFalse(fits(limit=99))
        self.assertFalse(fits(limit=None))
        self.assertFalse(fits(approved="Director"))
        self.assertFalse(fits(known="International buyers"))
