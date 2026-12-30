"""One checked start and goal image per paired Cube unit, before planning."""
from pathlib import Path
import numpy as np
from run import options, runner_class, validated_rows, all_rows, sha, emit, check
import torch

class RenderComplete(Exception):
    pass

def main():
    a=options()
    check(a.task=='cube' and a.goal=='CubeDiagonal' and a.cohort=='cd27' and a.bank is None and 0<=a.start<a.stop,'cube shard')
    dest=a.output_dir
    dest.mkdir(parents=True,exist_ok=False)
    torch.cuda.set_device(0)
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark=False
    torch.backends.cudnn.deterministic=True
    torch.backends.cuda.matmul.allow_tf32=False
    torch.use_deterministic_algorithms(True)
    rows=validated_rows(a.manifest,a.goal,a.group)[a.start:a.stop]
    digest={}
    class Render(runner_class()):
        def rendered_goal(self,world,row,target,seeds,start=None):
            goal=super().rendered_goal(world,row,target,seeds,start=start)
            pixels=np.asarray(world.infos["pixels"]).copy()
            check(pixels.shape==goal.shape and pixels.dtype==goal.dtype==np.uint8,'image shape')
            f=dest/(str(row['eval_index'])+'.npz')
            with f.open('xb') as h:
                np.savez(h,pixels=pixels,goal=goal)
            digest[str(row['eval_index'])]=dict(**self.identity,seeds=seeds,file=sha(f),**self._start_render_diff)
            raise RenderComplete
    runner=Render(a.task,a.seed,["plain_cem"])
    runner.config=a
    runner.heads={"plain":(None,None)}
    if a.group=="pilot":
        bank=runner._anygoal_file("agcd")
        g=bank["data"] if "data" in bank and hasattr(bank["data"],"keys") else bank
        pos=np.asarray(g["privileged_block_0_pos"][()],dtype=float)
        qpos=np.asarray(g["qpos"][()],dtype=float)
        for r in all_rows():
            i,j,e,s=(r[k] for k in ("source_global_row","goal_global_row","episode_id","start_step"))
            check(int(bank["ep_offset"][e])+s==i and s+25<=int(bank["ep_len"][e]),"wrong AnyGoal window")
            d=np.linalg.norm(qpos[i][-7:-4]-pos[j])
            check(np.isfinite(d) and int(d<=.04)==r["initial_predicate"],"archived initial predicate differs")
        print("Verified 400 start distances against E10",flush=True)
    try:
        for i,row in enumerate(rows):
            try:
                runner.evaluate(row,'plain',0.)
            except RenderComplete:
                pass
            else:
                raise RuntimeError("no render")
            if i%10==0:print("rendered",i+1,flush=True)
        check(len(digest)==a.stop-a.start,'missing pairs')
        emit(dest/'render.json',dict(manifest=sha(a.manifest),seed=a.seed,cohort=a.cohort,files=digest))
    finally:
        runner.close()
if __name__=='__main__':main()
