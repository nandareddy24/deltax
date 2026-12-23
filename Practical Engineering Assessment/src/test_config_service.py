"""Unit tests for ConfigurationService.

Run from Practical Engineering Assessment/src/:
    python -m unittest -v test_config_service.py

Run from Practical Engineering Assessment/:
    python -m unittest discover -s src -v
"""

import unittest

from config_service import ConfigurationService


class TestConfigurationService(unittest.TestCase):
    """Covers all four methods, all problem rules, and key edge cases."""

    def setUp(self) -> None:
        # Fresh instance per test so tests stay completely independent.
        self.config = ConfigurationService()

    # ------------------------------------------------------------------
    # 1. Basic set & get (problem example)
    # ------------------------------------------------------------------

    def test_set_and_get_basic_values(self) -> None:
        self.config.set("DatabaseTimeout", 30)
        self.config.set("MaxRetryCount", 3)
        self.config.set("FeatureXEnabled", True)

        self.assertEqual(self.config.get("DatabaseTimeout"), 30)
        self.assertEqual(self.config.get("MaxRetryCount"), 3)
        # assertIs confirms True is a bool (not just equal to int 1).
        self.assertIs(self.config.get("FeatureXEnabled"), True)

    # ------------------------------------------------------------------
    # 2. Case-insensitive keys, whitespace & special characters
    # ------------------------------------------------------------------

    def test_case_insensitive_operations(self) -> None:
        self.config.set("DatabaseTimeout", 30)

        for variant in ("databasetimeout", "DATABASETIMEOUT", "DataBaseTimeOut"):
            self.assertTrue(self.config.contains(variant))
            self.assertEqual(self.config.get(variant), 30)

        self.config.set("DATABASETIMEOUT", 60)
        self.assertEqual(self.config.get("databasetimeout"), 60)

        # Removing one variant clears the single entry for every casing.
        self.assertTrue(self.config.remove("databaseTIMEOUT"))
        self.assertFalse(self.config.contains("DatabaseTimeout"))
        self.assertIsNone(self.config.get("DATABASETIMEOUT"))

    def test_unicode_case_folding(self) -> None:
        # German "ß" folds to "ss" with casefold(), unlike lower().
        self.config.set("Straße", "Main Street")
        self.assertTrue(self.config.contains("STRASSE"))
        self.assertEqual(self.config.get("strasse"), "Main Street")
        self.assertTrue(self.config.remove("STRASSE"))

    def test_whitespace_trimmed_on_keys(self) -> None:
        self.config.set("  ApiUrl  ", "https://example.com")
        self.assertTrue(self.config.contains("apiurl"))
        self.assertEqual(self.config.get("\tAPIURL\n"), "https://example.com")
        self.assertTrue(self.config.remove("  APIURL  "))

    def test_special_character_keys(self) -> None:
        for original, variant, value in (
            ("db.host", "DB.HOST", "localhost"),
            ("api-rate-limit", "API-RATE-LIMIT", 100),
            ("MAX_RETRY_COUNT", "max_retry_count", 5),
        ):
            with self.subTest(key=original):
                self.config.set(original, value)
                self.assertTrue(self.config.contains(variant))
                self.assertEqual(self.config.get(variant), value)

    # ------------------------------------------------------------------
    # 3. Updating & removing keys
    # ------------------------------------------------------------------

    def test_update_existing_key_and_change_type(self) -> None:
        self.config.set("Threshold", 10)
        self.assertEqual(self.config.get("Threshold"), 10)

        self.config.set("threshold", 10.5)
        self.assertEqual(self.config.get("THRESHOLD"), 10.5)
        self.assertIsInstance(self.config.get("Threshold"), float)

        self.config.set("THRESHOLD", "disabled")
        self.assertEqual(self.config.get("threshold"), "disabled")

    def test_remove_twice_and_re_add(self) -> None:
        self.config.set("Mode", "dev")
        self.assertTrue(self.config.remove("Mode"))
        self.assertFalse(self.config.remove("Mode"))
        self.assertFalse(self.config.contains("Mode"))

        self.config.set("MODE", "prod")
        self.assertTrue(self.config.contains("mode"))
        self.assertEqual(self.config.get("Mode"), "prod")

    # ------------------------------------------------------------------
    # 4. Missing keys & sentinel default
    # ------------------------------------------------------------------

    def test_missing_key_behavior(self) -> None:
        self.assertIsNone(self.config.get("DoesNotExist"))
        self.assertEqual(self.config.get("DoesNotExist", "fallback"), "fallback")
        self.assertFalse(self.config.contains("DoesNotExist"))
        self.assertFalse(self.config.remove("DoesNotExist"))

    def test_sentinel_distinguishes_missing_from_stored_none(self) -> None:
        sentinel = object()
        self.config.set("ExplicitNone", None)

        self.assertIs(self.config.get("Missing", sentinel), sentinel)
        self.assertIsNone(self.config.get("ExplicitNone", sentinel))

    # ------------------------------------------------------------------
    # 5. Data types & falsy values
    # ------------------------------------------------------------------

    def test_supports_basic_and_collection_types(self) -> None:
        samples = {
            "str_val": "hello",
            "empty_str": "",
            "int_val": 42,
            "int_zero": 0,
            "int_negative": -99,
            "float_val": 3.14,
            "float_zero": 0.0,
            "bool_true": True,
            "bool_false": False,
            "none_val": None,
            "list_val": [1, "two", 3.0],
            "tuple_val": (1, 2, 3),
            "dict_val": {"host": "localhost", "port": 5432},
            "set_val": {"a", "b"},
        }

        for key, value in samples.items():
            self.config.set(key, value)

        for key, expected in samples.items():
            self.assertTrue(self.config.contains(key))
            actual = self.config.get(key)
            self.assertEqual(actual, expected)
            # Check exact type so bool is never confused with int.
            self.assertIs(type(actual), type(expected))

    def test_falsy_values_exist_in_store(self) -> None:
        sentinel = object()
        for key, value in (
            ("none", None),
            ("false", False),
            ("zero", 0),
            ("zero_float", 0.0),
            ("empty_str", ""),
            ("empty_list", []),
            ("empty_dict", {}),
        ):
            self.config.set(key, value)
            self.assertTrue(self.config.contains(key))
            self.assertIsNot(self.config.get(key, sentinel), sentinel)

    # ------------------------------------------------------------------
    # 6. Mutable value isolation (deepcopy)
    # ------------------------------------------------------------------

    def test_mutable_values_are_isolated_from_external_changes(self) -> None:
        regions = ["us-east-1", "us-west-2"]
        nested = {"db": {"port": 5432}}

        self.config.set("Regions", regions)
        self.config.set("Nested", nested)

        # Mutate caller's objects after set().
        regions.append("ap-south-1")
        nested["db"]["port"] = 9999

        # Mutate objects returned by get().
        self.config.get("Regions").clear()
        self.config.get("Nested")["db"]["port"] = 1234

        self.assertEqual(self.config.get("Regions"), ["us-east-1", "us-west-2"])
        self.assertEqual(self.config.get("Nested"), {"db": {"port": 5432}})

    # ------------------------------------------------------------------
    # 7. Invalid inputs & failure safety
    # ------------------------------------------------------------------

    def test_invalid_key_types_raise_type_error(self) -> None:
        for key in (None, 123, 45.6, True, ["key"], {"key": "value"}):
            with self.subTest(key=key):
                with self.assertRaises(TypeError):
                    self.config.set(key, "value")  # type: ignore[arg-type]
                with self.assertRaises(TypeError):
                    self.config.get(key)  # type: ignore[arg-type]
                with self.assertRaises(TypeError):
                    self.config.remove(key)  # type: ignore[arg-type]
                with self.assertRaises(TypeError):
                    self.config.contains(key)  # type: ignore[arg-type]

    def test_empty_or_whitespace_keys_raise_value_error(self) -> None:
        for key in ("", " ", "   ", "\t", "\n", " \t\n "):
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    self.config.set(key, "value")
                with self.assertRaises(ValueError):
                    self.config.get(key)
                with self.assertRaises(ValueError):
                    self.config.remove(key)
                with self.assertRaises(ValueError):
                    self.config.contains(key)

    def test_failed_invalid_key_does_not_alter_existing_data(self) -> None:
        self.config.set("KeepMe", 100)
        with self.assertRaises(ValueError):
            self.config.set("   ", 200)
        with self.assertRaises(TypeError):
            self.config.remove(None)  # type: ignore[arg-type]

        self.assertEqual(self.config.get("keepme"), 100)

    # ------------------------------------------------------------------
    # 8. Instance isolation
    # ------------------------------------------------------------------

    def test_separate_instances_do_not_share_state(self) -> None:
        other = ConfigurationService()
        self.config.set("SharedKey", "instance-1")

        self.assertTrue(self.config.contains("SharedKey"))
        self.assertFalse(other.contains("SharedKey"))
        self.assertIsNone(other.get("SharedKey"))


if __name__ == "__main__":
    unittest.main()
