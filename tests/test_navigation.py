import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import pandas as pd

from image_comparator.app import app
from image_comparator.app.rules import ANS_NEG, ImageImageRules


class TestNavigation(unittest.TestCase):
    def test_resume_skips_saved_pairs_but_previous_can_edit_them(self):
        # Pairs 2 and 3 are the same two photos in reverse order. Only pair 2 has a saved answer.
        pairs = pd.DataFrame({"image_id1": [0, 1, 2, 3], "image_id2": [4, 2, 1, 4], "similarity_orig": 1})
        for side in ("1", "2"):
            pairs["encounter" + side] = pairs["image_id" + side]
            pairs["identity" + side] = "unknown"
        photos = Mock(metadata=pd.DataFrame({"path": list("abcde")}))
        dataset = Mock(rules_cls=ImageImageRules, next_column=None, query=photos, database=photos, get_index_query=int, get_index_database=int)

        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder) / "verification_data.csv"
            answers = Path(folder) / "answers.csv"
            pairs.to_csv(data, index=False)
            pairs.assign(answer=[None, ANS_NEG, None, None], time=0.0).to_csv(answers, index=False)
            with (
                patch.multiple(app, DATA_CSV=data, ANS_CSV=answers, tk=Mock(), ttk=Mock()),
                patch.object(app.App, "load_images", return_value=(Mock(), Mock())),
                patch.object(app.App, "_show_image"),
            ):
                review = app.App(Mock(), dataset, "test")
                self.assertEqual(review.idx, 0)
                review.on_next()
                self.assertEqual(review.idx, 3)
                review.on_prev()
                self.assertEqual(review.idx, 1)
                review.on_unknown()
                self.assertEqual(review.idx, 2)
                self.assertIn("PAIRS (4): answered 0, decided 0.", review.rules.progress(photos.metadata, photos.metadata))
