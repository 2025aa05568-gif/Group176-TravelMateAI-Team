import unittest
from datetime import date
from planner import ItineraryPlanner
class SchedulerTests(unittest.TestCase):
    def test_low_budget(self):
        p=ItineraryPlanner().build_itinerary(date(2027,1,1),date(2027,1,1),1)
        self.assertEqual(p['attractions_scheduled'],0)
    def test_unique(self):
        p=ItineraryPlanner().build_itinerary(date(2027,1,1),date(2027,1,4),50000)
        ids=[a['id'] for d in p['days'] for a in d['attractions']]
        self.assertEqual(len(ids),len(set(ids)))
