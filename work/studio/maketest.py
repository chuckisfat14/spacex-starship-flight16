from pathlib import Path
import html
P=Path(__file__).resolve().parent
def instance(cls,name,content='',children=''):
    return f'<Item class="{cls}"><Properties><string name="Name">{name}</string>{content}</Properties>{children}</Item>'
def script(path,cls,name):
    code=html.escape(path.read_text(encoding='utf-8'),quote=False)
    return instance(cls,name,'<ProtectedString name="Source">'+code+'</ProtectedString>')
local=script(P/'probe.luau','LocalScript','Checks')
tower=script(P.parents[1]/'outputs/Mechazilla/Roblox/MechazillaController.luau','ModuleScript','MechazillaController')
services=instance('Workspace','Workspace','<bool name="StreamingEnabled">false</bool>',instance('SpawnLocation','SpawnLocation','<bool name="Anchored">true</bool><Vector3 name="size"><X>34</X><Y>4</Y><Z>24</Z></Vector3>'))+instance('ReplicatedStorage','ReplicatedStorage','',tower)+instance('StarterPlayer','StarterPlayer','',instance('StarterPlayerScripts','StarterPlayerScripts','',local))
(P/'LaunchLab.rbxlx').write_text('<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="4"><External>null</External><External>nil</External>'+services+'</roblox>',encoding='utf-8')

