"""Independent bounded metadata reader; never imports a producer or native code.

Acceptance is structural only. It never authenticates a real traversal, loaded
library, dataset, operation authorization or native compatibility.
"""
import contextlib
import hashlib
import json
import os
import re
import stat
from strict_json import loads as strict_loads

CAP = 28 * 1024**2
ROW_CAP = 65536
KINDS = {'member', 'alias', 'dependency', 'gap', 'summary'}


class Invalid(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise Invalid(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def path_text(value):
    need(type(value) is str and value and not value.startswith(('/', '\\'))
         and '\\' not in value and ':' not in value
         and not any(part in ('', '..', '.') for part in value.split('/')),
         'relative inert member path')


def pin(value):
    return (value.st_dev, value.st_ino, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns)


def ordinary(value):
    need(stat.S_ISREG(value.st_mode), 'ordinary manifest only')
    need(not getattr(value, 'st_file_attributes', 0)
         & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400),
         'no reparse manifest')


def same_open_object(before, opened):
    # Windows lstat and CRT fstat expose different ctime semantics in the
    # configured runtime. Compare the shared identity/size/mtime fields there;
    # retain separate FULL path and FD pins for their own before/after checks.
    count = 4 if os.name == 'nt' else 5
    need(pin(before)[:count] == pin(opened)[:count], 'same opened ordinary manifest')


def inspect_stream(stream, expected_roots):
    need(type(expected_roots) in (list, tuple) and expected_roots,
         'nonempty externally supplied roots')
    roots = list(expected_roots)
    need(all(type(root) is str and root for root in roots)
         and len(set(roots)) == len(roots), 'unique typed root labels')
    stream.seek(0)
    before = os.fstat(stream.fileno())
    ordinary(before)
    need(0 < before.st_size <= CAP, 'whole-file byte cap before open')
    digest = hashlib.sha256()
    whole = hashlib.sha256()
    sequence = 0
    seen = set()
    objects = set()
    opaque = set()
    ancestors = set()
    counts = {kind: 0 for kind in KINDS}
    total = 0
    header = None
    end = None
    with contextlib.nullcontext(stream) as stream:
        opened = os.fstat(stream.fileno())
        ordinary(opened)
        same_open_object(before, opened)
        while True:
            # Bound allocation BEFORE decoding or checking a purported record.
            raw = stream.readline(ROW_CAP + 1)
            if not raw:
                break
            total += len(raw)
            need(len(raw) <= ROW_CAP and total <= CAP, 'bounded record read')
            need(raw.endswith(b'\n'), 'truncated record')
            whole.update(raw)
            try:
                record = strict_loads(raw)
            except (ValueError, UnicodeError, RecursionError) as error:
                raise Invalid('invalid record') from error
            need(type(record) is dict and type(record.get('seq')) is int
                 and record['seq'] == sequence, 'ordered record clock')
            sequence += 1
            need(end is None, 'bytes after end marker')
            kind = record.get('kind')
            if header is None:
                need(set(record) == {'kind', 'seq', 'schema', 'expected_roots'}
                     and kind == 'header' and record['schema'] == 'runtime-journal-v2'
                     and record['expected_roots'] == roots, 'exact expected header')
                header = record
            elif kind == 'end':
                need(set(record) == {'kind', 'seq', 'status', 'counts',
                                     'prefix_sha256', 'roots_completed', 'error'},
                     'exact end schema')
                declared = record['counts']
                need(type(declared) is dict and set(declared) == KINDS
                     and all(type(value) is int and value >= 0
                             for value in declared.values())
                     and declared == counts, 'strict count closure')
                need(record['prefix_sha256'] == digest.hexdigest(), 'prefix hash closure')
                need(record['status'] in ('complete', 'incomplete'), 'terminal status')
                if record['status'] == 'complete':
                    need(record['roots_completed'] == roots and record['error'] is None,
                         'complete root declaration')
                else:
                    need(record['roots_completed'] == []
                         and (record['error'] is None or type(record['error']) is str),
                         'explicit incomplete record')
                end = record
                continue
            else:
                need(set(record) == {'kind', 'seq', 'id', 'data'}
                     and kind in KINDS and type(record['id']) is str
                     and record['id'], 'record schema/kind/identity')
                key = (kind, record['id'])
                need(key not in seen, 'duplicate identity')
                seen.add(key)
                counts[kind] += 1
                data = record['data']
                need(type(data) is dict, 'typed data')
                is_object = kind in ('member', 'alias') or (
                    kind == 'summary' and data.get('directory') is True)
                if is_object:
                    need(data.get('root') in roots, 'object root')
                    path_text(data.get('path'))
                    identity = (data['root'], data['path'])
                    need(identity not in objects, 'object identity collision')
                    path_parts = data['path'].split('/')
                    parent_ids = [(data['root'], '/'.join(path_parts[:n])) for n in range(1, len(path_parts))]
                    need(not any(parent in opaque for parent in parent_ids), 'file or nontraversed alias ancestor')
                    if kind in ('member', 'alias'):
                        need(identity not in ancestors, 'opaque object cannot be an ancestor')
                        opaque.add(identity)
                    ancestors.update(parent_ids)
                    objects.add(identity)
                    prefix = 'directory:' if kind == 'summary' else ''
                    need(record['id'] == prefix + data['root'] + '/' + data['path'],
                         'canonical path identity')
                if kind == 'member':
                    need(type(data.get('bytes')) is int and data['bytes'] >= 0
                         and type(data.get('mode')) is int and data['mode'] >= 0,
                         'member size/mode')
                    need(type(data.get('sha256')) is str
                         and re.fullmatch('[0-9a-f]{64}', data['sha256']) is not None,
                         'member digest')
                elif kind == 'alias':
                    need(type(data.get('target')) is str, 'inert alias target')
                elif kind == 'dependency':
                    need(type(data.get('source')) is str
                         and type(data.get('needed')) is str
                         and (data.get('resolved') is None
                              or type(data['resolved']) is str), 'static dependency')
                elif kind == 'gap':
                    need(type(data.get('code')) is str
                         and type(data.get('detail')) is str, 'gap evidence')
                elif kind == 'summary' and data.get('directory') is True:
                    need(type(data.get('mode')) is int and data['mode'] >= 0,
                         'directory mode')
            digest.update(raw)
        need(pin(os.fstat(stream.fileno())) == pin(opened), 'opened manifest mutated')
    need(header is not None and total == before.st_size, 'complete bounded file read')
    return {
        'complete_structure': end is not None and end['status'] == 'complete',
        'disposition': 'missing completion marker' if end is None else end['status'],
        'counts': counts, 'bytes': total, 'prefix_sha256': digest.hexdigest(),
        'whole_sha256': whole.hexdigest(),
        'root_traversal_or_native_compatibility_attested': False,
        'maximum_record_allocation_bytes': ROW_CAP + 1,
        'cross_interface_ctime_equated': os.name != 'nt',
        'path_ctime_ns': before.st_ctime_ns, 'fd_ctime_ns': opened.st_ctime_ns,
    }


def inspect(path, expected_roots):
    before = os.lstat(path)
    ordinary(before)
    flags = os.O_RDONLY | getattr(os, 'O_BINARY', 0) | getattr(os, 'O_NOFOLLOW', 0)
    fd = os.open(path, flags)
    with os.fdopen(fd, 'rb') as stream:
        opened = os.fstat(stream.fileno())
        ordinary(opened)
        same_open_object(before, opened)
        result = inspect_stream(stream, expected_roots)
        need(pin(os.fstat(stream.fileno())) == pin(opened), 'opened manifest mutated')
    need(pin(os.lstat(path)) == pin(before), 'manifest pathname replaced')
    return result
