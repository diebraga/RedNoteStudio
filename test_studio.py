import unittest
from tempfile import TemporaryDirectory
from studio import *

class Tests(unittest.TestCase):
    def test_silence(self):
        with self.assertRaises(ValueError):
            plan(np.zeros(100),np.zeros(100),[],[],[])
    def test_repeated_prompts(self):
        sound=np.zeros(200)
        for start in [10,70,130]: sound[start:start+25]=2000
        voice=np.zeros(200)
        voice[130:155]=2000
        cuts=plan(voice,sound,[dict(text='我喜欢做晚饭')]*10,[],[0]*10)
        self.assertEqual(len(cuts),2)
        self.assertGreater(cuts[1][0],180)
    def test_incomplete(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in PARTS[:-1]: (root/name).write_bytes(b'x')
            self.assertIsNone(signature(root))
            (root/PARTS[-1]).write_text('{}')
            before=signature(root)
            self.assertTrue(before)
            (root/PARTS[0]).write_bytes(b'changed')
            self.assertNotEqual(before,signature(root))
    def test_panel(self):
        self.assertEqual(panel('饺子','jiǎo zi').shape,(1920,1080,3))

if __name__=='__main__': unittest.main()
