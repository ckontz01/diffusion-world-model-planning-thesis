"""One checked start and goal image per paired Cube unit, before planning."""
from pathlib import Path
import numpy as np
from run import options, runner_class, read_rows, sha, emit, check
import torch

class RenderComplete(Exception):
    pass

def main():
    a=options()
    check(a.task=='cube' and a.goal=='F' and a.cohort=='fc26' and 0<=a.start<a.stop,'cube shard')
    dest=a.output_dir
    dest.mkdir(parents=True,exist_ok=False)
    torch.cuda.set_device(0)
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark=False
    torch.backends.cudnn.deterministic=True
    torch.backends.cuda.matmul.allow_tf32=False
    torch.use_deterministic_algorithms(True)
    rows=read_rows(a.manifest,a.task)[a.start:a.stop]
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
