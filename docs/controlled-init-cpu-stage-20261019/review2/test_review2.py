"""New tiny model-free tests on newly versioned source; no real CPU retry."""
import copy
import hashlib
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reader_v3 as reader
import scaler_pipeline_v2 as pipeline
sys.path.insert(0, str(HERE.parent / 'packing-repair'))
from journal_v2 import Journal
sys.path.insert(0, str(HERE.parent))
from stage_ops import put, sha

FIX = HERE / 'artificial-fixtures'


def save(name, value):
    path = FIX / name
    with path.open('xb') as stream:
        stream.write(value)
    return path


def closed(name):
    path = FIX / name
    writer = Journal(path, ['artificial'])
    writer.append('member', 'artificial/fake', dict(root='artificial', path='fake',
                  bytes=4, sha256='1' * 64, mode=420))
    writer.complete(['artificial'])
    return path


def synthetic_state():
    # Opaque fake coefficient records: NOT a fitted/reproduced numeric result.
    return dict(input_dtype='<f8', input_shape=[3, 2], feature_order=[0, 1],
                with_mean=True, with_std=True, copy=True, n_features_in_=2,
                valid_rows=2, dropped_nan_rows=1, n_samples_seen_={'FAKE': 2},
                mean_={'FAKE': 1}, var_={'FAKE': 2}, scale_={'FAKE': 3},
                raw_selected_column_sha256='a' * 64, valid_mask_sha256='b' * 64,
                valid_order_sha256='c' * 64, probes={'FAKE': 'not research'})


class BoundedReader(unittest.TestCase):
    def test_complete_still_not_real_traversal_or_native_acceptance(self):
        result = reader.inspect(closed('complete.jsonl'), ['artificial'])
        self.assertTrue(result['complete_structure'])
        self.assertFalse(result['root_traversal_or_native_compatibility_attested'])

    def test_allocation_bound_before_line_read(self):
        path = save('long-line.jsonl', b'X' * (reader.ROW_CAP * 3))
        original = os.fdopen
        sizes = []
        positions = []

        class Spy:
            def __init__(self, stream):
                self.stream = stream
            def __enter__(self):
                self.stream.__enter__()
                return self
            def __exit__(self, *args):
                return self.stream.__exit__(*args)
            def fileno(self):
                return self.stream.fileno()
            def readline(self, size):
                sizes.append(size)
                value = self.stream.readline(size)
                positions.append(self.stream.tell())
                return value
            def __iter__(self):
                raise AssertionError('unbounded file iteration forbidden')

        with mock.patch.object(reader.os, 'fdopen', side_effect=lambda *a, **k: Spy(original(*a, **k))):
            with self.assertRaises(reader.Invalid):
                reader.inspect(path, ['artificial'])
        self.assertEqual(sizes, [reader.ROW_CAP + 1])
        self.assertEqual(positions, [reader.ROW_CAP + 1])

    def test_duplicate_json_keys_refused(self):
        path = save('duplicate-keys.jsonl', b'{"kind":"header","seq":0,"seq":0,"schema":"runtime-journal-v2","expected_roots":["artificial"]}\n')
        with self.assertRaises(reader.Invalid):
            reader.inspect(path, ['artificial'])

    def test_boolean_counts_refused(self):
        path = closed('count-source.jsonl')
        lines = path.read_bytes().splitlines(keepends=True)
        end = json.loads(lines[-1])
        end['counts']['gap'] = False
        changed = save('boolean-counts.jsonl', b''.join(lines[:-1]) + (json.dumps(end) + '\n').encode())
        with self.assertRaises(reader.Invalid):
            reader.inspect(changed, ['artificial'])

    def test_missing_end_and_truncation_never_promoted(self):
        lines = closed('trunc-source.jsonl').read_bytes().splitlines(keepends=True)
        path = save('missing-end.jsonl', b''.join(lines[:-1]))
        self.assertFalse(reader.inspect(path, ['artificial'])['complete_structure'])
        path = save('truncated-end.jsonl', b''.join(lines)[:-1])
        with self.assertRaises(reader.Invalid):
            reader.inspect(path, ['artificial'])

    def test_empty_or_duplicate_external_roots_rejected(self):
        for roots in ([], ['x', 'x'], [True]):
            with self.assertRaises(reader.Invalid):
                reader.inspect(FIX / 'not-read', roots)


class Composition(unittest.TestCase):
    def test_full_comparator_is_actually_called(self):
        state = synthetic_state()
        result = pipeline.accept_column(state, copy.deepcopy(state))
        self.assertTrue(result['full_fit_state_comparison_called'])
        self.assertFalse(result['actual_fresh_process_execution_attested'])

    def test_every_previously_omitted_fit_state_field_rejects(self):
        state = synthetic_state()
        for key, value in [('n_samples_seen_', {'FAKE': 1}),
                           ('n_features_in_', 3), ('dropped_nan_rows', 0),
                           ('valid_rows', True), ('input_dtype', '<f4'),
                           ('feature_order', [1, 0]), ('with_mean', False)]:
            with self.subTest(field=key):
                other = copy.deepcopy(state)
                other[key] = value
                with self.assertRaises(ValueError):
                    pipeline.accept_column(state, other)

    def test_no_runtime_or_fitting_entry_even_with_true_flags(self):
        with self.assertRaises(PermissionError):
            pipeline.execute({'trusted': True, 'runtime': True, 'authority': True})


if __name__ == '__main__':
    FIX.mkdir(exist_ok=False)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]))
    put('review2/ARTIFICIAL-REVIEW2-001.json', dict(
        passed=result.wasSuccessful(), tests=result.testsRun,
        failures=len(result.failures), errors=len(result.errors),
        source_sha256={path.name: sha(path.read_bytes()) for path in HERE.glob('*.py')},
        real_runtime_or_scaler_attempts=0, research_column_values_read=0,
        actual_fresh_process_coefficient_reproduction=False,
        synthetic_state_not_numeric_fit=True, preserved_parent_sources_unchanged=True))
    raise SystemExit(0 if result.wasSuccessful() else 1)
