"""Pruebas aisladas de clasificación de excepciones para el harness F-A/F-B.

No carga el motor baseline, no importa NumPy/SoundFile y no procesa audio.
Ejecutar con: python -m unittest discover -s HARNESS_F_AB_V3/tests -v
"""
from __future__ import annotations

import ast
import inspect
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
HARNESS_DIR = ROOT / "HARNESS_F_AB_V3"
sys.path.insert(0, str(HARNESS_DIR))

import harness_f_ab_v3 as harness  # noqa: E402


class FakeArray:
    def __init__(self) -> None:
        self.shape = (1,)
        self.dtype = "float32"
        self.nbytes = 4
        self.base = None


class FakeMemmap(FakeArray):
    _mmap = None


class FakeNumpy:
    ndarray = FakeArray
    memmap = FakeMemmap


class FakeSoundFile:
    def __init__(self) -> None:
        self.name = "fake-input.wav"
        self.closed = False

    def close(self) -> None:
        self.closed = True


class FakeSoundFileWithCaughtCloseException:
    def __init__(self) -> None:
        self.name = "fake-close-error.wav"
        self.closed = False

    def close(self) -> None:
        try:
            raise OSError("fake close diagnostic")
        except OSError:
            self.closed = True
            return None


class FakeFramePlan:
    def __init__(self) -> None:
        self.window = FakeArray()
        self.win_sq = FakeArray()


class FakeOlaStream:
    def __init__(self) -> None:
        self.carry_y = FakeArray()
        self.carry_w = FakeArray()

    def push(self) -> None:
        return None

    def flush(self) -> None:
        return None


class FakeOlaStreamWithCaughtNone:
    def __init__(self) -> None:
        self.carry_y = FakeArray()
        self.carry_w = FakeArray()

    def push(self) -> None:
        try:
            raise StopIteration("diagnóstico antes de retorno None")
        except StopIteration:
            return None

    def flush(self) -> None:
        return None


class FakeSisrAccum:
    def __init__(self) -> None:
        self.n = FakeArray()
        self.se = FakeArray()
        self.sr = FakeArray()
        self.see = FakeArray()
        self.srr = FakeArray()
        self.ser = FakeArray()


class FakePearsonAccum:
    def __init__(self) -> None:
        pass


class FakeOnsetAccum:
    def __init__(self) -> None:
        pass


class FakeBandAccum:
    def __init__(self) -> None:
        self.energy = FakeArray()


def expected_result() -> dict[str, object]:
    return {
        "branch": "normal",
        "consensus_method": "magnitudes_first",
        "n_frames": 1,
        "reconstruction": {
            "metric": "fake",
            "value_db": 0.0,
            "rms_error": 0.0,
            "n_samples": 2,
            "method": "fake",
        },
    }


def fake_run_processing() -> dict[str, object]:
    return expected_result()


def fake_read_span() -> FakeArray:
    return FakeArray()


def fake_stft_span() -> FakeArray:
    return FakeArray()


def fake_consensus() -> FakeArray:
    return FakeArray()


def fake_apply_mask() -> tuple[FakeArray, FakeArray, dict[str, object]]:
    return FakeArray(), FakeArray(), {}


def fake_engine(run_processing=fake_run_processing):
    engine = SimpleNamespace(
        run_processing=run_processing,
        read_span=fake_read_span,
        stft_span=fake_stft_span,
        consensus=fake_consensus,
        apply_mask=fake_apply_mask,
        FramePlan=FakeFramePlan,
        OlaStream=FakeOlaStream,
        SisrAccum=FakeSisrAccum,
        PearsonAccum=FakePearsonAccum,
        OnsetAccum=FakeOnsetAccum,
        BandAccum=FakeBandAccum,
    )
    sf = SimpleNamespace(SoundFile=FakeSoundFile)
    return engine, sf


def run_fake_processing(tracker: harness.ResourceTracker, engine) -> object:
    tracker.current_pass = 1
    tracker.coverage[1] = harness.Counter()
    tracker.processing_returns[1] = 0
    tracker.processing_exceptions[1] = 0
    tracker.processing_outcomes[1] = {"status": "NOT_STARTED"}
    trace, _availability = harness.build_trace(engine, SimpleNamespace(SoundFile=FakeSoundFile), tracker)
    if sys.gettrace() is not None:
        raise AssertionError("La prueba requiere un hilo sin tracer previo")
    try:
        sys.settrace(trace)
        return engine.run_processing()
    finally:
        sys.settrace(None)
        tracker.finalize_pass_observation(1)


class ExceptionClassificationTests(unittest.TestCase):
    def make_tracker(self) -> harness.ResourceTracker:
        return harness.ResourceTracker(FakeNumpy, SimpleNamespace(SoundFile=FakeSoundFile), 1)

    def test_captured_stopiteration_is_diagnostic_and_json_persists_context(self) -> None:
        def caught_stop_iteration():
            try:
                raise StopIteration("fin esperado del iterador")
            except StopIteration:
                return expected_result()

        tracker = self.make_tracker()
        engine, _sf = fake_engine(caught_stop_iteration)
        run_fake_processing(tracker, engine)

        diagnostics = [event for event in tracker.events if event["event"] == "trace_exception"]
        self.assertEqual(len(diagnostics), 1)
        diagnostic = diagnostics[0]
        self.assertEqual(diagnostic["type"], "StopIteration")
        self.assertEqual(diagnostic["message"], "fin esperado del iterador")
        self.assertEqual(diagnostic["pass_id"], 1)
        self.assertEqual(diagnostic["function"], "run_processing")
        self.assertEqual(diagnostic["classification"], "captured_then_expected_return")
        self.assertEqual(diagnostic["location"]["function"], "ExceptionClassificationTests.test_captured_stopiteration_is_diagnostic_and_json_persists_context.<locals>.caught_stop_iteration")
        self.assertIsInstance(diagnostic["location"]["line"], int)
        self.assertEqual(tracker.errors, [])
        self.assertEqual(tracker.processing_exceptions[1], 1)
        self.assertEqual(tracker.processing_returns[1], 1)
        self.assertEqual(tracker.processing_outcomes[1]["status"], "RETURNED_EXPECTED")

        persisted = json.loads(json.dumps({"events": tracker.events}, ensure_ascii=False))
        saved = next(event for event in persisted["events"] if event["event"] == "trace_exception")
        self.assertEqual(saved["type"], "StopIteration")
        self.assertEqual(saved["pass_id"], 1)
        self.assertIn("line", saved["location"])
        self.assertEqual(saved["classification"], "captured_then_expected_return")

    def test_exception_escaping_run_processing_is_fatal(self) -> None:
        def escaped():
            raise RuntimeError("escapó del procesamiento")

        tracker = self.make_tracker()
        engine, _sf = fake_engine(escaped)
        with self.assertRaisesRegex(RuntimeError, "escapó del procesamiento"):
            run_fake_processing(tracker, engine)

        diagnostic = next(event for event in tracker.events if event["event"] == "trace_exception")
        self.assertEqual(diagnostic["classification"], "escaped_from_run_processing")
        self.assertEqual(tracker.processing_outcomes[1]["status"], "ESCAPED_EXCEPTION")
        self.assertTrue(any(error.get("source") == "engine" for error in tracker.errors))
        self.assertEqual(tracker.processing_returns[1], 0)

    def test_unreliable_escape_distinction_remains_unknown(self) -> None:
        def escaped():
            raise RuntimeError("resultado ambiguo para el clasificador")

        tracker = self.make_tracker()
        engine, _sf = fake_engine(escaped)
        with patch.object(harness, "frame_return_opcode", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "resultado ambiguo"):
                run_fake_processing(tracker, engine)

        diagnostic = next(event for event in tracker.events if event["event"] == "trace_exception")
        self.assertEqual(diagnostic["classification"], "unknown_return_outcome")
        self.assertEqual(tracker.processing_outcomes[1]["status"], "UNKNOWN")
        self.assertTrue(any(error.get("source") == "trace_classifier" for error in tracker.errors))

    def test_unexpected_and_incomplete_returns_are_fatal(self) -> None:
        cases = (
            ("unexpected", lambda: ["not a result dict"], "UNEXPECTED_RETURN"),
            (
                "incomplete",
                lambda: {
                    "branch": "normal",
                    "consensus_method": "magnitudes_first",
                    "n_frames": 1,
                    "reconstruction": {"metric": "fake"},
                },
                "INCOMPLETE_RESULT",
            ),
        )
        for label, result_factory, expected_status in cases:
            with self.subTest(label=label):
                def wrong_result():
                    return result_factory()

                tracker = self.make_tracker()
                engine, _sf = fake_engine(wrong_result)
                run_fake_processing(tracker, engine)
                self.assertEqual(tracker.processing_outcomes[1]["status"], expected_status)
                self.assertTrue(tracker.errors)
                self.assertEqual(tracker.processing_returns[1], 0)

    def test_captured_exception_with_incomplete_dict_is_still_blocked(self) -> None:
        def caught_then_incomplete():
            try:
                raise StopIteration("retorno incompleto")
            except StopIteration:
                return {
                    "branch": "normal",
                    "consensus_method": "magnitudes_first",
                    "n_frames": 1,
                    "reconstruction": {"metric": "fake"},
                }

        tracker = self.make_tracker()
        engine, _sf = fake_engine(caught_then_incomplete)
        run_fake_processing(tracker, engine)
        diagnostic = next(event for event in tracker.events if event["event"] == "trace_exception")
        self.assertEqual(diagnostic["classification"], "captured_then_unexpected_return")
        self.assertEqual(tracker.processing_outcomes[1]["status"], "INCOMPLETE_RESULT")
        self.assertTrue(tracker.errors)
        self.assertEqual(tracker.processing_returns[1], 0)

    def test_incomplete_return_cannot_produce_functional_pass(self) -> None:
        checks = [{"status": "PASS_LIMITED"}, {"status": "PASS_LIMITED"}]
        reports = [
            {"processing_outcome": {"status": "RETURNED_EXPECTED"}},
            {"processing_outcome": {"status": "INCOMPLETE_RESULT"}},
        ]
        self.assertEqual(harness.aggregate_functional_status(checks, reports), "UNKNOWN")
        reports[1]["processing_outcome"]["status"] = "RETURNED_EXPECTED"
        self.assertEqual(harness.aggregate_functional_status(checks, reports), "PASS_LIMITED")

    def test_caught_exception_in_array_target_uses_its_expected_return(self) -> None:
        def caught_array_exception():
            try:
                raise StopIteration("diagnóstico local")
            except StopIteration:
                return FakeArray()

        tracker = self.make_tracker()
        tracker.current_pass = 1
        tracker.in_processing = True
        engine, sf = fake_engine()
        engine.read_span = caught_array_exception
        trace, _availability = harness.build_trace(engine, sf, tracker)
        try:
            sys.settrace(trace)
            engine.read_span()
        finally:
            sys.settrace(None)
            tracker.in_processing = False

        diagnostic = next(event for event in tracker.events if event["event"] == "trace_exception")
        self.assertEqual(diagnostic["function"], "read_span")
        self.assertEqual(diagnostic["classification"], "captured_then_expected_return")
        self.assertEqual(tracker.errors, [])
        self.assertEqual(tracker.coverage[1]["read_span"], 1)

    def test_caught_exception_in_none_return_method_uses_return_opcode(self) -> None:
        tracker = self.make_tracker()
        tracker.current_pass = 1
        tracker.in_processing = True
        engine, sf = fake_engine()
        engine.OlaStream = FakeOlaStreamWithCaughtNone
        stream = FakeOlaStreamWithCaughtNone()
        trace, _availability = harness.build_trace(engine, sf, tracker)
        try:
            sys.settrace(trace)
            stream.push()
        finally:
            sys.settrace(None)
            tracker.in_processing = False

        diagnostic = next(event for event in tracker.events if event["event"] == "trace_exception")
        self.assertEqual(diagnostic["function"], "OlaStream.push")
        self.assertEqual(diagnostic["classification"], "captured_then_expected_return")
        self.assertEqual(tracker.errors, [])

    def test_soundfile_close_exception_is_logged_and_blocks_fb_pass(self) -> None:
        tracker = self.make_tracker()
        tracker.current_pass = 1
        tracker.in_processing = True
        engine, _default_sf = fake_engine()
        sf = SimpleNamespace(SoundFile=FakeSoundFileWithCaughtCloseException)
        handle = sf.SoundFile()
        handle_number = tracker.capture(handle, "SoundFile", "soundfile_handle", path=handle.name)
        trace, availability = harness.build_trace(engine, sf, tracker)
        if sys.gettrace() is not None:
            raise AssertionError("La prueba requiere un hilo sin tracer previo")
        try:
            sys.settrace(trace)
            handle.close()
        finally:
            sys.settrace(None)
            tracker.in_processing = False

        close_exception = next(
            event for event in tracker.events if event["event"] == "soundfile_close_exception"
        )
        diagnostic = next(
            event for event in tracker.events if event["event"] == "trace_exception"
        )
        self.assertEqual(close_exception["pass_id"], 1)
        self.assertEqual(close_exception["number"], handle_number)
        self.assertEqual(close_exception["trace_event_sequence"], diagnostic["sequence"])
        self.assertEqual(diagnostic["type"], "OSError")
        self.assertEqual(diagnostic["message"], "fake close diagnostic")
        self.assertEqual(diagnostic["classification"], "captured_then_expected_return")
        returned_after_exception = next(
            event for event in tracker.events
            if event["event"] == "soundfile_close_return_after_exception"
        )
        self.assertTrue(returned_after_exception["closed"])
        self.assertEqual(returned_after_exception["number"], handle_number)
        self.assertEqual(tracker.errors, [])

        handle = None
        snapshots = [
            tracker.snapshot(1, "fake_close_exception"),
            {"pass": 2, "objects": []},
        ]
        tracker.chain_groups.extend([
            {"pass": 1, "complete": True},
            {"pass": 2, "complete": True},
        ])
        for pass_id in (1, 2):
            tracker.processing_returns[pass_id] = 1
            tracker.processing_outcomes[pass_id] = {"status": "RETURNED_EXPECTED"}
            for index in range(3):
                tracker.event(
                    "soundfile_close_return",
                    pass_id=pass_id,
                    number=pass_id * 10 + index,
                    closed=True,
                    state_error=None,
                )

        verdicts = harness.classify_verdicts(
            snapshots,
            [{"complete": True}, {"complete": True}],
            availability,
            tracker,
            {"status": "PASS_LIMITED"},
        )
        self.assertEqual(verdicts["F-A"]["status"], "PASS_LIMITED")
        self.assertEqual(verdicts["F-B"]["status"], "UNKNOWN")
        self.assertEqual(verdicts["global_engine_status"], "UNKNOWN")

    def test_escaped_exception_in_array_target_is_not_hidden(self) -> None:
        def escaped_array():
            raise ValueError("fallo real de helper")

        tracker = self.make_tracker()
        tracker.current_pass = 1
        tracker.in_processing = True
        engine, sf = fake_engine()
        engine.read_span = escaped_array
        trace, _availability = harness.build_trace(engine, sf, tracker)
        try:
            sys.settrace(trace)
            with self.assertRaisesRegex(ValueError, "fallo real de helper"):
                engine.read_span()
        finally:
            sys.settrace(None)
            tracker.in_processing = False

        diagnostic = next(event for event in tracker.events if event["event"] == "trace_exception")
        self.assertEqual(diagnostic["classification"], "escaped_from_instrumented_function")
        self.assertTrue(tracker.errors)

    def test_instrumentation_error_blocks_limited_verdict(self) -> None:
        tracker = self.make_tracker()
        engine, _sf = fake_engine()
        original_event = tracker.event

        def broken_event(event_name: str, **details):
            if event_name == "processing_start":
                raise RuntimeError("fallo del observador")
            return original_event(event_name, **details)

        tracker.event = broken_event
        run_fake_processing(tracker, engine)
        self.assertTrue(any(error.get("source") == "instrumentation" for error in tracker.errors))

        tracker.processing_returns[2] = 1
        tracker.processing_outcomes[2] = {"status": "RETURNED_EXPECTED"}
        availability = {name: True for name in harness.build_trace(engine, SimpleNamespace(SoundFile=FakeSoundFile), tracker)[1]}
        verdicts = harness.classify_verdicts(
            [{"objects": []}, {"objects": []}],
            [{"complete": True}, {"complete": True}],
            availability,
            tracker,
            {"status": "PASS_LIMITED"},
        )
        self.assertEqual(verdicts["F-A"]["status"], "UNKNOWN")
        self.assertEqual(verdicts["F-B"]["status"], "UNKNOWN")
        self.assertEqual(verdicts["global_engine_status"], "UNKNOWN")

    def test_global_engine_status_remains_unknown_when_not_observed(self) -> None:
        tracker = self.make_tracker()
        verdicts = harness.classify_verdicts([], [], {}, tracker, {})
        self.assertEqual(verdicts["global_engine_status"], "UNKNOWN")

    def test_static_exception_handling_and_soundfile_gates(self) -> None:
        build_tree = ast.parse(inspect.getsource(harness.build_trace))
        self.assertIn("record_trace_exception", ast.dump(build_tree))
        for node in ast.walk(build_tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if node.func.attr != "append" or not isinstance(node.func.value, ast.Attribute):
                continue
            if node.func.value.attr != "errors":
                continue
            self.assertNotIn("trace_error_info", ast.dump(node))

        classifier_source = inspect.getsource(harness.classify_verdicts)
        self.assertIn("not chains_complete or not close_complete", classifier_source)
        self.assertIn('event.get("event") == "soundfile_close_exception"', classifier_source)
        self.assertIn('"global_engine_status": "UNKNOWN"', classifier_source)


if __name__ == "__main__":
    unittest.main()
