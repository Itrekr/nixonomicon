import unittest
from visibility import coverage, union_area


def monitor(mid=0, x=0, name='eDP-1', **kw):
    return dict(id=mid,x=x,y=0,name=name,width=2880,height=1800,scale=2,transform=0,activeWorkspace={'id':mid+1},specialWorkspace={'id':0},refreshRate=120,**kw)


def window(x=0,y=0,w=1440,h=900,**kw):
    c=dict(monitor=0,workspace={'id':1},at=[x,y],size=[w,h],mapped=True,hidden=False,fullscreen=0,class_='test')
    c['class']='test'; c.update(kw);return c


class VisibilityTests(unittest.TestCase):
    def test_union(self):
        self.assertEqual(union_area([(0,0,10,10),(5,0,15,10)]),150)
    def test_clear_and_covered(self):
        self.assertEqual(coverage([monitor()],[])['eDP-1']['coverage'],0)
        self.assertGreater(coverage([monitor()],[window()])['eDP-1']['coverage'],.95)
    def test_fullscreen(self):
        self.assertTrue(coverage([monitor()],[window(fullscreen=2)])['eDP-1']['fullscreen'])
        self.assertFalse(coverage([monitor()],[window(fullscreen=1)])['eDP-1']['fullscreen'])
    def test_workspace_and_hidden(self):
        for c in [window(workspace={'id':2}),window(hidden=True),window(mapped=False)]:
            self.assertEqual(coverage([monitor()],[c])['eDP-1']['coverage'],0)
        self.assertEqual(coverage([monitor()],[window()],['test'])['eDP-1']['coverage'],0)
    def test_multiple_outputs(self):
        result=coverage([monitor(),monitor(1,1440,'DP-1')],[window(fullscreen=2)])
        self.assertEqual(result['eDP-1']['coverage'],1)
        self.assertEqual(result['DP-1']['coverage'],0)
    def test_dpms(self):
        self.assertFalse(coverage([monitor(dpmsStatus=False)],[])['eDP-1']['dpms'])
    def test_animated_regions_weight(self):
        center=coverage([monitor()],[window(490,190,460,460)])['eDP-1']['coverage']
        corner=coverage([monitor()],[window(0,0,460,460)])['eDP-1']['coverage']
        self.assertGreater(center,corner)

if __name__=='__main__': unittest.main()
