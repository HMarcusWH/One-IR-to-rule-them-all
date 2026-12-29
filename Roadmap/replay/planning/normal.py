"""One real first-band block through PR 76 compose and producer-disabled review."""
import argparse
from pathlib import Path
import json
import os
import numpy as np
from capture.bounds import X
from capture.replay import cab, dataset
from capture.scales import NINE
from encabulator_mcp.shtuka import shtuka

def original_question():
    # Match One-IR capture.formal detail-broad, cabinet zero, first 100-band bin.
    M = X[list(NINE)]
    H = M.T @ M
    y = np.rint(dataset(None)[0][100][:,list(NINE),0]*10000).astype(int)
    rhs = M.T @ (5*y[0]-3*y[1])
    n = len(H)
    unit = next(j for j,v in enumerate(H[0]) if v == 1)
    source = dict(kind="integral_schur",ring="Z",degree=0,
                  differentials=[H.astype(str).tolist()],rhs=rhs.astype(str).tolist(),
                  pivot=dict(rows=[0],columns=[unit]),weights=[[0]*n,[0]+[1]*(n-1)],
                  index=dict(assembly="direct_sum",linear=[[1]*n]*2,absolute=[[0]*n]*2))
    return dict(source=source,block=0,step=4,stable_by=2,chain_at_most=1)

if __name__=="__main__":
    key="compressed_tower"
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--save",type=Path,help="Save the new composed evidence to a fresh path")
    mode.add_argument("--review",type=Path,help="Review a saved packet without generating evidence")
    args=parser.parse_args()
    result=None
    if args.review:
        evidence=json.loads(args.review.read_text(encoding="utf-8"))
    else:
        result=shtuka("compose",key,original_question())
        evidence=result["evidence"]
    os.environ.pop("ENCABULATOR_NATIVE",None)
    checked=shtuka("review",key,original_question(),evidence)
    if not checked["verified"] or (result is not None and checked!=result):
        raise ValueError("review mismatch")
    if args.save:
        with args.save.open("x", encoding="utf-8") as file:
            json.dump(evidence,file,separators=(",",":"))
    print(json.dumps(dict(cabinet=cab[0],band_index=0,bands=100,model="detail-broad",
                     membership=checked["evidence"]["finite"]["result"]["subject"]["summary"]["integral_member"],
                     claim=checked["conclusion"]),indent=2))
