import unittest
from datetime import date
from validators import validate_trip, PlannerError
class ValidationTests(unittest.TestCase):
    def test_invalid(self):
        d=date(2027,1,1)
        for budget, people in [(0,1),(-1,1),(1000,0),(1000,11)]:
            with self.assertRaises(PlannerError): validate_trip(d,d,budget,people)
