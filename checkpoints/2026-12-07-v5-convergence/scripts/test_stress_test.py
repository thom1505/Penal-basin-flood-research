import unittest
import numpy as np
from stress_test import upstream, trace, hand_reference, neighbor_invalid

class TestD8(unittest.TestCase):
    def setUp(self):
        # Two diagonal headwater branches, one shared downstream cell.
        self.d=np.zeros((5,5),dtype=int)
        self.d[0,0]=7; self.d[1,1]=7
        self.d[0,4]=5; self.d[1,3]=5
        self.d[2,2]=6; self.d[3,2]=6; self.d[4,2]=-6
        self.v=np.ones((5,5),bool)
    def test_partition(self):
        a,_=upstream(self.d,self.v,(1,1)); b,_=upstream(self.d,self.v,(1,3))
        full,o=upstream(self.d,self.v,(2,2))
        self.assertEqual(len(o),5)
        self.assertEqual(a.sum(),2); self.assertEqual(b.sum(),2)
        self.assertFalse((a&b).any()); self.assertTrue(np.all(full[a|b]))
        self.assertEqual((full & ~(a|b)).sum(),1)
    def test_trace(self):
        p,end=trace(self.d,self.v,(0,0)); q,_=trace(self.d,self.v,(0,4))
        self.assertEqual([x for x in p if x in q],[(2,2),(3,2),(4,2)])
        self.assertEqual(end,'terminal code -6')
    def test_hand(self):
        _,order=upstream(self.d,self.v,(2,2))
        dem=np.zeros((5,5)); acc=np.zeros((5,5))
        for p,z,n in [((0,0),10,1),((1,1),5,2),((0,4),12,1),((1,3),3,2),((2,2),4,5)]:
            dem[p]=z; acc[p]=n
        result=hand_reference(dem,self.d,acc,order,2)
        self.assertEqual(result[0,0],5); self.assertEqual(result[0,4],9)
        self.assertEqual(result[1,3],0)
        result=hand_reference(dem,self.d,acc,order,5)
        self.assertEqual(result[1,3],-1)
    def test_internal_invalid(self):
        self.assertFalse(neighbor_invalid(self.v).any())
        self.v[2,2]=False
        self.assertEqual(neighbor_invalid(self.v).sum(),8)
    def test_cycle(self):
        self.d[2,2]=2; self.d[1,2]=6
        _,end=trace(self.d,self.v,(0,0)); self.assertEqual(end,'cycle')

if __name__=='__main__': unittest.main()
