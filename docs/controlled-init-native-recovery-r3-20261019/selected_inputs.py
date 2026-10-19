"""Read ONLY fixed selected initial/goal rows from the authenticated datasets.

Reuse CONTENT001's actual opened-object/Lustre-version identity. No whole-file
hash, full column, rewards, success/outcome columns or HDF5Dataset caching.
"""
import hashlib,json,os
from pathlib import Path
import hdf5plugin  # Original stable_worldmodel.data.dataset line 11; existing pinned codec registration.
import numpy as np
from content_guard_v2 import Guard
from sealed_records import need

def load(task,sources,episodes,reference,proof):
 import h5py
 need(len(sources)==50 and len(episodes)==50,'exact original fifty selected slots')
 fields={'pusht':('state','proprio'),'reacher':('qpos','qvel'),'cube':('qpos','qvel','privileged_block_0_pos','privileged_block_0_quat')}[task]
 guard=Guard(task,reference,verified=proof)
 records=[];reads=[]
 try:
  with os.fdopen(os.dup(guard.fd),'rb') as stream:
   with h5py.File(stream,'r',driver='fileobj',rdcc_nbytes=0) as handle:
    variations=sorted(key for key in handle.keys() if key.startswith('variation.'))
    schema_raw=Path('/lustreFS/data/superworld/ckontzias/thesis/manifests/controlled-init-native-r2-source-83bae7cef5090cc6/DATASET-SCHEMA-001.json').read_bytes()
    need(hashlib.sha256(schema_raw).hexdigest()=='af64c0050f6141b143b370a2bf47efb439b377708c42dcb8d7ff7b465b86141d','fixed accepted three-file header identity')
    schema=json.loads(schema_raw)['tasks'][task]
    need(schema['expected_content_sha256']==proof['expected_sha256'] and schema['path']==reference['path'],'same content-bound named schema')
    need(sorted(handle.keys())==sorted(row['name'] for row in schema['fields']) and variations==schema['recorded_variation_columns'],'complete exact recorded-variation column membership')
    # Original World.evaluate_from_dataset lines 855-874 explicitly handles
    # an empty recorded-variation map. Do not invent columns or sample new
    # variations: existing canonical adapters keep their bound current native
    # profile and explicitly supplied original start/target. No historical
    # visual/geometry-variant recovery is claimed.
    def read(key,row):
     need(key in ('ep_len','ep_offset','pixels',*fields,*variations),'fixed selected payload allowlist')
     need(isinstance(handle.get(key,getlink=True),h5py.HardLink),'ordinary in-file dataset link')
     dataset=handle[key]
     need(not dataset.is_virtual and not dataset.external,'no virtual/external row payload')
     need(0<=row<dataset.shape[0] and int(np.prod(dataset.shape[1:]))*dataset.dtype.itemsize<=500000,'bounded selected row')
     value=np.array(dataset[row],copy=True)
     need(value.dtype.kind in 'biuf' and bool(np.isfinite(value).all()),'finite selected native numeric/image row')
     chunk=dataset.chunks
     filters=dataset.id.get_create_plist().get_nfilters()
     chunk_rows=min(chunk[0],dataset.shape[0]-(row//chunk[0])*chunk[0]) if chunk else 1
     reads.append(dict(column=key,row=row,bytes=value.nbytes,dtype=value.dtype.str,shape=list(value.shape),storage_chunk_shape=chunk,filter_count=filters,filtered_chunk_start_row=(row//chunk[0])*chunk[0] if chunk and filters else row,filtered_chunk_logical_rows=chunk_rows if filters else 1,decoder_logical_bytes_upper_bound=chunk_rows*int(np.prod(dataset.shape[1:]))*dataset.dtype.itemsize if filters else value.nbytes,only_requested_row_returned_to_policy=True))
     return value
    for lane,(source,episode) in enumerate(zip(sources,episodes)):
     need(source['task']==episode['task']==task and source['source_key']==episode['source_key'] and episode['lane']==lane,'exact source/lane association')
     start=source['source_global_row'];goal=source['goal_global_row'];ep=source['episode_id']
     offset=int(read('ep_offset',ep));length=int(read('ep_len',ep))
     need(start==offset+source['start_step'] and goal==start+24 and goal<offset+length,'original episode/start/goal continuity')
     initial={key:read(key,start) for key in fields};target={key:read(key,goal) for key in fields}
     target['pixels']=read('pixels',goal)
     need(target['pixels'].dtype==np.uint8 and target['pixels'].shape==(224,224,3),'exact original goal RGB; no conversion/resize/substitution')
     variation={key.removeprefix('variation.'):read(key,start) for key in variations}
     record=dict(task=task,source=source,episode=episode,environment_seed=episode['environment_seed'],
      start=initial,goal=target,variation_options=dict(variation=list(variation),variation_values=variation))
     records.append(record)
  guard.check()
  return records,dict(task=task,selected_sources=50,reads=reads,content_proof_reused=True,whole_file_passes=0,
   full_column_reads=0,outcome_reward_reads=0,recorded_variation_columns=variations,variation_schema_sha256=hashlib.sha256(schema_raw).hexdigest(),variation_interpretation='all available recorded values retained; absent columns explicitly absent, current native profile only, not historical variant recovery',object_pin=guard.base_pin,data_version=guard.base_version)
 finally:guard.close()
