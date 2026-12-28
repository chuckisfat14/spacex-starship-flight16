"""Play-mode input checks in the Studio MCP client. No host keyboard or mouse events."""
from mission_test import *
def get(c,delta='.13'):
    raw=c.exec('''task.wait('''+str(delta)+''')
local w=workspace.FlightPlayback
local cam=workspace.CurrentCamera
local p=game.Players.LocalPlayer.PlayerGui.Pad02
local u=p.Film
local info={menu=u.Controls.Index.Visible,view=u.Controls.view.Text,free=u.Controls.free.Text,visible=u.Visible,restore=p.ShowControls.Visible,speed=w:GetAttribute("PlaybackRate"),sensors=w:GetAttribute("Instruments"),map=w:GetAttribute("Map"),light=w:GetAttribute("Illumination"),mode=w:GetAttribute("Camera"),target=w:GetAttribute("FreeTarget"),phase=w:GetAttribute("State"),place=w:GetAttribute("Scenario"),time=w:GetAttribute("Time"),orb=w:GetAttribute("OrbitView"),center=u.Controls.center.Visible,physics=w:GetAttribute("DebrisMode")}
local function encode(v)return {v.X,v.Y,v.Z} end
local sensors=u:FindFirstChild("Vehicle instruments",true)
if sensors then
    local card=sensors:FindFirstChild("B23",true)
    if card then
        info.dot=card.Online.BackgroundColor3:ToHex()
        for _,v in card:GetChildren() do
            if v:IsA("TextLabel") and v.Text:find("SUPER HEAVY") then info.label=v.TextColor3:ToHex() end
        end
    end
end
info.pos=encode(cam.CFrame.Position)
info.bearing=encode(cam.CFrame.LookVector)
info.distance=(cam.Focus.Position-cam.CFrame.Position).Magnitude
info.size={cam.ViewportSize.X,cam.ViewportSize.Y}
return game.HttpService:JSONEncode(info)''')
    return json.loads(raw)
def click(c,key):
    path="LocalPlayer.PlayerGui.Pad02."+('ShowControls' if key=='ShowControls' else 'Film.Controls.'+key)
    return c.run("user_mouse_input",datamodel_type="Client",actions=[dict(action="mouseButtonClick",mouse_button="left",instance_path=path)])
def keyboard(c,names):
    return c.run("user_keyboard_input",datamodel_type="Client",actions=[dict(action="keyPress",key_code=k) for k in names])
def mouse(c,actions):return c.run("user_mouse_input",datamodel_type="Client",actions=actions)
def test(c,n):
    folder=here/f'flight{n}'
    folder.mkdir(exist_ok=True)
    state={}
    def snap(key,photo=False,delay=.18):
        r=get(c,delay)
        print(key,r['mode'],r.get('target'),ascii(r['view']),r['phase'],round(r['time'],2),round(r['distance'],2),r['sensors'],r['map'],r['menu'],flush=True)
        state[key]=r
        if photo:c.shot(f'flight{n}/V_'+key)
        (folder/'input.json').write_text(json.dumps(state,indent=1))
        return r
    fire(c,"f('mode',8) f('sensors',false) f('map',false) f('lighting',0) f('speed',1) jump(-6.5)")
    ref=snap("baseline")
    print('removed keys',keyboard(c,['R','H','D','X','I','V','C','M','L','T','P','F','O','G','B','N','K','J','Home','LeftBracket','RightBracket','Q','E','A','W','S'])[:144])
    after=snap("afterKeys")
    print("play",keyboard(c,['Space'])[:122],flush=True);a=snap("resumed",delay=.52)
    print("pause",keyboard(c,['Space'])[:122],flush=True);b=snap("paused")
    print("free",click(c,'free')[:150],flush=True)
    startcam=snap("free",True)
    w,h=startcam['size'];x,y=int(w*.47),int(h*.52)
    print("drag",mouse(c,[dict(action="moveTo",x=x,y=y),dict(action="mouseButtonDown",mouse_button="left"),dict(action="wait",wait_time_ms=160),dict(action="moveTo",x=x+158,y=y+45),dict(action="wait",wait_time_ms=72),dict(action="moveTo",x=x+322,y=y-61),dict(action="mouseButtonUp",mouse_button="left")])[:108])
    rot=snap("rotate",True)
    print("zoom",mouse(c,[dict(action="scrollUp",x=x,y=y) for i in range(4)])[:122])
    zoom=snap("zoom",True)
    click(c,'center');reset=snap("recenter")
    fire(c,"jump(85.53)",1.17)
    r=snap("freeOrbit",True)
    click(c,'view');s=snap("freeBooster",True,.63)
    click(c,'view');u=snap("switchBack",True,1)
    click(c,'free');a2=snap("return",False,.62)
    fire(c,"jump(-5)")
    click(c,'sensors');inst=snap("sensors",True)
    click(c,'map');snap("both",True)
    click(c,'sensors');click(c,'map')
    click(c,'scenes');menu=snap("chapters",True)
    click(c,'Index.Choice16');sel=snap("starlink",True,1.25)
    click(c,'scenes');click(c,'Index.CleanView');hid=snap("clean",True)
    click(c,'ShowControls');rest=snap("restored",True)
    fire(c,"f('mode',8) f('sensors',false) f('map',false) jump(-8)")
    print(c.log()[-310:])
    assert all(after[k]==v for k,v in ref.items() if k not in ['pos','bearing','distance'])
    assert a['phase']!='Paused' and b['phase']=='Paused' and b['time']>ref['time']
    assert startcam['mode']==5 and rot['bearing']!=startcam['bearing'] and zoom['distance']<rot['distance']
    assert all(v['time']==b['time'] for v in [startcam,rot,zoom,reset])
    assert abs(reset['distance']-startcam['distance'])<.3
    assert r['target']==u['target']=='S' and r['orb'] and u['orb'] and s['target']=='B' and not s['orb'] and a2['mode']==0
    assert inst['dot']==inst['label'] and inst['dot'].lower()=='ffbe6b'
    assert menu['menu'] and sel['mode']==6 and 80<=sel['time']<85
    assert hid['restore'] and not hid['visible'] and rest['visible'] and not rest['restore']
    print("Input checklist passed",flush=True)
if __name__=='__main__':
    n=int(sys.argv[1]);assert n>=63
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        test(c,n)

