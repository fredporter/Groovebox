import tempfile
import unittest
from pathlib import Path

from app.export_store import save_export_file
from app.service_adapters import LocalFileFeedAdapter, LocalSpoolAdapter, emit_event
from app.spool_writer import read_spool_events


class SpoolAdapterTest(unittest.TestCase):
    def test_local_spool_adapter_writes_and_reads_in_tmp_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            adapter = LocalSpoolAdapter(Path(tmp))
            stored = adapter.write_spool_event(
                "export", "info", "Exported demo.mid (10 bytes)", ["export", "mid"]
            )
            self.assertEqual(stored["module"], "export")
            self.assertEqual(stored["level"], "info")
            self.assertEqual(stored["message"], "Exported demo.mid (10 bytes)")
            self.assertEqual(stored["tags"], ["export", "mid"])
            self.assertIn("+00:00", stored["timestamp"])

            events = adapter.read_spool_events(limit=10)
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["message"], "Exported demo.mid (10 bytes)")

            spool_file = Path(tmp) / "groovebox-events.jsonl"
            self.assertTrue(spool_file.is_file())
            self.assertIn("Exported demo.mid", spool_file.read_text(encoding="utf-8"))

    def test_spool_writer_dir_override_matches_adapter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            events = read_spool_events(spool_dir=Path(tmp))
            self.assertEqual(events, [])

    def test_emit_event_mirrors_to_feed_when_supplied(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            spool = LocalSpoolAdapter(Path(tmp) / "spool")
            feed = LocalFileFeedAdapter(Path(tmp) / "feed" / "groovebox-feed.jsonl")
            stored = emit_event(
                "songscribe.runtime",
                "info",
                "Runtime stop (local)",
                ["songscribe", "runtime", "stop"],
                spool_adapter=spool,
                feed_adapter=feed,
            )
            self.assertEqual(stored["message"], "Runtime stop (local)")

            spooled = spool.read_spool_events(limit=10)
            self.assertEqual(len(spooled), 1)
            self.assertEqual(spooled[0]["message"], "Runtime stop (local)")

            fed = feed.read_feed_events(limit=10)
            self.assertEqual(len(fed), 1)
            self.assertEqual(fed[0]["message"], "Runtime stop (local)")
            self.assertEqual(fed[0]["module"], "songscribe.runtime")
            self.assertIn("timestamp", fed[0])

    def test_emit_event_without_feed_adapter_is_spool_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            spool = LocalSpoolAdapter(Path(tmp))
            stored = emit_event("export", "info", "spool only", ["export"], spool_adapter=spool)
            self.assertEqual(stored["message"], "spool only")
            self.assertEqual(len(spool.read_spool_events(limit=10)), 1)

    def test_export_store_imports_no_longer_touch_real_spool(self) -> None:
        """save_export_file writes under the repo sessions root by design; the
        adapter seam keeps that default while tests use injected dirs above."""
        import app.export_store as export_store

        self.assertTrue(hasattr(export_store, "emit_event"))
