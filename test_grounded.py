import unittest

from examples import EXAMPLES
from grounded import Verdict, check, missing_facts


class GroundingTests(unittest.TestCase):
    def test_examples(self):
        for name, reference, answer, expected, required in EXAMPLES:
            with self.subTest(case=name):
                verdicts = check(reference, answer)
                self.assertEqual(tuple(item.status for item in verdicts), expected)
                for item in verdicts:
                    if item.status != "unsupported":
                        self.assertIn(item.evidence, reference)
                    else:
                        self.assertIsNone(item.evidence)

                if name == "Mixed":
                    self.assertEqual(
                        verdicts[1],
                        Verdict("we'll email you a prepaid shipping label.", "unsupported", None),
                    )
                    self.assertEqual(missing_facts(required, answer), [required])

    def test_material_changes_do_not_match(self):
        reference = "Unopened items can be returned within 30 days of delivery."
        for answer in (
            reference.replace("delivery", "purchase"),
            reference.replace("30", "60"),
            "Items can be returned within 30 days of delivery.",
        ):
            with self.subTest(answer=answer):
                self.assertEqual(check(reference, answer), [Verdict(answer, "unsupported", None)])

    def test_required_fact_present_or_negated(self):
        fact = "Customers can pause their subscription."
        self.assertEqual(missing_facts(fact, "We'll help, and " + fact.lower()), [])
        opposite = "Customers can't pause their subscription."
        self.assertEqual(missing_facts(fact, opposite), [fact])
        self.assertEqual(check(fact, opposite), [Verdict(opposite, "contradicted", fact)])


if __name__ == "__main__":
    unittest.main()
