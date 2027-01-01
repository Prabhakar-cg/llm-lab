"""The story model's code: sizes, attention, data, and that a stopped run goes on to the same result.

Needs PyTorch, tokenizers and numpy (requirements.txt). Without them these tests are skipped.
"""
import importlib.util
import os
import random
import re
import signal
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
HAVE = all(importlib.util.find_spec(name) for name in ("torch", "tokenizers", "numpy"))

if HAVE:
    import torch
    import torch.nn.functional as F

    from stories import data, settings, tokenizer, train
    from stories.model import StoryModel, attend, count, pick


def fake_stories(folder, count_=3000):
    """Made-up stories with enough different words for a small tokenizer. Only for these tests."""
    chance = random.Random(0)
    words = ["".join(chance.choice("bdklmnst") + chance.choice("aeiou") for _ in range(chance.randint(1, 3)))
             for _ in range(400)] + "the a and was she he little big happy".split()
    for split, number in (("train", count_), ("valid", 200)):
        with open(data.text_path(folder, split), "w", encoding="utf-8") as file:
            for _ in range(number):
                file.write("Once upon a time, " + " ".join(chance.choices(words, k=60)) + ".\n" + data.END + "\n")


@unittest.skipUnless(HAVE, "needs PyTorch and tokenizers")
class Model(unittest.TestCase):
    def test_the_5m_model_has_the_parameters_on_the_handbook_page(self):
        parts = count(StoryModel())
        page = (ROOT / "docs" / "learn" / "five-million-numbers.md").read_text(encoding="utf-8")
        self.assertEqual(parts["total"], 5_114_624)
        for name, shown in (("token table", "Token table"), ("position table", "Position table"),
                            ("attention", "Attention, 5 layers"), ("mlp", "MLP, 5 layers"),
                            ("scaling", "Scaling between steps")):
            self.assertRegex(page, rf"\| {re.escape(shown)} \|.*\| {parts[name]:,} \|")

    def test_heads_cost_nothing(self):
        self.assertEqual(count(StoryModel(heads=4))["total"], count(StoryModel(heads=16))["total"])

    def test_experiment_sizes_in_the_settings_files(self):
        for path in (ROOT / "configs").glob("*.toml"):
            said = re.search(r"([\d,]{7,}) parameters", path.read_text(encoding="utf-8"))
            if said:
                self.assertEqual(f"{count(StoryModel.from_settings(settings.load(path)))['total']:,}", said[1], path.name)

    def test_attention_by_hand_is_pytorchs(self):
        q, k, v = torch.randn(3, 2, 4, 9, 8).unbind(0)
        self.assertTrue(torch.allclose(attend(q, k, v), F.scaled_dot_product_attention(q, k, v, is_causal=True),
                                       atol=1e-6))
        torch.manual_seed(0)
        ids = torch.randint(4096, (2, 20))
        slow, fast = StoryModel(attention="by-hand"), StoryModel(attention="fast")
        fast.load_state_dict(slow.state_dict())
        self.assertTrue(torch.allclose(slow(ids)[0], fast(ids)[0], atol=1e-4))

    def test_attention_never_looks_ahead(self):
        torch.manual_seed(0)
        model = StoryModel(width=32, layers=2, heads=4, context=16)
        ids = torch.randint(4096, (1, 10))
        changed = ids.clone()
        changed[0, 7] = (ids[0, 7] + 1) % 4096
        self.assertTrue(torch.allclose(model(ids)[0][0, :7], model(changed)[0][0, :7]))

    def test_a_new_model_guesses_blindly(self):
        torch.manual_seed(0)
        ids, next_ids = torch.randint(4096, (2, 2, 64)).unbind(0)
        self.assertAlmostEqual(StoryModel()(ids, next_ids)[1].item(), 8.32, delta=0.15)  # ln(4096) = 8.32

    def test_pick(self):
        scores = torch.tensor([[0.0, 5.0, 1.0]])
        self.assertEqual(pick(scores, temperature=0).item(), 1)
        self.assertEqual(pick(scores.repeat(50, 1), temperature=1.0, top_k=1).unique().tolist(), [1])


@unittest.skipUnless(HAVE, "needs PyTorch and tokenizers")
class Settings(unittest.TestCase):
    def test_every_settings_file_loads(self):
        for path in (ROOT / "configs").glob("*.toml"):
            self.assertEqual(settings.load(path).name, path.stem)

    def test_a_typo_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "typo.toml"
            path.write_text("layer = 2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unknown settings: layer"):
                settings.load(path)

    def test_learning_rate(self):
        full = settings.Settings(steps=1000, warmup_steps=100)
        self.assertAlmostEqual(train.learning_rate(full, 99), full.learning_rate)
        self.assertAlmostEqual(train.learning_rate(full, 1000), full.min_learning_rate)
        self.assertLess(train.learning_rate(full, 0), full.learning_rate / 50)


@unittest.skipUnless(HAVE, "needs PyTorch and tokenizers")
class Data(unittest.TestCase):
    def test_learn_merges(self):
        pieces, merges = tokenizer.learn_merges("the cat sat on the mat and the cat ate the rat", 3)
        self.assertEqual([left + right for (left, right), _ in merges], ["at", "th", "the"])
        self.assertEqual(pieces[0], ["the"])

    def test_stories_split_across_reads(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "stories.txt"
            long = "x" * (data.CHUNK + 5)
            path.write_text(f"one\n{data.END}\n{long}\n{data.END}\nthree", encoding="utf-8")
            self.assertEqual(list(data.read_stories(path)), ["one", long, "three"])

    def test_batch_is_the_text_one_token_on(self):
        import numpy as np
        tokens = np.arange(1000, dtype=np.uint16)
        x, y = data.batch(tokens, 4, 16, torch.Generator().manual_seed(0))
        self.assertTrue(torch.equal(x[:, 1:], y[:, :-1]))


@unittest.skipUnless(HAVE, "needs PyTorch and tokenizers")
class Training(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        root = Path(cls.folder.name)
        (root / "data").mkdir()
        fake_stories(root / "data")
        tokens = tokenizer.train(root / "data", 300)
        for split in ("valid", "train"):
            data.encode(root / "data", split, tokens)
        cls.small = dict(vocab_size=300, width=32, layers=2, heads=4, context=32, batch_size=4, steps=20,
                         warmup_steps=2, eval_every=10, eval_batches=2, sample_every=10, checkpoint_every=5,
                         story_tokens=10, data_dir=str(root / "data"), runs_dir=str(root / "runs"))

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_a_stopped_run_goes_on_to_the_same_model(self):
        straight = train.train(settings.Settings(name="straight", **self.small).check(), quiet=True)
        self.assertLess(straight["valid_loss"], 5.7)  # ln(300) = 5.70 is blind guessing

        stopped = settings.Settings(name="stopped", **self.small).check()
        real = train.Log.numbers

        def stop_at_step_10(log, step, **values):
            real(log, step, **values)
            if step == 10:
                os.kill(os.getpid(), signal.SIGTERM)

        train.Log.numbers = stop_at_step_10
        try:
            with self.assertRaises(SystemExit) as stop:
                train.train(stopped, quiet=True)
        finally:
            train.Log.numbers = real
            signal.signal(signal.SIGTERM, signal.SIG_DFL)
        self.assertEqual(stop.exception.code, train.STOPPED)
        self.assertFalse((stopped.run_dir / "model.pt").exists())

        went_on = train.train(stopped, quiet=True)
        self.assertEqual(went_on["steps"], 20)
        self.assertAlmostEqual(went_on["valid_loss"], straight["valid_loss"], places=5)
        self.assertEqual(train.train(stopped, quiet=True)["steps"], 20)  # finished: it doesn't train again

        model, saved = train.load_model(stopped.run_dir)
        self.assertEqual(saved.layers, 2)
        self.assertEqual(len(list(stopped.run_dir.glob("stories-*.txt"))), 2)

    def test_other_settings_are_refused_for_a_started_run(self):
        first = settings.Settings(name="changed", **{**self.small, "steps": 6})
        signal.signal(signal.SIGTERM, lambda *_: None)
        try:
            train.train(first.check(), quiet=True)
        finally:
            signal.signal(signal.SIGTERM, signal.SIG_DFL)
        (first.run_dir / "model.pt").unlink()
        with self.assertRaisesRegex(SystemExit, "other settings"):
            train.train(settings.Settings(name="changed", **{**self.small, "steps": 6, "layers": 1}).check(), quiet=True)


if __name__ == "__main__":
    unittest.main()
