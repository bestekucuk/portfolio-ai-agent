import unittest
from preview import sections

class Routing(unittest.TestCase):
    def test_commerceflow(self):
        self.assertEqual(sections("tooling"), ["Projects"])

    def test_portfolio_agent(self):
        self.assertEqual(sections("product"), ["Projects", "AI Lab"])

    def test_uncertain(self):
        self.assertEqual(sections("unknown"), ["Review"])
