import unittest
from discover import scan

class Discovery(unittest.TestCase):
    def test_inventory(self):
        repo = dict(id=1,owner=dict(login="dev"),private=False,full_name="dev/demo",
                    default_branch="trunk",pushed_at="a",description=None,archived=False,fork=False)
        def run(rows, old=None):
            return scan(rows, old or {}, "dev")
        first, changes = run([repo,dict(repo,id=2,private=True),dict(repo,id=3,owner=dict(login="other"))])
        self.assertEqual(list(first),["1"])
        self.assertEqual(changes[0][0],"New")
        self.assertEqual(run([repo],first)[1],[])
        updated, changes = run([dict(repo,pushed_at="b",topics=["rag"])],first)
        self.assertEqual(changes[0][0],"Updated")
        self.assertEqual(updated["1"]["candidate"],"Projects + AI Lab")
        self.assertEqual(run([],first)[1][0][0],"No longer listed")
        self.assertEqual(run([dict(repo,fork=True)])[0]["1"]["candidate"],"Review")
