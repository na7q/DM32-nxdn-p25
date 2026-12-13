# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from tools.clone_settings import ENUMS, LIMITS, read_preferences, restore


class Link:
    def __init__(self):
        self.values = dict.fromkeys(LIMITS, 0)
        self.board = "DM-32UV"
        self.values["theme"] = 0
        self.writes = []
        self.fail_on = None

    def version(self):
        return {"board": self.board}

    def view(self, sections):
        assert sections == ["features", "storage"]
        result = {"set.ref_trim": "23", "set.mic_gain": "7"}
        for name, value in self.values.items():
            if name == "theme":
                result["settings.theme"] = str(value)
                continue
            result["set." + name] = (ENUMS[name][value] if name in ENUMS else
                                     "codeplug" if name == "reply_s" and value == 255 else str(value))
        return result

    def setting(self, key, value):
        if key == 39:
            key = "theme"
        elif key == "theme":
            raise KeyError("Legacy client accepts the numeric theme ID only")
        if key == self.fail_on:
            raise OSError("Cable disconnected")
        self.values[key] = value
        self.writes.append(key)


class ProfileTest(unittest.TestCase):
    def test_round_trip_and_resume(self):
        source, target = Link(), Link()
        source.values.update(theme=2, vox=1, vox_level=7, reply_s=255, bcl=2, scan_resume=1, rx_save=6)
        profile = read_preferences(source)
        self.assertNotIn("ref_trim", profile)
        target.fail_on = "reply_s"
        with self.assertRaises(OSError):
            restore(target, profile)
        self.assertEqual(target.values["vox"], 0)
        target.fail_on = None
        restore(target, profile)
        self.assertEqual(read_preferences(target), profile)
        self.assertEqual(target.writes[-1], "vox")
        self.assertEqual(target.writes.count("bcl"), 1)
        writes = target.writes.copy()
        restore(target, profile)
        self.assertEqual(target.writes, writes)

    def test_night_green(self):
        source, target = Link(), Link()
        source.values["theme"] = 5
        profile = read_preferences(source)
        restore(target, profile)
        self.assertEqual(target.values["theme"], 5)
        with self.assertRaises(ValueError):
            restore(target, dict(profile, theme=6))
        self.assertEqual(target.writes, ["theme"])

    def test_rejects_wrong_board_and_damaged_profiles_before_writing(self):
        target = Link()
        profile = read_preferences(target)
        for bad in ({}, dict(profile, ref_trim=200), dict(profile, vox_level=True), dict(profile, reply_s=90), dict(profile, rx_save=7)):
            with self.assertRaises(ValueError):
                restore(target, bad)
        target.board = "DM-36"
        with self.assertRaises(ValueError):
            restore(target, profile)
        self.assertEqual(target.writes, [])
