"""Per-shard ownership and original 50-slot/solver-batch-one consumption.
No torch/model imports. The native backend's topk return order is NOT replaced.
"""
import hashlib
from baseline import require
def seed(namespace,task,base,shard):
    b=f'gdp-e11|{namespace}|{task}|{base}|{shard}'.encode()
    return int.from_bytes(hashlib.sha256(b).digest()[:8],'little')%(2**63-1)
def environment_subseed(environment_seed,domain):
    require(type(environment_seed) is int and domain in ('cube-env','cube-variation','cube-action'),'separate owned environment namespace')
    return int.from_bytes(hashlib.sha256(f'controlled-init-env-v2|{domain}|{environment_seed}'.encode()).digest()[:4],'little')
class ShardStream:
    """Construct ONCE per task/block/arm/shard, not once per fresh environment.
    factory is invoked only once with the already-frozen original proposal seed.
    Native original layout is sequential solver batch_size=1, lane 0..49 each
    planning cycle. Frozen inactive observations still consume sampler AND score
    calls and retain diagnostics; delivered physical commands remain zero.
    """
    def __init__(self,task,block,arm,shard,proposal_seed,factory,cycles=2):
        require(task in ('pusht','reacher','cube') and block in (6101,6102,6103) and arm in ('velocity','gaussian'),'frozen stream identity')
        require(type(shard) is int and 0<=shard<8 and type(proposal_seed) is int,'shard/seed')
        require(cycles in (1,2),'main two cycles / technical one cycle only')
        self.identity=(task,block,arm,shard);self.generator=factory(proposal_seed);self.next=0;self.cycles=cycles;self.calls=0;self.padding_calls=0
    def call(self,cycle,lane,active,backend,observation,goal):
        require(type(cycle) is int and type(lane) is int and type(active) is bool,'typed layout')
        require(0<=cycle<self.cycles and 0<=lane<50 and cycle*50+lane==self.next,'no skipped/reordered/reseeded lanes')
        self.next+=1;self.calls+=1;self.padding_calls+=int(not active)
        # Backend must preserve original sample -> score -> torch.topk(k=30,
        # largest=False)[:,0] and original candidate indexing, not sorted ties.
        result=backend(self.generator,observation,goal)
        return {'result':result,'deliver_physics':active,'padding_charged':not active}
    def close(self):
        require(self.next==50*self.cycles,'complete dense layout required')
        return {'sampler_calls':self.calls,'cost_calls':self.calls,'padding_calls':self.padding_calls,'generator_instances':1}
def native_topk_first(costs,native_topk):
    """Thin dependency interface: use the backend return verbatim, no tie sort."""
    values,indices=native_topk(costs,k=30,largest=False)
    return values[0],indices[0]
