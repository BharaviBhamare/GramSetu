
import unittest

from scheme_intelligence.restriction_checker import check_restrictions


class TestRestrictionChecker(unittest.TestCase):

    def test_allowed_user(self):
        profile = {
            "state": "Maharashtra",
            "gender": "female"
        }

        scheme = {
            "restrictions": {
                "excluded_states": ["Gujarat"],
                "excluded_genders": ["male"]
            }
        }

        result = check_restrictions(profile, scheme)

        self.assertTrue(result["allowed"])
        self.assertEqual(result["blocked_reasons"], [])

    def test_excluded_state(self):
        profile = {
            "state": "Gujarat"
        }

        scheme = {
            "restrictions": {
                "excluded_states": ["Gujarat"]
            }
        }

        result = check_restrictions(profile, scheme)

        self.assertFalse(result["allowed"])
        self.assertTrue(result["blocked_reasons"])


if __name__ == "__main__":
    unittest.main()

