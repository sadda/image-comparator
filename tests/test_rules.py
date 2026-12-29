import unittest

import pandas as pd

from image_comparator.app.rules import ANS_NEG, ANS_POS, ANS_UNK, QueryQueryRules


class TestQueryQueryRules(unittest.TestCase):
    def test_edit_conflicts_with_another_pair(self):
        answers = pd.DataFrame({"identity1": ["A", "B", "C"], "identity2": ["B", "C", "A"], "answer": [ANS_POS, ANS_NEG, ANS_NEG]})
        rules = QueryQueryRules(answers, None, None)

        # B and C cannot be merged while C and A are marked as different.
        answer, message = rules.update(1, ANS_NEG, ANS_POS)
        self.assertEqual(answer, ANS_NEG)
        self.assertIn("Pair 3", message)

        # Clearing the other answer should allow the edit without restarting.
        answers.loc[2, "answer"], _ = rules.update(2, ANS_NEG, ANS_UNK)
        answers.loc[1, "answer"], message = rules.update(1, ANS_NEG, ANS_POS)
        self.assertIsNone(message)
        self.assertEqual(answers.loc[1, "answer"], ANS_POS)
        self.assertTrue(rules.answer_exists(2))
        QueryQueryRules(answers, None, None)
