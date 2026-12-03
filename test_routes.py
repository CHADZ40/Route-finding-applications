import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from routes import RoadManager
from storage import SAMPLE_MAP, load_roads, save_roads

APP = Path(__file__).resolve().with_name("main.py")


class RouteFinderTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.data = self.folder / "practice.json"

    def menu(self, *answers, use_default=False, exit_code=0):
        command = [sys.executable, "-B", str(APP)]
        if not use_default:
            command.extend(["--data", str(self.data)])
        result = subprocess.run(command, cwd=self.folder, input="\n".join((*answers, "0", "")),
                                text=True, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout

    def test_missing_file_opens_with_empty_list_and_summary(self):
        output = self.menu("1", "6")
        self.assertIn("No roads yet.", output)
        self.assertIn("Open roads: 0 | Closed roads: 0 | Open road distance: 0 km", output)
        self.assertFalse(self.data.exists())

    def test_add_search_and_restart(self):
        self.assertIn("Added road 1.", self.menu("2", "Home", "Park", "2.5", ""))
        output = self.menu("3", "pAr", "3", "Museum")
        self.assertIn("Home - Park  |  2.5 km  |  open", output)
        self.assertIn("No matching roads.", output)

    def test_invalid_edits_preserve_saved_records(self):
        self.menu("2", "Home", "Park", "2.5", "")
        before = self.data.read_bytes()
        cases = [
            (("2", "", "Bay", "1", ""), "Enter a name for each endpoint."),
            (("2", "Pier", "Bay", "-1", ""), "Distance must be a positive, finite number."),
            (("2", "Pier", "Bay", "abc"), "Enter a numeric distance"),
            (("2", "Pier", "Bay", "nan", ""), "Distance must be a positive, finite number."),
            (("2", "Pier", "Bay", "1", "maybe"), "Enter open or closed."),
            (("2", "Bay", "bay", "1", ""), "A road must connect two different places."),
            (("2", "park", "HOME", "1", ""), "A road already connects those places."),
            (("4", "1", "", "", "0", ""), "Distance must be a positive, finite number."),
        ]
        for answers, message in cases:
            with self.subTest(answers=answers):
                self.assertIn(message, self.menu(*answers))
                self.assertEqual(self.data.read_bytes(), before)

    def test_invalid_menu_choice_and_unknown_id(self):
        output = self.menu("9", "4", "abc", "5", "99", "1")
        self.assertIn("Choose one of the menu numbers.", output)
        self.assertIn("Enter a whole number for the road ID.", output)
        self.assertIn("Unknown road ID 99.", output)
        self.assertIn("No roads yet.", output)

    def test_update_survives_restart(self):
        self.menu("2", "Home", "Park", "2.5", "")
        self.assertIn("Updated road 1.", self.menu("4", "1", "", "", "3.5", "closed"))
        self.assertIn("1  Home - Park  |  3.5 km  |  closed", self.menu("1"))

    def test_cancel_then_confirm_deletion(self):
        self.menu("2", "Home", "Park", "2.5", "")
        output = self.menu("5", "1", "", "1")
        self.assertIn("Deletion canceled.", output)
        self.assertIn("Home - Park", output)
        self.assertIn("Deleted road 1.", self.menu("5", "1", "yes"))
        self.assertIn("No roads yet.", self.menu("1"))
        self.assertIn("Added road 2.", self.menu("2", "Bay", "Pier", "1", ""))

    def test_summary_and_route_on_three_roads(self):
        output = self.menu("2", "Home", "School", "3.5", "",
                           "2", "School", "Park", "2", "",
                           "2", "Home", "Park", "8", "closed",
                           "6", "7", "home", "PARK", "8", "Park", "Home")
        self.assertIn("Open roads: 2 | Closed roads: 1 | Open road distance: 5.5 km", output)
        self.assertIn("Home -> School -> Park (5.5 km)", output)
        self.assertIn("Park -> School -> Home (5.5 km)", output)

    def test_sample_route_and_saved_detour(self):
        sample = SAMPLE_MAP.read_bytes()
        initial = self.menu("7", "Home", "Airport", "8", "Home", "Airport", use_default=True)
        self.assertIn("Loaded 17 sample roads.", initial)
        self.assertEqual(initial.count("Home -> School -> Library -> Hospital -> Airport (13.1 km)"), 2)
        self.menu("4", "6", "", "", "", "closed", use_default=True)
        detour = self.menu("7", "Home", "Airport", "8", "Home", "Airport", use_default=True)
        self.assertEqual(detour.count("Home -> School -> Mall -> Hospital -> Airport (13.3 km)"), 2)
        self.assertEqual(SAMPLE_MAP.read_bytes(), sample)

    def test_disconnected_places_and_zero_length_trip(self):
        self.menu("2", "Home", "Park", "2", "closed")
        for choice in ("7", "8"):
            with self.subTest(choice=choice):
                output = self.menu(choice, "Home", "Park", choice, "park", "PARK",
                                   choice, "Home", "Unknown")
                self.assertIn("No open route connects those places.", output)
                self.assertIn("Park (0 km)", output)
                self.assertIn("Both places must appear in the road list.", output)

    def test_damaged_files_are_preserved(self):
        for contents in (b'{"roads":', b'\xff', b'{"roads": {}, "next_id": 1}',
                         b'{"roads": [], "next_id": 0}'):
            with self.subTest(contents=contents):
                self.data.write_bytes(contents)
                self.assertIn("original file was preserved", self.menu(exit_code=1))
                self.assertEqual(self.data.read_bytes(), contents)

    def test_existing_save_keeps_its_ids(self):
        working_file = self.folder / "roads.json"
        data = {"next_id": 25, "roads": [
            {"id": 12, "from": "Bay", "to": "Pier", "distance": 2, "closed": False}
        ]}
        working_file.write_text(json.dumps(data), encoding="utf-8")
        output = self.menu("1", "2", "Bay", "Park", "1", "", use_default=True)
        self.assertIn("12  Bay - Pier", output)
        self.assertIn("Added road 25.", output)
        self.assertEqual([road["id"] for road in json.loads(working_file.read_text())["roads"]], [12, 25])

    def test_failed_save_leaves_menu_data_intact(self):
        self.data = self.folder / "missing-folder" / "practice.json"
        output = self.menu("2", "Bay", "Pier", "1", "", "1")
        self.assertIn("Could not save changes.", output)
        self.assertIn("No roads yet.", output)
        self.assertFalse(self.data.exists())

    def test_save_preserves_external_changes_and_damaged_data(self):
        self.menu("2", "Bay", "Pier", "1", "")
        previous = load_roads(self.data)
        edit = RoadManager(previous.roads, previous.next_id)
        edit.delete(1)

        self.menu("4", "1", "", "", "2", "")
        changed = self.data.read_bytes()
        with self.assertRaisesRegex(ValueError, "changed since you opened"):
            save_roads(self.data, edit, previous)
        self.assertEqual(self.data.read_bytes(), changed)

        self.data.write_bytes(b'{"roads":')
        with self.assertRaisesRegex(ValueError, "original file was preserved"):
            save_roads(self.data, edit, previous)
        self.assertEqual(self.data.read_bytes(), b'{"roads":')


if __name__ == "__main__":
    unittest.main()
