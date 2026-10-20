"""Prospective, field-limited PushT requested-vs-actual fidelity check only.

Never modifies a state or relaxes actual cross-arm equality. See DERIVATION.txt.
"""
import math
from fractions import Fraction
import numpy as np
from sealed_records import need

CONTRACT='PushT-origin-pinned-8348f84f-gamma8-roundtrip-v1'
NATIVE_SHA256='8348f84f43350edbf35b0b92bb1d9240f7db1064b93f7cfa731af1c7369019fd'
U=Fraction(1,2**53)
ETA=Fraction(1,2**1074)
GAMMA8=8*U/(1-8*U)

def nearest():
 one=float(1);quarter=float.fromhex('0x1p-54');three_quarters=float.fromhex('0x1.8p-53')
 need(one+quarter==one and one+three_quarters==float.fromhex('0x1.0000000000001p+0') and one+2*quarter==one,'required binary64 round-to-nearest/even arithmetic')

def bound(q,c,rotation,axis):
 """Exact rational bound; not estimated from an observed discrepancy."""
 need(axis in (0,1) and math.isfinite(q),'declared coordinate domain')
 cx,cy=(Fraction.from_float(float(value)) for value in c)
 rx,ry=(Fraction.from_float(float(value)) for value in rotation)
 scale=abs(cx*rx)+abs(cy*ry) if axis==0 else abs(cx*ry)+abs(cy*rx)
 return GAMMA8*(abs(Fraction.from_float(float(q)))+2*scale)+16*ETA

def upper(value):
 result=float(value)
 if Fraction.from_float(result)<value:result=math.nextafter(result,math.inf)
 return result

def validate_state(actual,requested,snapshot):
 nearest();actual=np.asarray(actual);requested=np.asarray(requested)
 need(actual.dtype==np.float64 and requested.dtype==np.float32 and actual.shape==requested.shape==(7,),'only recorded-F32/native-F64 PushT length-seven state')
 need(np.isfinite(actual).all() and np.isfinite(requested).all(),'finite canonical requested/actual state')
 block=next((body for body in snapshot['bodies'] if body['name']=='block'),None)
 need(snapshot['engine'].startswith('Pymunk') and block is not None,'actual pinned Pymunk block snapshot')
 cog=np.asarray(block['center_of_gravity']);rotation=np.asarray(block['rotation_vector'])
 need(cog.dtype==rotation.dtype==np.float64 and cog.shape==rotation.shape==(2,),'actual F64 center/rotation evidence')
 need(np.array_equal(cog,np.array([0.,45.])) and np.isfinite(rotation).all() and (np.abs(rotation)<=1).all(),'declared native block geometry/finite rotation domain')
 q=requested.astype(np.float64)
 need(0<=float(q[4])<2*math.pi and float(block['angle'])==float(q[4]),'unchanged recorded angle and fixed setter angle domain')
 # Every other state component remains an EXACT F64 source promotion, including
 # signs of zero. Proprio is checked separately by the unchanged strict bridge.
 keep=[0,1,4,5,6]
 need(actual[keep].tobytes()==q[keep].tobytes(),'non-origin state components must remain exact')
 need(np.asarray(block['position'],dtype=np.float64).tobytes()==actual[2:4].tobytes(),'actual public block position association')
 reports=[]
 for axis,index in enumerate((2,3)):
  value=float(actual[index]);wanted=float(q[index]);raw32=np.asarray(requested[index]).tobytes()
  need(np.asarray(value,dtype=np.float32).tobytes()==raw32,'exact original recorded F32 bit round-trip')
  limit=bound(wanted,cog,rotation,axis);delta=Fraction.from_float(value)-Fraction.from_float(wanted)
  need(abs(delta)<=limit,'pinned-operation roundoff bound exceeded; no tolerance escalation')
  reports.append(dict(state_index=index,requested_F32_bits=raw32.hex(),requested_F64_hex=wanted.hex(),actual_F64_hex=value.hex(),
   delta_numerator=str(delta.numerator),delta_denominator=str(delta.denominator),bound_numerator=str(limit.numerator),bound_denominator=str(limit.denominator),bound_upper_F64_hex=upper(limit).hex()))
 return dict(contract=CONTRACT,native_sha256=NATIVE_SHA256,eligible_state_indices=[2,3],rounding='binary32 validation only; binary64 state never changed',center_of_gravity=cog.tolist(),rotation_vector=rotation.tolist(),coordinates=reports)
