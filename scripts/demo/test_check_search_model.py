"""Offline checks: reject unsafe DB targets and avoid claiming success with substitute models."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

import check_search_model as check


def reply(body, status=200):
    response = Mock(status_code=status)
    response.json.return_value = body
    return response


class SearchModelCheckTests(unittest.TestCase):
    def test_long_object_keys_round_trip_through_short_disk_paths_and_worker(self):
        from uuid import uuid4

        import local_worker
        from api.library.repository import attempt_keys

        with tempfile.TemporaryDirectory(prefix="pe-short-") as directory:
            # Reproduce the long checkout path without requiring long-path support in Windows.
            parent = Path(directory) / ("r" * max(1, 170 - len(directory) - 1))
            storage = check.disk_storage(parent)
            original, thumbnail = attempt_keys(uuid4(), uuid4(), uuid4(), "bien_nha_trang.jpg")
            self.assertGreater(len(str(parent / original)), 260)
            for key in (original, thumbnail):
                storage.put(key, io.BytesIO(b"test-image"), "image/jpeg")
                self.assertLess(len(str(storage.path(key))), 260)
                self.assertEqual(storage.path(key).read_bytes(), b"test-image")

            def inspect_reader(storage_root):
                reader = local_worker.DiskReader(storage_root)
                self.assertEqual(reader.read(original, 1024), b"test-image")
                self.assertEqual(reader.read(thumbnail, 1024), b"test-image")

            with (
                patch.object(local_worker, "DiskReader", local_worker.DiskReader),
                patch.object(local_worker, "main", side_effect=inspect_reader),
            ):
                check.run_worker(parent)
            storage.delete(original)
            self.assertFalse(storage.path(original).exists())

    def test_short_storage_paths_still_reject_directory_escape(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            self.assertRaisesRegex(check.CheckError, "escapes"),
        ):
            check.storage_path(directory, "../outside.jpg")

    def test_failure_details_do_not_include_exception_message(self):
        try:
            raise ValueError("private-secret")
        except ValueError as error:
            detail = check.failure_detail(error)
        self.assertEqual(detail["exceptionType"], "ValueError")
        self.assertTrue(detail["frames"])
        self.assertNotIn("private-secret", json.dumps(detail))

    def test_refuses_other_database_container_or_port(self):
        original = {
            "container": "group10-phuc-test-db",
            "database": "group10_test",
            "port": 55432,
            "password": "local-only",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "connection.json"
            for change in (
                {"database": "postgres"},
                {"port": 5432},
                {"container": "other"},
            ):
                with self.subTest(change=change):
                    path.write_text(json.dumps(original | change), encoding="utf-8")
                    with self.assertRaises(check.CheckError):
                        check.read_config(path)

    def test_rejects_fixture_model_even_with_valid_token_count(self):
        model = Mock()
        model.post.return_value = reply(
            {"model": "PE-Core-L14-336", "revision": "fixture-colors-v1", "tokenCount": 32}
        )
        with self.assertRaisesRegex(check.CheckError, "identity/revision"):
            check.model_count(model, "cat")

    def test_rejects_33_token_search_if_api_accepts_it(self):
        api, model = Mock(), Mock()
        model.post.side_effect = [
            reply({"model": "PE-Core-L14-336", "revision": check.REVISION, "tokenCount": n}) for n in (32, 33)
        ]
        api.post.return_value = reply({})
        with self.assertRaisesRegex(check.CheckError, "33-token"):
            check.check_tokens(api, {}, model)

    def test_rejects_waterfall_ranking_above_sea(self):
        api, worker = Mock(), Mock()
        worker.poll.return_value = None
        api.post.side_effect = [
            reply({}),
            reply(
                {
                    "items": [{"photoId": "fall"}, {"photoId": "sea"}],
                    "total": 2,
                    "nextOffset": None,
                }
            ),
        ]
        api.put.side_effect = [
            reply({"photo": {"photoId": "sea"}}),
            reply({"photo": {"photoId": "fall"}}),
        ]
        api.get.return_value = reply(
            {
                "metadataStatus": "SUCCEEDED",
                "ocrStatus": "SUCCEEDED",
                "embeddingStatus": "SUCCEEDED",
            }
        )
        with self.assertRaisesRegex(check.CheckError, "waterfall ranks"):
            check.check_content(api, {}, worker, 1)

    def test_connection_failure_is_blocked_and_exception_secrets_are_not_saved(self):
        import api.main  # noqa: F401 - initialize the module before replacing its HTTP dependency.
        import httpx

        conf = {
            "container": "group10-phuc-test-db",
            "database": "group10_test",
            "port": 55432,
            "password": "private-secret",
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = io.StringIO()
            with (
                patch.object(check, "ROOT", root),
                patch.object(check, "read_config", return_value=conf),
                patch("httpx.Client", side_effect=httpx.ConnectError("private-secret")),
                redirect_stdout(output),
            ):
                code = check.execute(Path("unused"), Path("unused"), 1)
            self.assertEqual(code, 1)
            report = json.loads(
                next(root.glob("demo/private/pe-core-check/*/results.json")).read_text(encoding="utf-8")
            )
            self.assertEqual(report["verified"], [])
            self.assertEqual([case["result"] for case in report["cases"]], ["Blocked", "Blocked"])
            self.assertNotIn("private-secret", json.dumps(report) + output.getvalue())
            self.assertFalse(report["databaseRemoved"])


if __name__ == "__main__":
    unittest.main()
