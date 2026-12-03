"""Host-side regression checks for the offline dragon companion."""

import builtins
from pathlib import Path
import types
import unittest
from unittest.mock import Mock


APP = Path(__file__).resolve().parents[1] / "badge/apps/neon_dragon/__init__.py"


class NeonDragonTests(unittest.TestCase):
    def load_app(self, saved=None):
        screen = Mock(width=320, height=240)
        screen.measure_text.side_effect = lambda text, **kwargs: (len(text) * 7, 8)
        self.saved = []
        state_api = types.SimpleNamespace(
            load=lambda key, state: state.update(saved or {}),
            save=lambda key, state: self.saved.append((key, dict(state))),
        )
        modules = {
            "os": types.SimpleNamespace(chdir=Mock()),
            "sys": types.SimpleNamespace(path=[]),
            "badgeware": types.SimpleNamespace(State=state_api),
        }

        def import_module(name, globals=None, locals=None, fromlist=(), level=0):
            if name in modules:
                return modules[name]
            return builtins.__import__(name, globals, locals, fromlist, level)

        namespace = {
            "__name__": "neon_dragon_under_test",
            "__builtins__": dict(vars(builtins), __import__=import_module),
            "badge": Mock(),
            "screen": screen,
            "font": Mock(),
            "image": Mock(),
            "color": Mock(),
            "shape": Mock(),
            "rect": Mock(),
            "vec2": Mock(),
            "run": Mock(),
            "HIRES": 1,
            "VSYNC": 2,
        }
        for button in ("UP", "DOWN", "LEFT", "RIGHT", "SELECT", "MENU", "BACK"):
            namespace["BUTTON_" + button] = button
        exec(compile(APP.read_text(), str(APP), "exec"), namespace)
        return namespace

    def test_interactions_cap_needs_and_save_preferences(self):
        app = self.load_app({"fullness": 95, "joy": 97})
        for kind in ("feed", "play", "fly"):
            app["interact"](kind)
            self.assertEqual(app["action"], kind)
            self.assertGreater(app["action_left"], 0)
        self.assertEqual(app["state"]["fullness"], 100)
        self.assertEqual(app["state"]["joy"], 100)
        for _ in range(3):
            app["interact"]("theme")
        self.assertEqual(app["state"]["theme"], 0)
        app["interact"]("quiet")
        saved = self.saved[-1][1]
        reopened = self.load_app(saved)
        self.assertTrue(reopened["state"]["quiet"])
        self.assertEqual(reopened["state"]["fullness"], 100)
        self.assertEqual(reopened["state"]["joy"], 100)

    def test_contract_selection_controls_food_amount_and_caps_fullness(self):
        app = self.load_app({"fullness": 10})
        app["interact"]("feed")
        self.assertEqual(app["state"]["fullness"], 28)
        self.assertEqual(app["last_fed_contract"], ("NDA", 1))

        app["cycle_contract"]()
        self.assertEqual(app["contract_index"], 1)
        app["interact"]("feed")
        self.assertEqual(app["state"]["fullness"], 64)
        self.assertEqual(app["last_fed_contract"], ("DPA", 2))

        app["cycle_contract"]()
        app["interact"]("feed")
        self.assertEqual(app["state"]["fullness"], 100)
        self.assertEqual(app["last_fed_contract"], ("MSA", 3))
        app["cycle_contract"]()
        self.assertEqual(app["contract_index"], 0)

    def test_quiet_mode_pauses_decay_and_actions_expire(self):
        app = self.load_app()
        app["interact"]("fly")
        app["interact"]("quiet")
        before = dict(app["state"])
        app["advance"](300)
        self.assertEqual(app["state"], before)
        self.assertEqual(app["action"], "idle")
        self.assertEqual(app["action_left"], 0)
        app["interact"]("quiet")
        app["advance"](3600)
        self.assertEqual(app["state"]["fullness"], 0)
        self.assertEqual(app["state"]["joy"], 0)

    def test_decay_depends_on_time_not_frame_count(self):
        fast = self.load_app()
        slow = self.load_app()
        for _ in range(600):
            fast["advance"](0.1)
        slow["advance"](60)
        for key in ("fullness", "joy"):
            self.assertAlmostEqual(fast["state"][key], slow["state"][key])
        fast["on_exit"]()
        self.assertEqual(self.saved[-1][1], fast["state"])

    def test_invalid_saved_values_recover_and_tagline_stays_complete(self):
        app = self.load_app({
            "fullness": -2, "joy": float("nan"), "theme": "broken", "quiet": 1,
        })
        self.assertEqual(app["state"], app["DEFAULTS"])
        self.assertEqual(" ".join(app["tagline_lines"]), app["TAGLINE"])
        self.assertEqual(len(app["tagline_lines"]), 2)
        for line in app["tagline_lines"]:
            self.assertLessEqual(app["screen"].measure_text(line)[0], 282)

    def test_play_breathes_fire_sometimes_and_never_skips_three_times(self):
        app = self.load_app()
        fired = []
        for _ in range(30):
            app["interact"]("play")
            fired.append(app["breathing_fire"])
        self.assertIn(True, fired)
        self.assertIn(False, fired)
        for index in range(len(fired) - 2):
            self.assertTrue(any(fired[index:index + 3]))

        app["breathing_fire"] = True
        app["advance"](app["FIRE_START"] + 0.1)
        self.assertEqual(app["pose"]()[0], app["FIRE"])
        app["advance"](app["PLAY_TIME"])
        self.assertEqual(app["action"], "idle")
        self.assertNotEqual(app["pose"]()[0], app["FIRE"])

    def test_dragon_wanders_across_strip_and_flies_to_other_side(self):
        app = self.load_app()
        positions = set()
        facings = set()
        for _ in range(1200):
            app["advance"](0.05)
            self.assertGreaterEqual(app["dragon_x"], app["MIN_X"])
            self.assertLessEqual(app["dragon_x"], app["MAX_X"])
            positions.add(int(app["dragon_x"]))
            facings.add(app["facing"])
        self.assertGreater(max(positions) - min(positions), 100)
        self.assertEqual(facings, {-1, 1})

        app["dragon_x"] = float(app["MIN_X"])
        app["interact"]("fly")
        self.assertEqual(app["facing"], 1)
        app["advance"](app["FLY_TIME"] / 2)
        frame, lift = app["pose"]()
        self.assertIn(frame, app["WINGS"])
        self.assertGreater(lift, 15)
        app["advance"](app["FLY_TIME"])
        self.assertGreater(app["dragon_x"], app["WIDTH"] / 2)
        self.assertEqual(app["pose"]()[1], 0)


if __name__ == "__main__":
    unittest.main()
