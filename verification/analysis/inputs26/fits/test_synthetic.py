"""Exercise four 20-step CPU fits with throwaway fixtures, no real experiment data."""
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
import json
import numpy as np
import h5py
import torch

from fits import train as f
from fits.check import audit


def hdf5_fixture(folder):
    seed = np.random.default_rng(42)
    name, j, k = f.SOURCES['pusht']
    folder = folder / 'pusht' / name
    lat, trans = folder / f'p1-flat-latents-job-{j}', folder / f'transition-cache-job-{k}'
    lat.mkdir(parents=True)
    trans.mkdir(parents=True)
    z = seed.standard_normal((1920, 192), dtype=np.float32)
    source = np.array([s for s in range(len(z)) if s % 60 < 55])
    episode = source // 60
    is_validation = episode >= 27
    with h5py.File(lat/'latents.h5', 'w') as h:
        h['latent'] = z
    (lat/'manifest.json').write_text(json.dumps(dict(rows=len(z), partitions=['P1'])))
    with h5py.File(trans / 'transitions.h5', 'w') as h:
        h['role'] = is_validation.astype(np.int8)
        h['episode_idx'] = episode
        h['source_index'] = source
        h['target_index'] = source+5
        h['action'] = seed.standard_normal((len(source), 25), dtype=np.float32)
        h['stats/latent_mean'] = z[:1620].mean(axis=0)
        h['stats/latent_std'] = z[:1620].std(axis=0)
        h['stats/planner_primitive_action_mean'] = np.zeros(5)
        h['stats/planner_primitive_action_std'] = np.ones(5)
    (trans/'manifest.json').write_text(json.dumps(dict(
        frameskip=5, latent_manifest_sha256=f.base.sha256_file(lat/'manifest.json'),
        train_pairs=int((~is_validation).sum()), validation_pairs=int(is_validation.sum()),
        action_block_dim=25)))
    paths = dict(latent_h5=lat / "latents.h5", transition_h5=trans / "transitions.h5",
                 latent_manifest=lat / "manifest.json", transition_manifest=trans / "manifest.json")
    return {"pusht": {k: f.base.sha256_file(v) for k,v in paths.items()}}


def exercise(folder):
    for arm in f.ARMS:
        dst = folder / arm / '6101'
        args = f.parser().parse_args(["--task","pusht","--seed","6101","--condition", arm,
                                      "--steps","20","--device","cpu","--output-dir", str(dst)])
        f.train(args)
        opts = dict(device='cpu', task='pusht', seed=6101, condition=arm)
        m, p = f.load_factor(dst/'final.pt', allow_smoke=True, **opts)
        assert p['training_design']['condition_dropout'] == 0.
        assert p['training_design']['contrastive_weight'] == 0.
        for check in [dict(allow_smoke=False),dict(allow_smoke=True, seed=6102),
                      dict(allow_smoke=True,condition=f.ARMS[(f.ARMS.index(arm)+1)%4])]:
            try:
                f.load_factor(dst/'final.pt', **{**opts, **check})
            except ValueError:
                pass
            else:
                raise ValueError("Invalid checkpoint was accepted")
        s, a, noisy = (torch.randn(2, 4, 5, n) for n in (192,25,192))
        sig=torch.ones(2,4,5)
        out=m(s,a,noisy,sig,sig)
        assert out.shape==s.shape
        assert torch.equal(out,m(s,a,noisy,sig,0))
        assert torch.equal(out,m(s,a+1,noisy,sig,0)) == arm.endswith('_free')
        assert torch.equal(out,m(s,a,noisy+1,sig,0)) == arm.startswith('p_')
        assert not torch.equal(out,m(s+1,a,noisy,sig,0))
        assert not torch.equal(out,m(s,a,noisy,sig*4,0))
    return audit(folder,smoke=True)


if __name__ == '__main__':
    torch.set_num_threads(2)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        with patch.object(f,'ROOT',folder), patch.object(f,'HASHES',hdf5_fixture(folder)):
            print(exercise(folder / 'output'))
