import unittest
from planner import ItineraryPlanner, PlannerError
class PlannerTests(unittest.TestCase):
    def test_empty_confirmation(self):
        with self.assertRaises(PlannerError): ItineraryPlanner().confirm_itinerary({})
