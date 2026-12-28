import json
import unittest
from copy import deepcopy

from select_furniture import DETAIL_SHOTS, select_fixtures, selection_from_issue


COMMIT = "a" * 40
OWNER = "sanato-nb"


def request():
    return {
        "repository": {"full_name": f"{OWNER}/Minecraft_Furniture_Style_Research"},
        "action": "opened",
        "sender": {"login": OWNER},
        "issue": {
            "title": "[Furniture Capture] RW-335 east/west F2",
            "user": {"login": OWNER},
            "body": json.dumps({"fixture": "small_blue_lamp_detail", "commit": COMMIT}),
        },
    }


class CaptureRequestTests(unittest.TestCase):
    def test_bench_detail_request_selects_both_holds_east_and_west(self):
        event = request()
        event["issue"]["title"] = "[Furniture Capture] Rosewood benches detail"
        event["issue"]["body"] = json.dumps({"fixture": "rosewood_bench_detail", "commit": COMMIT})
        self.assertEqual(select_fixtures(selection_from_issue(event, COMMIT)), ("rw_118", "rw_211"))
        for fixture in ("rw_118", "rw_211"):
            self.assertEqual(DETAIL_SHOTS[fixture][1], ("east", "west"))
        self.assertEqual(select_fixtures("detail_review"), ("chrome_sink", "small_blue_lamp"))

    def test_bench_request_selects_only_the_nine_approved_benches(self):
        event = request()
        event["issue"]["title"] = "[Furniture Capture] Rosewood benches 9"
        event["issue"]["body"] = json.dumps({"fixture": "rosewood_benches_09", "commit": COMMIT})
        selection = selection_from_issue(event, COMMIT)
        self.assertEqual(select_fixtures(selection), (
            "rw_020", "rw_072", "rw_118", "rw_211", "rw_221",
            "rw_266", "rw_278", "rw_355", "rw_364",
        ))

    def test_lamp_request_selects_only_east_and_west(self):
        selection = selection_from_issue(request(), COMMIT)
        self.assertEqual(select_fixtures(selection), ("small_blue_lamp",))
        self.assertEqual(DETAIL_SHOTS["small_blue_lamp"][1], ("east", "west"))

    def test_wrong_repository_actor_author_event_or_title_is_rejected(self):
        cases = (
            (("repository", "full_name"), "third-party/other"),
            (("sender", "login"), "third-party"),
            (("issue", "user", "login"), "third-party"),
            (("action",), "edited"),
            (("issue", "title"), "[Furniture F2] 123/1"),
        )
        for keys, value in cases:
            with self.subTest(keys=keys):
                event = deepcopy(request())
                entry = event
                for key in keys[:-1]:
                    entry = entry[key]
                entry[keys[-1]] = value
                with self.assertRaises(ValueError):
                    selection_from_issue(event, COMMIT)

    def test_rejects_stale_commit_and_extra_fields(self):
        event = request()
        with self.assertRaises(ValueError):
            selection_from_issue(event, "b" * 40)
        event["issue"]["body"] = json.dumps(
            {"fixture": "small_blue_lamp_detail", "commit": COMMIT, "command": "untrusted"}
        )
        with self.assertRaises(ValueError):
            selection_from_issue(event, COMMIT)

    def test_rw211_detail_issue_selects_only_the_two_log_ends(self):
        event = request()
        event["issue"]["body"] = json.dumps({"fixture": "rw_211_detail", "commit": COMMIT})
        self.assertEqual(select_fixtures(selection_from_issue(event, COMMIT)), ("rw_211",))
        self.assertEqual(DETAIL_SHOTS["rw_211"][1], ("east", "west"))

    def test_invalid_fixture_cannot_enter_the_capture_matrix(self):
        event = request()
        event["issue"]["body"] = json.dumps({"fixture": "small_blue_lamp\nprofile=standard", "commit": COMMIT})
        with self.assertRaises(ValueError):
            select_fixtures(selection_from_issue(event, COMMIT))


if __name__ == "__main__":
    unittest.main()
