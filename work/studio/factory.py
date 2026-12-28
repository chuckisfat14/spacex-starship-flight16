from sitebuild import *
from landscape import land
def engineConfig():
    src=['return {']
    for name,j in [('B','Booster23/Studio/Booster23.json'),('S','Ship43/Studio/S43_Assembly.json')]:
        params=json.load(open(out/j))['engines']
        src.append(name+'={')
        for x in params:src.append('{Vector3.new('+','.join('%.5f'%t for t in x['roblox'])+'),%.6f},'% (x.get('radius',.65)*3.5))
        src.append('},')
    return '\n'.join(src+['}'])
def colliderConfig():
    outData=['-- Centres and dimensions from the two assembly proxy exports, in local studs.', 'return {']
    for tag in 'BS':
        outData.append(tag+'={')
        for r in rows(tag+'C'):
            cylinder=abs(r['size'][0]-r['size'][2])<.35 and r['size'][0]>4.1 and ('_E' in r['name'] or r['size'][0]>8)
            vec=lambda a:'Vector3.new('+','.join('%.5f'%x for x in a)+')'
            outData.append('{"'+r['name']+'",'+vec(r['ctr'])+','+vec(r['size'])+','+str(cylinder).lower()+'},')
        outData.append('},')
    return '\n'.join(outData+['}'])
def modules(files):
    m=script('ModuleScript','Tower',(out/'Mechazilla/Roblox/MechazillaController.luau').read_text())
    m+=script('ModuleScript','Nozzles',engineConfig())
    m+=script('ModuleScript','BodyVolumes',colliderConfig())
    for n in files:
        m+=script('ModuleScript',n,(p/(n+'.luau')).read_text(encoding='utf-8'))
    return m
def build(portable=False,trial=False,filename=None):
    spawn=item('SpawnLocation','PadWalk',partbase((0,.26,199),(10,.5,10),collide=True,trans=1)+flag('Neutral',True)+xmltag('int','Duration',0))
    extraRep=extraClient=''
    if (p.parent/'starbase/integrate.py').exists() and 'bare' not in sys.argv:
        sys.path.insert(1,str(p.parent/'starbase'))
        import integrate
        site,extraRep,extraClient=integrate.build(portable,trial)
        # Studio can retain an older render mesh when an asset is updated at the same URL.
        if not portable:
            site=site.replace(prefix+'City/',prefix+'City26/')
            extraRep=extraRep.replace(prefix+'City/',prefix+'City26/')
    else:site=ground()
    world=site+spawn+land(portable)
    rep=modules(['Flight','pbr','Portable']+([] if trial else ['Director','Chase','Breakup','Effects','Rig','Overlay','Soundtrack','TowerMap','TowerDamage','Places','Dynamics','TowerScatter']))
    rep+=extraRep
    if portable:
        rep+=(p/'pack.xml').read_text().replace('referent="RBX0','referent="RBX9')
    else:
        world+=''.join(assembly(k) for k in ['S0','B0','T0','P0'])
        rep+=assembly('SF')+assembly('BF')+assembly('RF')+assembly('DF')
    if 'qa' in sys.argv:rep+=folder('SilentTest','')
    src=(p/('trial.luau' if trial else 'Show.luau')).read_text(encoding='utf-8')
    client=script('LocalScript','Flight16',src)+extraClient
    if filename is None:filename=p/('Offline' if portable else 'Full')
    cam=camera((584,154,415),(0,237,67),46)
    server=item('ServerScriptService','ServerScriptService','',script('Script','DebrisContacts',(p/'CollisionSetup.luau').read_text(encoding='utf8')))
    place(filename.with_suffix('.rbxlx'),world,rep,client,other=server,cam=cam)
if __name__=='__main__':build('small' in sys.argv,'trial' in sys.argv,Path(sys.argv[1]))

