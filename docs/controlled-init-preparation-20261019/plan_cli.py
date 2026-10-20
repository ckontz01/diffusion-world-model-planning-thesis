"""Executable metadata grid, NOT a campaign driver or scheduler submitter."""
import argparse,json
from pathlib import Path
from contracts import validate_grid,execute
def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['check','job','execute']);p.add_argument('--index',type=int);a=p.parse_args()
    root=Path(__file__).resolve().parent;g=json.loads((root/'GRID.json').read_text());validate_grid(g)
    if a.mode=='execute':execute()
    if a.mode=='check':print(json.dumps({'execution_enabled':False,'main_jobs':72,'episodes':7200,'separate_technical_jobs':9,'source_order_sha256':g['source_order_sha256']}))
    else:
        if a.index is None or not 0<=a.index<72:p.error('job index 0..71 required')
        print(json.dumps(g['ordered_jobs'][a.index],sort_keys=True))
if __name__=='__main__':main()
