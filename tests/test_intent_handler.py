import unittest
from intent_handler import is_confirmation, apply_chat_update
class IntentTests(unittest.TestCase):
    def test_confirm(self): self.assertTrue(is_confirmation('Confirm my itinerary'))
    def test_negation(self): self.assertFalse(is_confirmation('Do not confirm'))
    def test_negative_budget(self): self.assertEqual(apply_chat_update('Change budget to -5000',{})[0]['budget'],-5000)
