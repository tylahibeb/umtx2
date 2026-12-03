#!/usr/bin/env python3
"""Offline regressions for optional versions in the Payload Manager catalog."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from test_firmware_compatibility import load_updater_functions


class CatalogVersionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.output = Path(self.temporary.name) / "payloads.json"
        self.load_metadata = Mock(return_value={})
        self.helpers = load_updater_functions(
            ["build_catalog_item", "include_payload_in_catalog", "generate_custom_catalog"],
            {
                "load_metadata": self.load_metadata,
                "derive_gh_pages_base_url": Mock(return_value="https://example.test/host/"),
                "categorize_description": Mock(return_value="Hack"),
                "CUSTOM_CATALOG_NAME": "Test Host",
            },
        )
        self.generate = self.helpers["generate_custom_catalog"]
        self.payload = {
            "id": "kstuff-test",
            "displayTitle": "kstuff (experimental)",
            "description": "User-supplied test builds",
            "sourceType": "direct",
            "versions": [
                {
                    "version": version,
                    "fileName": filename,
                    "filePath": f"payloads/kstuff-test/{version}/{filename}",
                    "downloadUrl": "",
                    "hash": digest * 64,
                    "isDefault": is_default,
                    "isPreRelease": True,
                }
                for version, filename, digest, is_default in [
                    ("1.13-test8", "original.elf", "a", True),
                    ("1.15-test3", "test3.elf", "b", False),
                    ("1.15-test6-stable", "test6-stable.elf", "c", False),
                ]
            ],
        }

    def read_catalog(self):
        return json.loads(self.output.read_text())

    def test_existing_payloads_export_only_the_unchanged_default(self):
        for extra_config in ({}, {"catalogVersions": []}):
            with self.subTest(extra_config=extra_config):
                payload = dict(self.payload, **extra_config)
                self.assertEqual(self.generate([payload], self.output), 1)
                expected = self.helpers["build_catalog_item"](
                    payload, payload["versions"][0], "https://example.test/host/"
                )
                self.assertEqual(self.read_catalog()["payloads"], [expected])

    def test_selected_versions_are_flat_entries_without_changing_defaults(self):
        self.payload["catalogVersions"] = ["1.15-test3", "1.15-test6-stable"]
        original = deepcopy(self.payload)
        self.assertEqual(self.generate([self.payload], self.output), 3)
        catalog = self.read_catalog()
        self.assertEqual(list(catalog), ["name", "payloads"])
        self.assertEqual([item["name"] for item in catalog["payloads"]], [
            "kstuff (experimental)",
            "kstuff (experimental) — 1.15-test3",
            "kstuff (experimental) — 1.15-test6-stable",
        ])
        self.assertEqual([item["filename"] for item in catalog["payloads"]], [
            "original.elf", "test3.elf", "test6-stable.elf",
        ])
        extra = catalog["payloads"][2]
        self.assertEqual(extra["version"], "1.15-test6-stable")
        self.assertEqual(extra["checksum"], "c" * 64)
        self.assertEqual(extra["url"],
                         "https://example.test/host/payloads/kstuff-test/1.15-test6-stable/test6-stable.elf")
        self.assertNotIn("versions", extra)
        self.assertEqual(self.payload, original)

    def test_requested_default_is_not_exported_twice(self):
        self.payload["catalogVersions"] = ["1.13-test8", "1.15-test3"]
        self.assertEqual(self.generate([self.payload], self.output), 2)
        self.assertEqual([item["version"] for item in self.read_catalog()["payloads"]],
                         ["1.13-test8", "1.15-test3"])

    def test_first_version_fallback_is_also_deduplicated(self):
        for version in self.payload["versions"]:
            version["isDefault"] = False
        self.payload["catalogVersions"] = ["1.13-test8", "1.15-test3"]
        self.assertEqual(self.generate([self.payload], self.output), 2)
        self.assertEqual(self.read_catalog()["payloads"][0]["name"], "kstuff (experimental)")

    def test_explicitly_requested_default_must_be_usable(self):
        self.payload["catalogVersions"] = ["1.13-test8"]
        self.payload["versions"][0]["fileName"] = ""
        self.output.write_text("previous catalog")
        with self.assertRaisesRegex(ValueError, "kstuff-test version 1.13-test8"):
            self.generate([self.payload], self.output)
        self.assertEqual(self.output.read_text(), "previous catalog")

    def test_standalone_builder_uses_metadata_and_preserves_upstream_urls(self):
        versions = self.payload.pop("versions")
        versions[1]["downloadUrl"] = "https://example.test/releases/test3.elf"
        self.load_metadata.return_value = {"versions": versions}
        self.payload["catalogVersions"] = ["1.15-test3"]
        self.assertEqual(self.generate([self.payload], self.output), 2)
        self.load_metadata.assert_called_once_with("kstuff-test")
        self.assertEqual(self.read_catalog()["payloads"][1]["url"],
                         "https://example.test/releases/test3.elf")

    def test_invalid_configuration_keeps_the_previous_catalog(self):
        invalid = [None, "1.15-test3", 3, {}, ("1.15-test3",),
                   [None], [3], [""], [" "], [" 1.15-test3"],
                   ["1.15-test3\n"], ["1.15-test3", "1.15-test3"]]
        self.output.write_text("previous catalog")
        for versions in invalid:
            with self.subTest(versions=versions):
                self.payload["catalogVersions"] = versions
                with self.assertRaisesRegex(ValueError, "catalogVersions.*kstuff-test"):
                    self.generate([self.payload], self.output)
                self.assertEqual(self.output.read_text(), "previous catalog")

    def test_missing_requested_version_keeps_the_previous_catalog(self):
        self.output.write_text("previous catalog")
        self.payload["catalogVersions"] = ["1.15-missing"]
        for versions in (self.payload["versions"], []):
            with self.subTest(versions=versions):
                payload = dict(self.payload, versions=versions)
                with self.assertRaisesRegex(ValueError, "kstuff-test: 1.15-missing"):
                    self.generate([payload], self.output)
                self.assertEqual(self.output.read_text(), "previous catalog")

    def test_unusable_requested_version_is_not_silently_skipped(self):
        self.payload["catalogVersions"] = ["1.15-test3"]
        self.output.write_text("previous catalog")
        for field in ("fileName", "filePath"):
            with self.subTest(field=field):
                payload = deepcopy(self.payload)
                payload["versions"][1][field] = ""
                with self.assertRaisesRegex(ValueError, "kstuff-test version 1.15-test3"):
                    self.generate([payload], self.output)
                self.assertEqual(self.output.read_text(), "previous catalog")

    def test_hidden_payloads_and_custom_actions_stay_out_of_catalog(self):
        for options in ({"willHideEveryTime": True}, {"sourceType": "custom"}):
            with self.subTest(options=options):
                payload = dict(self.payload, catalogVersions=["1.15-test3"], **options)
                self.assertEqual(self.generate([payload], self.output), 0)
                self.assertEqual(self.read_catalog()["payloads"], [])
        self.load_metadata.assert_not_called()


if __name__ == "__main__":
    unittest.main()
