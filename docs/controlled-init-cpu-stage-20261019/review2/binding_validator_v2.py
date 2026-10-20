"""Model-free synthetic evidence validation. NO actual trusted receipt exists.
Production execution stays unconditionally disabled until a separately reviewed
trusted validator/immutable-object FD-to-HDF5 reader bridge is supplied.
"""
import hashlib,json
from strict_json import loads as strict_loads, finite_number
class BindingRejected(ValueError):pass
def require(test,message):
    if not test:raise BindingRejected(message)
def validate(receipt_bytes,expected_receipt_sha256,expected_datasets,opened_object_pins,now):
    require(type(receipt_bytes) is bytes and hashlib.sha256(receipt_bytes).hexdigest()==expected_receipt_sha256,'trusted external receipt digest, NOT self-declared integrity')
    r=strict_loads(receipt_bytes)
    require(r.get('evidence_type')=='immutable_snapshot_content_binding_v1','approved evidence type')
    require(finite_number(now) and finite_number(r.get('issued_at')) and finite_number(r.get('valid_until')) and r['issued_at']<=now<=r['valid_until'],'stale or future binding')
    rows=r.get('datasets');require(type(rows) is list and len(rows)==3,'exactly three dataset objects')
    seen=set()
    for row in rows:
        task=row.get('task');require(task in expected_datasets and task not in seen,'missing/swapped/duplicate task association');seen.add(task)
        expected=expected_datasets[task]
        require(row.get('path')==expected['path'] and row.get('sha256')==expected['sha256'],'exact named content association')
        require(type(row.get('immutable_snapshot_id')) is str and row['immutable_snapshot_id'],'immutable object receipt identity')
        pin=row.get('object_pin');require(type(pin) is dict and pin==opened_object_pins.get(task),'same verified object as subsequently opened read-only FD')
        require(set(pin)=={'device','inode','bytes','mtime_ns','ctime_ns','open_mode','fd_binding_id'} and pin['open_mode']=='read-only' and type(pin['fd_binding_id']) is str and bool(pin['fd_binding_id']),'complete opened-object pin')
        require(all(type(pin[k]) is int and pin[k]>=0 for k in ('device','inode','bytes','mtime_ns','ctime_ns')),'numeric object identity')
    require(seen==set(expected_datasets),'complete exact dataset set')
    return {'synthetic_structural_validation':True,'actual_receipt_authenticated':False,'FD_to_reader_bridge_supplied':False}
def execute(*args,**kwargs):
    raise PermissionError('DISABLED: no accepted current receipt or trusted immutable-object FD-to-HDF5 reader bridge exists; artifact flags cannot enable fitting')
