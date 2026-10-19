"""Fixed pure acceptance composition; NOT an enabled fit or dataset reader.

This is the complete-state comparison seam for the future source-bound producer.
The preserved hardened-v3 producer is historical, disabled, and NOT corrected by
the presence of this module. No production caller/FD bridge is supplied here.
"""
import hashlib
import importlib.util
from pathlib import Path

COMPARATOR_SHA256 = '3c163a9febcfe1997f973ff777b8695e69b7aa2aa59acd025809c255a0724d69'
METADATA = ('input_dtype', 'input_shape', 'feature_order', 'with_mean', 'with_std', 'copy')
COUNTS = ('n_features_in_', 'valid_rows', 'dropped_nan_rows')


class Rejected(ValueError):
    pass


def fixed_comparator():
    path = Path(__file__).resolve().parent.parent / 'packing-repair/scaler_acceptance.py'
    if hashlib.sha256(path.read_bytes()).hexdigest() != COMPARATOR_SHA256:
        raise Rejected('frozen complete-state comparator identity')
    spec = importlib.util.spec_from_file_location('_fixed_full_scaler_compare', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.compare


def accept_column(producer, independent):
    """Future production must call this seam, not an abbreviated field loop."""
    if type(producer) is not dict or type(independent) is not dict:
        raise Rejected('two independently constructed complete states required')
    for state in (producer, independent):
        if not all(type(state.get(field)) is int and state[field] >= 0 for field in COUNTS):
            raise Rejected('strict nonboolean sample/feature/drop counts')
        if state['n_features_in_'] == 0 or state['valid_rows'] == 0:
            raise Rejected('nonempty valid fit')
        if not all(state.get(field) is True for field in ('with_mean', 'with_std', 'copy')):
            raise Rejected('unchanged fixed StandardScaler flags')
        shape = state.get('input_shape')
        if (type(shape) is not list or len(shape) != 2
                or not all(type(n) is int and n > 0 for n in shape)
                or shape[0] != state['valid_rows'] + state['dropped_nan_rows']
                or shape[1] != state['n_features_in_']
                or state.get('feature_order') != list(range(shape[1]))
                or state.get('input_dtype') not in ('<f4', '<f8')):
            raise Rejected('original dtype/order/shape/sample accounting')
    for field in METADATA:
        if producer[field] != independent[field]:
            raise Rejected('independent metadata mismatch: ' + field)
    agreement = fixed_comparator()(producer, independent)
    return dict(agreement, full_fit_state_comparison_called=True,
                data_identity_or_execution_authorized=False,
                actual_fresh_process_execution_attested=False)


def execute(*args, **kwargs):
    raise PermissionError('DISABLED: missing trusted content identity, FD-to-reader bridge, frozen producer/child dispatcher, and replacement-operation disposition')
