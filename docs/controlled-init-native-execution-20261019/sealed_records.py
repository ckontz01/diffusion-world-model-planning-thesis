"""Bounded lossless ordinary episode records; no pickle or compression."""
import hashlib,io,json,os,stat,zipfile
from pathlib import Path
CAP=2500000

def need(value,message):
 if not value:raise ValueError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def encode(value):
 import numpy as np
 arrays={}
 def convert(item):
  if isinstance(item,np.ndarray):
   need(item.dtype.kind in 'biuf' and item.nbytes<=1500000 and bool(np.isfinite(item).all()),'bounded finite nonobject numeric/image array')
   name='array-'+str(len(arrays)).zfill(4)+'.npy';stream=io.BytesIO()
   np.save(stream,np.ascontiguousarray(item),allow_pickle=False);raw=stream.getvalue()
   arrays[name]=raw
   return {'__array__':name,'bytes':len(raw),'sha256':sha(raw),'dtype':item.dtype.str,'shape':list(item.shape)}
  if isinstance(item,np.generic):return convert(item.item())
  if isinstance(item,dict):
   need(all(type(k) is str for k in item),'string metadata keys')
   # Allocate member names in the SAME canonical traversal used by the reader.
   return {k:convert(item[k]) for k in sorted(item)}
  if isinstance(item,(list,tuple)):return [convert(v) for v in item]
  need(item is None or type(item) in (str,int,float,bool),'only finite ordinary metadata')
  return item
 document=convert(value)
 raw=(json.dumps(document,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n').encode()
 need(len(raw)<=500000,'metadata/history/RNG header subcap')
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_STORED) as archive:
  archive.writestr('record.json',raw)
  for name,value in arrays.items():archive.writestr(name,value)
 result=out.getvalue();need(len(result)<=CAP,'whole lossless episode cap BEFORE write')
 return result

def decode(raw):
 import numpy as np
 need(type(raw) is bytes and len(raw)<=CAP,'bounded complete record')
 with zipfile.ZipFile(io.BytesIO(raw)) as archive:
  names=archive.namelist();need(len(names)==len(set(names)) and names and names[0]=='record.json','unique explicit record members')
  need(len(names)<=2048 and all(x.compress_type==zipfile.ZIP_STORED and x.file_size<=1500000 and x.flag_bits&1==0 for x in archive.infolist()),'ordinary uncompressed finite members')
  document=archive.read('record.json');need(len(document)<=500000,'bounded metadata')
  def pairs(items):
   result={}
   for key,value in items:
    need(key not in result,'duplicate JSON key');result[key]=value
   return result
  used={'record.json'}
  def restore(item):
   if type(item) is dict and '__array__' in item:
    need(set(item)=={'__array__','bytes','sha256','dtype','shape'},'exact array reference')
    name=item['__array__'];need(name in names and name not in used and name=='array-'+str(len(used)-1).zfill(4)+'.npy','canonical unique array order')
    used.add(name);value=archive.read(name)
    need(len(value)==item['bytes'] and sha(value)==item['sha256'],'array member identity')
    # Authenticate the finite header and exact payload length BEFORE numpy can
    # allocate from a malicious shape. No object dtype, pickle or trailing data.
    stream=io.BytesIO(value);version=np.lib.format.read_magic(stream)
    need(version in ((1,0),(2,0)),'ordinary bounded NPY format')
    shape,fortran,dtype=(np.lib.format.read_array_header_1_0(stream) if version==(1,0) else np.lib.format.read_array_header_2_0(stream))
    need(dtype.kind in 'biuf' and not fortran and len(shape)<=8 and all(type(v) is int and v>=0 for v in shape),'bounded numeric C-order shape')
    size=dtype.itemsize
    for extent in shape:size*=extent
    need(size<=1500000 and stream.tell()+size==len(value),'exact finite NPY payload before allocation')
    array=np.load(io.BytesIO(value),allow_pickle=False)
    need(array.dtype.kind in 'biuf' and array.dtype.str==item['dtype'] and list(array.shape)==item['shape'],'lossless dtype/shape')
    need(bool(np.isfinite(array).all()),'finite saved numeric array')
    return array
   if type(item) is dict:return {k:restore(v) for k,v in item.items()}
   if type(item) is list:return [restore(v) for v in item]
   return item
  value=restore(json.loads(document,object_pairs_hook=pairs,parse_constant=lambda s:need(False,'nonfinite JSON constant')));need(used==set(names),'no unreferenced record bytes')
  return value

def write(path,value):
 raw=encode(value);path=Path(path)
 with path.open('xb') as file:file.write(raw);file.flush();os.fsync(file.fileno())
 return dict(path=path.name,bytes=len(raw),sha256=sha(raw))

def read(path,expected):
 path=Path(path);before=os.lstat(path)
 need(stat.S_ISREG(before.st_mode) and before.st_size==expected['bytes']<=CAP,'ordinary exact closed record')
 flags=os.O_RDONLY|getattr(os,'O_NOFOLLOW',0);fd=os.open(path,flags)
 with os.fdopen(fd,'rb') as file:
  opened=os.fstat(file.fileno());raw=file.read(CAP+1);after=os.fstat(file.fileno())
 def pin(s):return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(pin(before)==pin(opened)==pin(after)==pin(os.lstat(path)) and len(raw)==before.st_size and sha(raw)==expected['sha256'],'independently closed record bytes')
 return decode(raw)
