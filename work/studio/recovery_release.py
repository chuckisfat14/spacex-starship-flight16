"""Local release verification and handoff. Never connects to an upload service."""
from release import *
import shutil
stage=p/'recovery'
def verify(q0,q1,n0,n1):
    info={}
    for kind,base,n,qa in [('local','Flight16',n0,q0),('portable','Flight16_Portable',n1,q1)]:
        target=stage/(base+'.rbxlx')
        data=(p/f'LocalRun{n}Final.rbxlx').read_bytes()
        target.write_bytes(data)
        baseline=(p/f'LocalRun{qa}Final.rbxlx').read_bytes()
        assert len(baseline)-len(data)==139
        x=baseline.index(b'<string name="Name">SilentTest</string>')
        initial=baseline.rindex(b'<Item class="Folder"',0,x)
        # Removing the QA flag shifts generated instance IDs by one. Keep
        # their reference graph intact and compare all other bytes.
        def normalize(src):
            bound={k:str(j).encode() for j,k in enumerate(re.findall(br'referent="(RBX[0-9A-Fa-f]{32})"',src))}
            return re.sub(br'RBX[0-9A-Fa-f]{32}',lambda r:bound[r.group(0)],src)
        assert normalize(data)==normalize(baseline[:initial]+baseline[initial+139:])
        info[kind],scripts=edition(base,f'LocalRun{qa}Final',kind=='portable',stage)
        if kind=='local':
            assert set(collect(target))==set(rows('bundle_keys'))
            code=scripts
        else:assert scripts==code
        assert not {'WalkCycle.luau','Suit.luau'} & set(scripts)
        assert all('LoadAnimation(' not in s for s in scripts.values())
        assert all(token not in s for s in scripts.values() for token in ('AnimationPlayed:Connect','plainMovement','stopWalk','GetPlayingAnimationTracks','WalkAnim','RunAnim','walkanim','runanim'))
        assert not any(obj.get('class')=='Animation' or obj.findtext("Properties/string[@name='Name']")=='Animate' for obj in ET.fromstring(data).iter('Item'))
        for term in ('Enum.ProximityPromptStyle.Default','KeyboardKeyCode=Enum.KeyCode.E','HoldDuration=.38','ColorSequence.new(rgb(0,0,0))','Ragdoll','BallSocketConstraint'):
            assert term in code['Rider.luau'],term
        print(kind,info[kind]['bytes'],info[kind]['scripts'],info[kind]['objects'],flush=True)
    d=stage/'Source'
    d.mkdir(exist_ok=True)
    for name,src in code.items():(d/name).write_bytes(src.encode('utf8'))
    assert set(f.name for f in d.glob('*.luau'))==set(code)
    subprocess.run([p.parent/'booster/runtime/luau/luau-compile.exe','--null',*sorted(d.glob('*.luau'))],check=True)
    info['source']={key:digest(s.encode()) for key,s in code.items()}
    info['content']=rows('bundle_meta')
    assert info['content']['sha256']==digest((stage/'Flight16_Stack.zip').read_bytes())
    assert all(digest((install/rel).read_bytes())==sha for rel,sha in rows('bundle_keys').items())
    (stage/'manifest.json').write_text(json.dumps(info,indent=1))
    print('Checked all scripts, QA pair, archive, and installation.')
def install_files():
    assert (stage/'manifest.json').exists()
    info=json.loads((stage/'manifest.json').read_text())
    for rec in [info['local'],info['portable']]:
        b=stage/rec['filename']
        assert digest(b.read_bytes())==rec['sha256']
        assert not (rb/(b.name+'.lock')).exists()
    backup=p/'preDeployment'
    backup.mkdir(exist_ok=True)
    def update(src,dst):
        if dst.exists() and digest(dst.read_bytes())==digest(src.read_bytes()):return
        if dst.exists():
            old=backup/dst.relative_to(rb)
            old.parent.mkdir(exist_ok=True,parents=True)
            if not old.exists():shutil.copyfile(dst,old)
        shutil.copyfile(src,dst)
        assert digest(dst.read_bytes())==digest(src.read_bytes())
    for key in ('Hoist.ogg','Truck.ogg'):update(stage/key,rb/'Audio'/key)
    for key in ('Flight16_Stack.zip','Flight16_Portable.rbxlx','Flight16.rbxlx'):update(stage/key,rb/key)
    for src in (stage/'Source').glob('*.luau'):update(src,rb/'Source'/src.name)
    assert len(list((rb/'Source').glob('*.luau')))==len(info['source'])
    print('Both Studio editions, source mirrors, sound and content paths verified.')
if __name__=='__main__':
    if sys.argv[1]=='install':install_files()
    else:verify(*sys.argv[1:])

