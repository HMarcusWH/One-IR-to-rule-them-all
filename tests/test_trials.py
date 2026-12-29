import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from capture.audio import decode, encode, profile
from capture.resynthesis import anchor, match
from capture.trials import abx, freeze, validate
from capture.session import json_text


def wave(delay):
    x = np.zeros((512,2))
    x[delay] = [.5,.2]
    x[delay+10] = [.1,.05]
    return encode(44100,x)


class Trial(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.model = self.root/"model.json"
        self.sheet = self.root/"trial.csv"
        self.sheet.write_text("mic,position,file\nA,start,a.wav\nA,middle,b.wav\nA,end,c.wav\n")
        a,c = wave(20), wave(40)
        (self.root/"a.wav").write_bytes(a)
        (self.root/"c.wav").write_bytes(c)
        curve = profile(*decode(a),25)
        slots = [dict(mic="A", position=p, measured=p!="middle", curve_db=curve.tolist())
                 for p in ["start","middle","end"]]
        self.model.write_text(json_text(dict(schema="one-ir/grid-v1", slots=slots,
                                              bands=25, status="provisional_stop", tolerance_db=2)))
        self.dest = self.root/"frozen"

    def test_blind_freeze(self):
        seal = freeze(self.model,self.sheet,self.root,self.dest)
        (self.root/"b.wav").write_bytes(wave(30))
        result = validate(self.dest,seal,self.sheet,self.root)
        self.assertTrue(all(result["passed"].values()))
        self.assertEqual(result["held_out"],1)
        self.assertLess(result["errors"][0]["phase"]["abs_lag_samples"],.01)
        with self.assertRaisesRegex(ValueError,"seal"):
            validate(self.dest,"0"*64,self.sheet,self.root)
        (self.dest/"phase_002.wav").write_bytes(wave(42))
        with self.assertRaisesRegex(ValueError,"WAV changed"):
            validate(self.dest,seal,self.sheet,self.root)

    def test_reject_reuse(self):
        seal = freeze(self.model,self.sheet,self.root,self.dest)
        (self.root/"b.wav").write_bytes(wave(20))
        with self.assertRaisesRegex(ValueError,"duplicates"):
            validate(self.dest,seal,self.sheet,self.root)
        (self.root/"a.wav").write_bytes(encode(44100,np.eye(64,2)))
        with self.assertRaisesRegex(ValueError,"profile changed"):
            freeze(self.model,self.sheet,self.root,self.root/"changed")

    def test_correction(self):
        a = decode(wave(20))[1]
        for n in (25,50,100,200,400):
            self.assertTrue(np.isfinite(profile(44100,a,n)).all())
        self.assertEqual(anchor({0:a,.5:a},1,44100)[1],[.5])
        with self.assertRaises(ValueError):
            anchor({},0,44100)
        err, audio = match(a,44100,np.zeros(100))
        self.assertLess(err,.01)
        self.assertEqual(decode(audio)[1].shape[1],2)

    def test_log_integrity(self):
        t = [dict(trial=i+1, answer="A", choice="A" if i<12 else "B", correct=i<12)
             for i in range(16)]
        file = self.root/"mock.json"
        report = dict(trials=t, correct=12, pOneSided=2517/65536)
        file.write_text(json.dumps(report))
        self.assertEqual(abx([file])["sessions"][0]["correct"],12)
        with self.assertRaises(ValueError):
            abx([file,file])
        t[2]["correct"] = False
        file.write_text(json.dumps(report))
        with self.assertRaises(ValueError):
            abx([file])
