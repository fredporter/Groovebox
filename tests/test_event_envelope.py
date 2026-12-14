import unittest

from app.event_envelope import (
    SNACKBAR_SCHEMA,
    build_snackbar_envelope,
    level_to_type,
    type_to_level,
    with_snackbar,
)


class EventEnvelopeTest(unittest.TestCase):
    def test_level_to_type_mapping(self) -> None:
        self.assertEqual(level_to_type("debug"), "info")
        self.assertEqual(level_to_type("info"), "info")
        self.assertEqual(level_to_type("warn"), "warning")
        self.assertEqual(level_to_type("error"), "error")
        self.assertEqual(level_to_type("WARN"), "warning")
        self.assertEqual(level_to_type("nope"), "info")

    def test_type_to_level_mapping(self) -> None:
        self.assertEqual(type_to_level("info"), "info")
        self.assertEqual(type_to_level("success"), "info")
        self.assertEqual(type_to_level("warning"), "warn")
        self.assertEqual(type_to_level("error"), "error")
        self.assertEqual(type_to_level("nope"), "info")

    def test_builder_derives_missing_counterpart(self) -> None:
        by_level = build_snackbar_envelope(
            "careful",
            source="skill:test",
            module="export",
            level="warn",
            envelope_id="id-1",
            timestamp="2026-12-14T00:00:00+00:00",
        )
        self.assertEqual(by_level["type"], "warning")
        self.assertEqual(by_level["level"], "warn")

        by_type = build_snackbar_envelope(
            "done",
            source="skill:test",
            module="export",
            type="success",
            envelope_id="id-2",
            timestamp="2026-12-14T00:00:00+00:00",
        )
        self.assertEqual(by_type["level"], "info")

    def test_builder_explicit_both_and_defaults(self) -> None:
        envelope = build_snackbar_envelope(
            "done",
            source="skill:groovebox_export_midi",
            module="export",
            level="info",
            type="success",
            tags=["export", "midi"],
            envelope_id="fixed-id",
            timestamp="2026-12-14T00:00:00+00:00",
        )
        self.assertEqual(envelope["schema"], SNACKBAR_SCHEMA)
        self.assertEqual(envelope["id"], "fixed-id")
        self.assertEqual(envelope["timestamp"], "2026-12-14T00:00:00+00:00")
        self.assertEqual(envelope["status"], "pending")
        self.assertEqual(envelope["tags"], ["export", "midi"])

        defaulted = build_snackbar_envelope("hi", source="ui", module="export")
        self.assertEqual(defaulted["type"], "info")
        self.assertEqual(defaulted["level"], "info")
        self.assertTrue(defaulted["id"])
        self.assertIn("+00:00", defaulted["timestamp"])

    def test_with_snackbar_is_additive(self) -> None:
        payload = {"ok": True, "path": "sessions/exports/demo.mid"}
        envelope = build_snackbar_envelope("done", source="skill:test", module="export")
        merged = with_snackbar(payload, envelope)
        self.assertEqual(merged["path"], payload["path"])
        self.assertEqual(merged["snackbar"], envelope)
        self.assertNotIn("snackbar", payload)
