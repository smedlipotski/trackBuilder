import types,sys,math
from pathlib import Path
class V:
    def __init__(self,*v):self.v=v
class O(dict):
    def __init__(self,*args):super().__init__();self.children=[];self.tags=[];self.ud=100
    def SetName(self,n):self.name=n
    def InsertUnderLast(self,o):self.parent=o;o.children.append(self)
    InsertUnder=InsertUnderLast
    def SetAllPoints(self,p):self.points=p
    def Message(self,*a):pass
    def InsertTag(self,t):self.tags.append(t)
    def SetPolygon(self,i,p):pass
    def AddUserData(self,b):self.ud+=1;return self.ud
c=types.ModuleType('c4d');c.gui=types.SimpleNamespace(GeDialog=object)
s=Path('F1_Circuit_Splines.py').read_text()
import re
for k in set(re.findall(r'c4d\.([A-Z][A-Z0-9_]+)',s)):setattr(c,k,k)
c.Onull='null';c.Oextrude='extrude';c.Mmaterial='mat';c.Ttexture='texture'
c.Vector=V;c.BaseObject=c.BaseMaterial=c.BaseTag=c.SplineObject=c.PolygonObject=O;c.CPolygon=lambda *a:a
c.GetCustomDataTypeDefault=lambda t:{};sys.modules['c4d']=c
m=types.ModuleType('target');exec(compile(s,'script','exec'),m.__dict__)
data=m.database();center,left,right,race,_=m.geometry(data['Montreal']);env=m.environment_database()
assert env['alignment_rms_m']<2 and env['counts']['building']==223
assert sum(f['estimated'] for f in env['features'])==221
for angle in (0,45,135):
    for plane in (0,1):
        root=O();m.create_montreal_environment(root,[center,left,right,race],1200,angle,plane)
        groups={o.name:o for o in root.children[0].children}
        track=groups['Track'].children[0]
        expected=m.transformed([center,left,right,race],1200,angle,plane)
        for a,b in zip(track.points,expected[1]+expected[2]):
            for k in ((0,2) if plane==0 else (0,1)):assert abs(a.v[k]-b[k])<1e-7
        assert len(groups['Building'].children)==223
        assert groups['Road'].children[0].points
# Every included poly is finite; no invented height metadata.
for f in env['features']:
    assert all(math.isfinite(v) for p in f['points'] for v in p)
    if f['kind']=='building':assert 2<=f['height']<=150
print('PASS: map provenance/counts; finite geometry; 223 buildings; exact planar alignment to generated track across 3 rotations and both planes; roads built.')
