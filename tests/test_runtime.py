import sys,types,math
from pathlib import Path
class Vector:
    def __init__(self,x=0,y=0,z=0): self.v=(x,y,z)
    def __sub__(self,b): return Vector(*(a-b for a,b in zip(self.v,b.v)))
    def __mul__(self,b): return Vector(*(a*b for a in self.v))
    def __neg__(self): return self*-1
    def GetLength(self): return math.sqrt(sum(a*a for a in self.v))
    def GetNormalized(self): return self*(1/self.GetLength())
class Desc:
    def __init__(self,id): self.id=id
    def __getitem__(self,i): return self
class Obj:
    def __init__(self,type): self.type=type;self.data={};self.children=[];self.tags=[];self.ud=0
    def __setitem__(self,k,v): self.data[k.id if isinstance(k,Desc) else k[1] if isinstance(k,tuple) else k]=v
    def __getitem__(self,k): return self.data.get(k.id if isinstance(k,Desc) else k[1] if isinstance(k,tuple) else k,0)
    def SetName(self,n): self.name=n
    def GetName(self): return self.name
    def SetRelPos(self,v): self.position=v
    def SetRelRot(self,v): self.rotation=v
    def GetDown(self): return self.children[0] if self.children else None
    def GetNext(self):
        siblings=self.parent.children;i=siblings.index(self)
        return siblings[i+1] if i+1<len(siblings) else None
    def InsertUnder(self,p): self.parent=p;p.children.insert(0,self)
    def InsertUnderLast(self,p): self.parent=p;p.children.append(self)
    def InsertAfter(self,p): self.parent=p.parent;self.parent.children.insert(self.parent.children.index(p)+1,self)
    def InsertTag(self,t): t.owner=self;self.tags.insert(0,t)
    def AddUserData(self,bc): self.ud+=1;return Desc(self.ud)
    def GetObject(self): return self.owner
    def GetTag(self,t): return next((a for a in self.tags if a.type==t),None)
    def SetAllPoints(self,p): self.points=p
    def SetTangent(self,*args): pass
    def Message(self,*args): pass
class Priority(dict):
    def SetPriorityValue(self,k,v): self[k]=v
class Time:
    def __init__(self,t,fps=1): self.t=t/fps
    def Get(self): return self.t
class Doc:
    def __init__(self,fps=30): self.fps=fps;self.t=Time(0);self.max=Time(3);self.loopmax=Time(3);self.min=Time(0);self.loopmin=Time(0);self.objects=[];self.undo=[]
    def GetActiveRenderData(self): return {c.RDATA_XRES:1380,c.RDATA_YRES:1728,c.RDATA_PIXELASPECT:1.0}
    def GetFps(self): return self.fps
    def GetTime(self): return self.t
    def GetMaxTime(self): return self.max
    def GetMinTime(self): return self.min
    def GetLoopMaxTime(self): return self.loopmax
    def GetLoopMinTime(self): return self.loopmin
    def SetMaxTime(self,v): self.max=v
    def SetMinTime(self,v): self.min=v
    def SetLoopMaxTime(self,v): self.loopmax=v
    def SetLoopMinTime(self,v): self.loopmin=v
    def StartUndo(self): pass
    def EndUndo(self): pass
    def InsertMaterial(self,m): pass
    def InsertObject(self,o): self.objects.append(o)
    def AddUndo(self,*args): self.undo.append(args)
    def SetActiveObject(self,*args): pass
class Dialog:
    def __init__(self): self.controls=set();self.values={};self.groups=0;self.closed=False
    def SetTitle(self,title): pass
    def GroupBegin(self,*args): self.groups+=1
    def GroupEnd(self): self.groups-=1
    def GroupBorderSpace(self,*args): pass
    def AddCheckbox(self,id,flags,initw,inith,name): self.controls.add(id)
    def AddButton(self,id,*args,**kwargs): self.controls.add(id)
    AddStaticText=AddComboBox=AddEditNumberArrows=AddButton
    def AddChild(self,*args): pass
    def SetBool(self,id,v): assert id in self.controls;self.values[id]=v
    SetInt32=SetString=SetBool
    def SetFloat(self,id,v,**kwargs): self.SetBool(id,v)
    def GetBool(self,id): return self.values[id]
    GetInt32=GetFloat=GetBool
    def Close(self): self.closed=True
c=types.ModuleType('c4d'); errors=[]
c.gui=types.SimpleNamespace(GeDialog=Dialog,MessageDialog=errors.append)
source=Path('F1_Circuit_Splines.py').read_text()
import re
for name in set(re.findall(r'c4d\.([A-Z][A-Z0-9_]+)',source)): setattr(c,name,name)
c.Onull='null';c.Ocamera='camera';c.Tpython='python';c.Taligntospline='align'
c.Osweep='sweep';c.Osplinecircle='circle';c.Osphere='sphere';c.utils=types.SimpleNamespace(VectorToHPB=lambda v:v)
c.Mmaterial='material';c.Oextrude='extrude';c.Osplinetext='text';c.Ttexture='texture';c.BaseMaterial=Obj
c.Vector=Vector;c.BaseObject=c.BaseTag=Obj;c.SplineObject=lambda n,t:Obj(t)
c.PriorityData=Priority;c.GetCustomDataTypeDefault=lambda dtype:{};c.BaseTime=Time;c.EventAdd=lambda:None
sys.modules['c4d']=c
m=types.ModuleType('target');exec(compile(source,'script','exec'),m.__dict__)
data=m.database()
results=[]
for name,entry in data.items():
    length,curvature=m.bake_geometry(entry['race'],True)
    profile=m.make_profile(length,curvature,330,.8,3,2.5)
    v=profile['speed'];ds=profile['ds']
    assert 0<min(v)<=max(v)<=330/3.6+1e-8
    for i,a in enumerate(v):
        b=v[(i+1)%len(v)]
        assert (b*b-a*a)/(2*ds)<=.8*9.80665+1e-8
        assert (a*a-b*b)/(2*ds)<=3*9.80665+1e-8
        assert a*a*curvature[i]<=2.5*9.80665+1e-8
    assert m.make_profile(length,curvature,250,.8,3,2.5)['lap']>=profile['lap']-1e-7
    assert m.make_profile(length,curvature,330,.4,3,2.5)['lap']>=profile['lap']-1e-7
    assert m.make_profile(length,curvature,330,.8,2,2.5)['lap']>=profile['lap']-1e-7
    assert m.make_profile(length,curvature,330,.8,3,2)['lap']>=profile['lap']-1e-7
    assert m.sample_profile(profile,-1)==(0,0)
    assert m.sample_profile(profile,profile['lap'])==(1,0)
    assert abs(m.sample_profile(profile,profile['lap'],True)[0])<1e-12
    # Within each interval, finite-difference distance agrees with returned speed.
    for i in range(0,len(v),35):
        time=(profile['times'][i]+profile['times'][i+1])/2
        pos,speed=m.sample_profile(profile,time)
        nextpos,_=m.sample_profile(profile,time+.00001)
        assert abs((nextpos-pos)*length/.00001-speed/3.6)<.001
    doc=Doc();root=m.build(doc,data,(name,1200,0,0,True,[True,True,True],True,73))
    rig=root.children[-1];tag=rig.GetTag(c.Tpython);align=rig.GetTag(c.Taligntospline)
    env={'op':tag,'doc':doc};exec(tag[c.TPYTHON_CODE],env);ids=env['IDS']
    for fps in (24,30,60):
        doc.fps=fps;doc.t=Time(profile['lap']/3);env['main']()
        assert abs(align[c.ALIGNTOSPLINETAG_POSITION]-m.sample_profile(profile,profile['lap']/3)[0])<1e-8
    old=env['_cache_profile'];env['main']();assert old is env['_cache_profile']
    rig[ids['top']]=200.;env['main']();assert env['_cache_profile'] is not old
    assert rig[ids['lap']]>=profile['lap']
    rig[ids['top']]=0.;env['main']();assert align[c.ALIGNTOSPLINETAG_POSITION]==0 and 'Invalid' in rig[ids['status']]
    rig[ids['simulation']]=False;rig[ids['duration']]=100;doc.t=Time(50);env['main']();assert align[c.ALIGNTOSPLINETAG_POSITION]==.5
    rig[ids['loop']]=True;doc.t=Time(150);env['main']();assert align[c.ALIGNTOSPLINETAG_POSITION]==.5
    assert doc.max.Get()>=profile['lap']
    results.append((name,round(length),round(profile['lap'],2),round(min(v)*3.6,1),round(max(v)*3.6,1)))
# Analytic straight and circular limits.
p=m.make_profile(1000,[0]*100,360,1,1,1);assert abs(p['lap']-10)<1e-8
p=m.make_profile(2*math.pi*100,[.01]*100,360,1,1,1)
assert abs(p['speed'][0]-math.sqrt(9.80665*100))<1e-8
# Constraint propagation across start/finish: braking into a corner near index zero.
p=m.make_profile(1000,[.1]+[0]*99,360,1,2,1)
assert p['speed'][-1]<p['speed'][60]
for invalid in (0,-1,float('nan'),float('inf')):
    try:m.make_profile(1000,[.01]*100,invalid,1,1,1)
    except ValueError:pass
    else:raise AssertionError('Invalid parameter accepted')
d=m.CircuitDialog(sorted(data));assert d.CreateLayout() and d.groups==0;d.InitValues();d.Command(210,None);assert not errors
print('PASS: all 19 circuits, speed/grip/acceleration/braking limits including seam, parameter sensitivity, exact within-interval timing, runtime cache/invalidation, FPS independence, invalid inputs, constant/loop modes, hierarchy and complete dialog.')
print('Circuit | length m | lap s | min km/h | max km/h')
for result in results:print(result)
for name in data:
    for plane in (0,1):
        doc=Doc();root=m.build(doc,data,(name,1200,45,plane,True,[True,True,True],True,73))
        rig=root.children[-1];camera=rig.children[0];hud=camera.GetDown()
        assert camera.position.v==(0,.6,0)
        assert camera.rotation.v[1]<0 and camera.rotation.v[2]>0
        text_objects=[o for o in hud.children if o.name.startswith('HUD_')]
        assert len(text_objects)==8
        assert all(o.type==1019268 and o[c.MGTEXTOBJECT_SPLINEMOVE]==0 and not o.children for o in text_objects)
        lookup={o.name:o for o in text_objects}
        assert lookup['HUD_track'].position.v[0]==-142
        assert lookup['HUD_speed'].position.v[1]<0
        assert lookup['HUD_accelerating'][c.PRIM_TEXT_ALIGN]==c.PRIM_TEXT_ALIGN_RIGHT
        mini=hud.children[-1];assert mini.position.v[0]>0 and mini.position.v[1]>0
        sweep,marker=mini.children;path=sweep.children[1]
        follow=marker.GetTag(c.Taligntospline)
        assert follow[c.ALIGNTOSPLINETAG_LINK] is path
        assert follow[c.EXPRESSION_PRIORITY][c.PRIORITYVALUE_PRIORITY]==2
        assert max(v.v[0] for v in path.points)-min(v.v[0] for v in path.points)<=60+1e-8
        assert max(v.v[1] for v in path.points)-min(v.v[1] for v in path.points)<=72+1e-8
        tag=rig.GetTag(c.Tpython);env={'op':tag,'doc':doc};exec(tag[c.TPYTHON_CODE],env);ids=env['IDS']
        alignment=rig.GetTag(c.Taligntospline)
        for t in (0,25,3,65,1000,-1):
            doc.t=Time(t);env['main']()
            assert follow[c.ALIGNTOSPLINETAG_POSITION]==alignment[c.ALIGNTOSPLINETAG_POSITION]
            assert lookup['HUD_speed'][c.PRIM_TEXT_TEXT].endswith(' km/h')
        rig[ids['loop']]=True;doc.t=Time(1000);env['main']()
        assert follow[c.ALIGNTOSPLINETAG_POSITION]==alignment[c.ALIGNTOSPLINETAG_POSITION]
        rig[ids['top']]=0;env['main']();assert follow[c.ALIGNTOSPLINETAG_POSITION]==0
print('PASS: 19 circuits x 2 planes; zero-depth native Text, portrait anchors, raised/downward camera direction, mini-map bounds/hierarchy and exact shared progress during scrubbing, looping and errors.')
