import csv
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

import numpy as np
from scipy.io import wavfile

from capture.audio import Pack, decode, encode, index_pack, profile
from capture.phase import interpolate
from capture.virtual import path_curve
from capture.planner import Planner, acquire, design

SLOTS = [(m,p) for m in "abcd" for p in "012"]


def impulse(at=40, channels=1):
    x = np.zeros((256, channels))
    x[at] = .5
    return x


class Planning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = Planner(SLOTS)
        cls.y = cls.p.X @ np.random.default_rng(42).standard_normal((6,25))

    def test_exact_additive_and_only_asked_reads(self):
        calls = []

        def read(i):
            self.assertLess(len(calls), 8)
            self.assertNotIn(i, calls)
            calls.append(i)
            return self.y[i]

        obs, path = acquire(self.p, read)
        self.assertEqual(list(obs), calls)
        self.assertEqual(path[-2][1].status, "guard")
        result = path[-1][1]
        self.assertEqual(result.status, "provisional_stop")
        self.assertLess(result.guard_error, 1e-10)
        np.testing.assert_allclose(result.profiles, self.y, atol=1e-12)

    def test_target_can_change_decision(self):
        flat = {j:np.zeros(25) for j in self.p.seed}
        self.assertEqual(self.p.decide(flat).status,"guard")
        for j in self.p.seed:
            perturbed = dict(flat)
            perturbed[j] = np.arange(-12.,13.)
            if self.p.decide(perturbed).status=="measure":
                break
        else:
            self.fail("A large residual should change the guard to a measurement")

    def test_bounded_interpolation(self):
        model = dict(schema="one-ir/grid-v1", bands=25, slots=[
            dict(mic="a",position=p,curve_db=[val]*25) for p,val in zip("abc",[0,2,10])])
        for pos,level in [(0,0),(2,2),(4,6),(6,10)]:
            q = path_curve(model,"a","abc",pos,[0,2,6])
            np.testing.assert_array_equal(q,np.full(25,level))
        for path,t in [("abc",[0,1,1]),("abc",[2,3,4]),("abc",[1,2]),("aza",[0,1,2])]:
            with self.assertRaises(ValueError):
                path_curve(model,"a",path,0,t)

    def test_bad_guard_prevents_stop(self):
        obs = {j:self.y[j] for j in self.p.seed}
        choice = self.p.decide(obs)
        obs[choice.next_id] = self.y[choice.next_id] + np.tile([-4.,4.,0.,4.,-4.],5)
        step = self.p.decide(obs)
        self.assertGreater(step.guard_error, 2)
        self.assertIsNotNone(step.next_id)
        self.assertIn(step.status, ["guard","measure"])

    def test_full_is_never_pass(self):
        s = self.p.decide({j:self.y[j] for j in reversed(range(12))})
        self.assertEqual(s.status, "complete")
        self.assertIsNone(s.worst)
        np.testing.assert_array_equal(s.profiles,self.y)

    def test_large_rectangular_and_rank_only(self):
        large = [(m,p) for m in range(5) for p in range(5)]
        p = Planner(large,100)
        self.assertEqual(len(p.seed), 10)
        self.assertEqual(np.linalg.matrix_rank(p.X[list(p.seed)]),9)
        s, path = acquire(Planner([("a","0"),("a","1")]), lambda i: self.y[i])
        self.assertEqual(len(s), 2)
        self.assertEqual(path[-1][1].status,"complete")

    def test_reject_invalid(self):
        for slots in [[], [("a","x"),("b","y")], SLOTS + SLOTS[:1]]:
            with self.assertRaises(ValueError):
                design(slots)
        for args in [dict(tolerance=0),dict(tolerance=np.nan),dict(bands=5),
                     dict(reference=self.y[:-1]),dict(reference=self.y*np.nan)]:
            with self.assertRaises(ValueError):
                Planner(SLOTS,**args)
        for obs in [{0:[0.]}, {0:[np.inf]*25}, {-1:self.y[0]}]:
            with self.assertRaises(ValueError):
                self.p.decide(obs)


class Audio(unittest.TestCase):
    def test_index_mixed(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)/"out"
            z = Path(td)/"samples.zip"
            with ZipFile(z,"w") as archive:
                archive.writestr("a.WAV",encode(44100,impulse()))
                for i, dtype in enumerate(["float32","int16","int32"]):
                    buf = BytesIO()
                    wavfile.write(buf,48000,(impulse(channels=2)*1000).astype(dtype))
                    archive.writestr(f"sub/b{i}.wav",buf.getvalue())
                archive.writestr("ignored.txt", "unused")
            self.assertEqual(index_pack(z,out),4)
            with np.load(out/"profiles.npz") as db:
                for size in (25,100):
                    self.assertEqual(db[f"db{size}"].shape,(4,size))
                    np.testing.assert_allclose(db[f"db{size}"],0,atol=.0001)
            with (out/"inventory.csv").open() as f:
                self.assertEqual([r["channels"] for r in csv.DictReader(f)], ["1","2","2","2"])
            with self.assertRaises(FileExistsError):
                index_pack(z,out)

    def test_bad_audio(self):
        with self.assertRaises(ValueError):
            profile(16000,impulse(),25)
        with self.assertRaises(ValueError):
            decode(encode(48000,impulse()*0))
        with self.assertRaises(ValueError):
            encode(48000,impulse()*3)
        with tempfile.TemporaryDirectory() as td:
            z = Path(td)/"bad.zip"
            with ZipFile(z,"w") as archive:
                archive.writestr("../bad.wav",b"")
            with self.assertRaises(ValueError):
                Pack(z)

    def test_timing_and_endpoints(self):
        a,b = impulse(20,2),impulse(32,2)
        a[:,1] *= -.5
        b[:,1] *= -.5
        y,d = interpolate(a,b,.5,48000)
        self.assertAlmostEqual(d,12)
        np.testing.assert_allclose(y,np.roll(a,6,axis=0),atol=1e-12)
        for w, expected in [(0,a),(1,b)]:
            np.testing.assert_array_equal(interpolate(a,b,w,48000)[0],expected)
        np.testing.assert_array_equal(interpolate(a,b,.5,48000,0)[0],(a+b)/2)
        with self.assertRaises(ValueError):
            interpolate(a,b[:,:1],.5,48000)
        with self.assertRaises(ValueError):
            interpolate(a,b,1.1,48000)

    def test_live_cli_unrecorded_files_absent(self):
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td)
            plan = folder/"inputs.csv"
            p = Planner(SLOTS)
            obs,_ = acquire(p, lambda i:np.zeros(25))
            with plan.open("w",newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["mic","position","file","order"])
                for j, slot in enumerate(SLOTS):
                    name = f"{j}.wav"
                    order = ""
                    if j in obs:
                        order = list(obs).index(j)+1
                        (folder/name).write_bytes(encode(48000,impulse()))
                    writer.writerow([*slot,name,order])
            args = [sys.executable,"-m","capture","plan",str(plan),"--source",td]
            output = json.loads(subprocess.check_output([*args,"--out",folder/"test"]))
            self.assertEqual(output["status"],"provisional_stop")
            self.assertEqual(len(list((folder/"test").glob("*.wav"))),4)
            model = folder/"test/model.json"
            info = json.loads(model.read_text())
            self.assertEqual(sum(r["measured"] for r in info["slots"]),8)
            output_wav = folder/"virtual.wav"
            subprocess.check_output([sys.executable,"-m","capture","render",model,
                                     "--mic","a","--path","0","1","2","--position","0.35",
                                     "--out",output_wav])
            rate, x = decode(output_wav.read_bytes())
            self.assertEqual((rate, x.shape), (44100,(8192,1)))
            bad = subprocess.run([*args,"--reference",plan,"--reference-source",td],
                                 capture_output=True,text=True)
            self.assertNotEqual(bad.returncode,0)
            self.assertIn("same WAV",bad.stderr)
