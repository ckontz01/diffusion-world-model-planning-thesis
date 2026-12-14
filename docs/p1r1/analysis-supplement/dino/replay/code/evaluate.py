"""DINO-WM continuation comparison. Use the existing frozen P1R1 episode loop and models."""
from pathlib import Path
import hashlib, json, os, platform, sys, time
from datetime import datetime, timezone

import numpy as np
import torch

from p1r1 import cohort, spec
from p1r1.runtime import Runner

ROOT = Path(__file__).resolve().parents[1]
GOALS = [('F', 'p4', 'render'), ('M16', 'gpk', 'dataset')]
ARMS = ['vp_k300', 'diff9000', 'vp_refine']
SEEDS = [6101, 6102, 6103]
PER_JOB = 5
NSTART = 400
PLAN = '61281e89e5ff07b9cca2d9f9fc299bea55e103f289b0404d3514d6183e694dc7'
CHECKPOINTS = [
    'db9dac924d5015a0123fe75be9f529f2072a17213ba19f24819a6e3a583327ff',
    'c74c5d107e7582e5dbe39f587ee579b09a3a13a44ba386840b8993576cce4f1f',
    'e26f28824f8cd2ba16efc68a3537b7f729c59d495b8db63aeab647b6eb8c9b3c'
]


def digest(t):
    return hashlib.sha256(t.detach().cpu().contiguous().numpy().tobytes()).hexdigest()


def json_bytes(item):
    return (json.dumps(item, allow_nan=False, sort_keys=True, separators=(',', ':')) + '\n').encode()


def save(path, item):
    tmp = path.with_suffix('.partial-' + str(os.getpid()))
    tmp.write_bytes(json_bytes(item))
    os.replace(tmp, path)


def now():
    return datetime.now(timezone.utc).isoformat()


class Continuation(Runner):
    def solver(self, arm, seeds):
        # The DINO loader validates the original E1 diffusion family. Once loaded,
        # the same sampler feeds the frozen single-shot solver or the E7 refiner.
        base = 'vp_cem_ba' if arm == 'vp_refine' else 'vp_k300'
        solver, sampler, cost = super().solver(base, seeds)
        assert solver.proposal_fraction == 1 and not solver.preserve_mean_candidate
        if arm == 'diff9000':
            # All 300 slots are replaced in every round. The base solver would
            # otherwise return the best *last* batch candidate. Return the best
            # over the full trace instead, exactly as for the matched Le-WM runs.
            solver.refresh_mode = 'all'
            solver.n_steps = 30
        assert solver.topk == 30 and solver.num_samples == 300
        assert solver.n_steps == (1 if arm == 'vp_k300' else 30)
        native_solve = solver.solve
        native_cost = cost.get_cost
        rounds = []
        best_actions = []
        self.current_audit = audit = []

        @torch.inference_mode()
        def tracked(info, candidates):
            assert candidates.shape == (1, 300, 5, 10)
            assert candidates.dtype == torch.float32 and torch.isfinite(candidates).all()
            values = native_cost(info, candidates)
            assert values.shape == (1, 300) and torch.isfinite(values).all()
            values30, indices = values.topk(30, dim=1, largest=False)
            selected = candidates[:, indices[0, 0]].clone().cpu()
            best_actions.append(selected)
            summary = dict(minimum=values30[0, 0].item(), index=indices[0, 0].item(),
                           candidates=digest(candidates), scores=digest(values))
            if not rounds:
                summary.update(pixels=digest(info['pixels'][:, 0]), goal=digest(info['goal'][:, 0]))
            rounds.append(summary)
            return values

        @torch.inference_mode()
        def solve(info, init_action=None):
            assert init_action is None or init_action.numel() == 0
            assert solver.n_envs == 1 and solver.horizon == 5 and solver.action_dim == 10
            rounds.clear()
            best_actions.clear()
            out = native_solve(info, init_action=init_action)
            assert len(rounds) == solver.n_steps
            assert len({r['candidates'] for r in rounds}) == len(rounds) or arm == 'vp_refine'
            winner = min(range(len(rounds)), key=lambda i: rounds[i]['minimum'])
            if arm == 'diff9000':
                assert torch.equal(out['actions'], best_actions[-1])
                out['actions'] = best_actions[winner].clone()
                out['mean'] = [out['actions']]
            else:
                # The native P1R1-E1 and E7 return rules are independent checks.
                assert torch.equal(out['actions'], best_actions[winner])
            assert len(solver.diagnostic_history) == (1 + len(audit)) * solver.n_steps
            flags = [x['proposal_active'] for x in solver.diagnostic_history[-solver.n_steps:]]
            assert flags == ([True] + [arm == 'diff9000'] * (solver.n_steps - 1))
            audit.append(dict(winner=winner, executed=digest(out['actions']),
                              best=rounds[winner]['minimum'], rounds=list(rounds)))
            return out

        cost.get_cost = tracked
        solver.solve = solve
        return solver, sampler, cost


def check_bundle(rows, goals, seed, index):
    assert len(rows) == len(goals) * 3
    assert len({(x['episode_id'], x['start_step'], x['eval_index'], x['seed']) for x in rows}) == 1
    assert len({json.dumps(x['seeds'], sort_keys=True) for x in rows}) == 1
    assert len({x['audit'][0]['rounds'][0]['pixels'] for x in rows}) == 1
    for goal in goals:
        selected = [x for x in rows if x['cell'] == goal[0]]
        assert sorted(x['arm'] for x in selected) == sorted(ARMS)
        assert len({x['initial_predicate'] for x in selected}) == 1
        first = [x['audit'][0]['rounds'][0] for x in selected]
        assert first[0] == first[1] == first[2], 'first banks, scores or goal hashes differ'
        for x in selected:
            assert x['eval_index'] == index and x['seed'] == seed
            assert x['cohort'] == goal[1] and x.get('goal_step') == (16 if goal[0] == 'M16' else None)


def evaluate():
    mode, slot = sys.argv[1], int(sys.argv[2])
    pilot = mode == 'pilot'
    assert mode in ('pilot', 'main')
    assert hashlib.sha256((ROOT/'code/PROTOCOL.md').read_bytes()).hexdigest() == PLAN
    assert NSTART % PER_JOB == 0
    assert 0 <= slot < (2 if pilot else (NSTART // PER_JOB) * len(SEEDS))
    torch.set_num_threads(4)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.use_deterministic_algorithms(True)
    seed = SEEDS[0 if pilot else slot % 3]
    begin = 0 if pilot else (slot // 3) * PER_JOB
    indices = range(begin, begin + (1 if pilot else PER_JOB))
    goals = [GOALS[slot]] if pilot else GOALS
    job = os.environ.get('SLURM_JOB_ID') or 'local'
    script = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    dest = ROOT / mode / str(slot)
    dest.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    meta = dict(job=job, mode=mode, slot=slot, start_time=now(), seed=seed, indices=list(indices),
                host=platform.node(), gpu=torch.cuda.get_device_name(0),
                device_bytes=torch.cuda.get_device_properties(0).total_memory,
                python=platform.python_version(), torch=str(torch.__version__), script=script, plan=PLAN)
    print('begin', meta, flush=True)
    runner = Continuation('pusht', seed, ['vp_k300'], world_model='dino')
    runner.arm_specs['vp_cem_ba'] = spec.arm_spec('vp_cem_ba')
    runner.arm_specs['vp_refine'] = dict(runner.arm_specs['vp_cem_ba'])
    runner.arm_specs['diff9000'] = dict(family='velocity', K=300, refine_steps=30)
    assert runner.record['velocity_checkpoint_sha256'] == CHECKPOINTS[seed - 6101]
    assert runner.record['dino']['grid'] == 7
    assert runner.record['dino']['latent_cache_sha256'] == '0dc905e0226b7b647e6539d1010a367b49832735adbea3c0e423eea0e39767f9'
    starts = {c: sorted(cohort.read(c, 'pusht'), key=lambda r: r['eval_index']) for _, c, _ in GOALS}
    assert all([x['eval_index'] for x in rows] == list(range(400)) for rows in starts.values())
    for f, m in zip(starts['p4'], starts['gpk']):
        assert all(f[k] == m[k] for k in ('episode_id','start_step','source_global_row','goal_global_row'))
        assert m['goal_step'] == 16
    meta.update(setup_seconds=time.perf_counter()-t0, config=runner.record)
    save(dest/('job-'+job+'.json'), meta)
    print('ready', meta['setup_seconds'], flush=True)
    executed = 0
    for index in indices:
        target = dest/('unit-%03d.json' % index)
        if target.exists():
            saved = json.loads(target.read_text())
            assert saved['script'] == script and saved['gpu'] == meta['gpu'] and saved['plan'] == PLAN
            check_bundle(saved['episodes'], goals, seed, index)
            print('previously complete', index, flush=True)
            continue
        rows = []
        for g, (cell, coh, source) in enumerate(goals if (index + seed) % 2 else goals[::-1]):
            shift = 0 if pilot else (index + seed + g) % len(ARMS)
            for arm in ARMS[shift:] + ARMS[:shift]:
                row = starts[coh][index]
                with torch.inference_mode():
                    e = runner.run(arm, row, coh, goal_source=source, outline='dataset')
                n = e['decisions']
                k = 1 if arm == 'vp_k300' else 30
                assert e['world_model'] == 'dino' and e['outline'] == 'dataset'
                assert e['candidates_per_decision'] == 300 * k and e['wm_cost_calls'] == n * k
                assert e['proposal_calls'] == n * (30 if arm == 'diff9000' else 1)
                assert 1 <= e['actions'] <= 50 and n == 1 + (e['actions'] > 25)
                assert e['reason'] in ('success', 'budget') and (e['success'] or e['actions'] == 50)
                assert e['success'] == (e['reason'] == 'success')
                assert len(runner.current_audit) == len(e['decision_seconds']) == n
                assert all(len(item['rounds']) == k for item in runner.current_audit)
                assert e['seeds'] == spec.episode_seeds('pusht', seed, index, 'p4')
                if arm == 'vp_refine':
                    for trace, native in zip(runner.current_audit, e['decision_costs']):
                        assert native['rule'] == 'best_any' and native['executed_cost'] == trace['best']
                e.update(study='pusht-dino-budget', cell=cell, audit=runner.current_audit, order=executed)
                rows.append(e)
                executed += 1
                print(now(), index, cell, arm, round(e['episode_seconds'], 2), 'seconds',
                      'peak-MiB', round(torch.cuda.max_memory_allocated() / 2**20), flush=True)
        check_bundle(rows, goals, seed, index)
        unit = dict(slot=slot, seed=seed, index=index, plan=PLAN, job=job, script=script, mode=mode,
                    gpu=meta['gpu'], episodes=rows, completed=now())
        save(target, unit)
        print('unit', index, 'checked', flush=True)
    meta.update(completed=now(), seconds=time.perf_counter()-t0, executed=executed,
                peak_allocated=torch.cuda.max_memory_allocated(), peak_reserved=torch.cuda.max_memory_reserved())
    runner.close()
    save(dest/'complete.json', meta)
    print('complete', now(), executed, round(meta['seconds'], 2))


if __name__ == '__main__':
    evaluate()
