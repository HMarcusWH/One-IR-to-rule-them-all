"""Adapter for a trusted checkout of RE2. Keep the historical JS pins unchanged."""
import json
import os
from pathlib import Path
import subprocess
import sys

PIN = "a699fe0810e45447ef43ecaf43ae1c18bb50af14"
ROOT = Path(__file__).resolve().parents[1]


def verify_fits(factors, fits, checkout=None):
    if checkout:
        for local in (ROOT/"virt/RE2/companions").rglob("*.mjs"):
            if local.read_bytes() != (checkout/local.relative_to(ROOT/"virt/RE2")).read_bytes():
                raise ValueError(f"Different RE2 runtime module {local.name}")
    subprocess.run(["node", ROOT/"virt/audit/re2.mjs"], check=True, text=True,
                   input=json.dumps(dict(ldl=factors, fits=fits, lp=[])))


class Engine:
    """Load the registered MCP handler and independent replay against the pinned source."""

    def __init__(self, path):
        self.root = Path(path).resolve(strict=True)
        git = ["git", "-C", str(self.root)]
        if (subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != PIN
                or subprocess.check_output([*git, "status", "--porcelain", "-uno"])):
            raise ValueError(f"Use a clean RE2 checkout at {PIN}")
        native = self.root/"companions/mcp/native/target/release/encabulator-mcp-native"
        if not native.is_file():
            raise ValueError("Build the pinned RE2 native MCP target first")
        os.environ["ENCABULATOR_NATIVE"] = str(native)
        sys.path.insert(0, str(self.root/"companions/mcp/src"))
        from encabulator_mcp import shtuka
        if not Path(shtuka.__file__).resolve().is_relative_to(self.root) or not shtuka.producer_available():
            raise ValueError("Mismatched RE2 source or native catalogue")
        self.call = shtuka.shtuka

    def checked(self, operation, data):
        solved = self.call("solve", operation, data)
        replay = self.call("check", operation, data, solved["evidence"])
        if not replay["verified"] or replay != solved:
            raise ValueError("RE2 replay mismatch")
        return replay

    def prove(self, operation, data):
        return self.checked(operation, data)["evidence"]["result"]

    def normal_block(self, H, rhs, handoffs=None):
        """One unit entry eliminates one variable over Z. Others filter one page later."""
        n = len(H)
        pivot = next(i for i, x in enumerate(H[0]) if x == 1)
        source = dict(kind="integral_schur", ring="Z", weights=[[0]*n, [0]+[1]*(n-1)],
                      differentials=[H.astype(str).tolist()], degree=0,
                      pivot=dict(rows=[0], columns=[pivot]), rhs=list(map(str, rhs)),
                      index=dict(assembly="direct_sum", linear=[[1]*n]*2, absolute=[[0]*n]*2))
        proof = self.checked("compressed_tower", dict(source=source, block=0, step=4,
                                                     stable_by=2, chain_at_most=1))
        if handoffs is not None:
            handoffs.update(proof["handoffs"])
        answer = proof["evidence"]["result"]
        summary = answer["subject"]["summary"].copy()
        for name in ("original", "reduced"):
            side = answer[name]
            if not side["chain_at_most_met"] or not side["stable_by_met"]:
                raise ValueError("Unmet finite normal-block condition")
            summary[name] = dict(pages=side["active_pages"], bound=side["chain_bound"],
                                 translation=side["translation"]["summary"])
        return summary

    def distinguish(self, bins, costs, observed):
        """Realize the finite slot table as shift-register models for RE2's menu verifier."""
        import importlib.util
        if not hasattr(self, "_menu"):
            path = self.root/"companions/discovery/distinguish_models.py"
            spec = importlib.util.spec_from_file_location("ir_menu", path)
            self._menu = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self._menu)
        n = len(next(iter(bins.values())))
        shift = [[str(int(j == i+1)) for j in range(n)] for i in range(n)]
        candidates = [dict(id=name, model=dict(matrix=shift, output=["1"]+["0"]*(n-1),
                                              initial=list(map(str, values))))
                      for name, values in bins.items()]
        problem = dict(format="encabulator/distinguish-models-problem-v1", prefix=[],
                       observations=[[i, "0"] for i in observed], candidates=candidates,
                       menu=[dict(id=str(j), index=j, cost=str(cost)) for j,cost in costs.items()])
        evidence = self._menu.propose(problem)
        self._menu.checker().check(problem, evidence)
        if evidence["status"] == "indistinguishable_on_menu":
            return None
        if evidence["status"] != "optimal":
            raise ValueError("Incomplete RE2 menu search")
        return int(evidence["chosen"]["query"])
