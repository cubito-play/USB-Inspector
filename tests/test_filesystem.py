import json
import tempfile
import unittest
from pathlib import Path

from usb_inspector.filesystem import analyze_filesystem
from usb_inspector.metadata import read_metadata
from usb_inspector.reports import write_reports


class FilesystemTests(unittest.TestCase):
    def test_analysis_collects_directory_and_file_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            nested = root / "subfolder"
            nested.mkdir()
            file_path = nested / "example.txt"
            file_path.write_text("data", encoding="utf-8")

            result = analyze_filesystem(root)

            self.assertEqual(len(result["directories"]), 1)
            self.assertEqual(len(result["files"]), 1)
            self.assertEqual(result["files"][0]["name"], "example.txt")
            self.assertEqual(result["files"][0]["size_bytes"], 4)
            self.assertFalse(result["files"][0]["is_directory"])
            self.assertEqual(result["errors"], [])

    def test_metadata_does_not_follow_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "target.txt"
            target.write_text("content", encoding="utf-8")
            link = root / "link.txt"
            try:
                link.symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("Symbolic links are unavailable in this environment.")

            metadata = read_metadata(link)

            self.assertEqual(metadata["size_bytes"], 0)

    def test_report_writes_json_and_text(self) -> None:
        report = {
            "generated_at": "2026-01-01T00:00:00+00:00",
            "usb_devices": [],
            "storage": [],
            "filesystem_analyses": [],
        }
        with tempfile.TemporaryDirectory() as temporary:
            json_path, text_path = write_reports(report, temporary)

            self.assertEqual(json.loads(json_path.read_text(encoding="utf-8")), report)
            self.assertIn("USB Inspector", text_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
