"""Compare high-altitude lens and horizon variants in our temporary Studio playtest."""
from crashtest import *
def trial(c,name,part):
    start(c)
    code="""local r=game:GetService("RunService")
        local L=game:GetService("Lighting")
        local F=require(game.ReplicatedStorage.Flight)
        local w=workspace.FlightPlayback
        w.Director:Fire("mode",1)
        w.Director:Fire("hide")
        local start=L.FogColor
        w:SetAttribute("Cloud",0)
        w:SetAttribute("Lens",0)
        local atm = Instance.new('Atmosphere')
        atm.Offset=.19 atm.Haze=.72 atm.Glare=.17
        atm.Color=Color3.fromRGB(226,237,249) atm.Decay=Color3.fromRGB(96,127,155)
        r:BindToRenderStep("QA horizon",Enum.RenderPriority.Camera.Value+20,function()
            local cam=workspace.CurrentCamera
            local lens=w:GetAttribute("Lens")
            local t=w:GetAttribute("Playhead")
            if lens>0 then
                local V=Vector3.new
                local function side(x,y,z) return F.bearing:VectorToWorldSpace(V(x,y,z)) end
                local _,bp0=F.pose("B",t)
                local _,up0=F.pose("S",t)
                local bp,up=bp0.Position,up0.Position
                local k=math.clamp((t-24.4)/6.1,0,1)
                local gap=(up-bp)
                local eye,at,deg
                if lens==1 then
                    eye=up+gap.Unit*(252+85*k)+side(102-73*k,0,68+78*k)
                    at=up:Lerp(bp,.124-.051*k) deg=43-3*k
                elseif lens==2 then
                    eye=up+gap.Unit*(309+105*k)+side(-102-58*k,0,97-72*k)
                    at=up:Lerp(bp,.152-.061*k) deg=39-2*k
                elseif lens==3 then
                    eye=bp-gap.Unit*(292+95*k)+side(152-54*k,0,44+88*k)
                    at=bp:Lerp(up,.112-.064*k) deg=44-2*k
                elseif lens==4 then
                    eye=up+gap.Unit*(283+81*k)+side(144-124*k,0,47+118*k)
                    at=up:Lerp(bp,.124-.046*k) deg=43-4*k
                else
                    eye=bp+side(-345+118*k,199-87*k,386+91*k)
                    at=bp deg=41.5
                end
                cam.CFrame=CFrame.lookAt(eye,at) cam.FieldOfView=deg cam.Focus=CFrame.new(at)
            end
        end)
        w:GetAttributeChangedSignal("Cloud"):Connect(function()
            local sky=w:GetAttribute("Cloud")
            if sky>2 then
                atm.Density=if sky==3 then .205 elseif sky==4 then .115 else .26
                atm.Offset=if sky==5 then .48 else .21
                atm.Haze=if sky==5 then 1.15 else .72
                atm.Parent=L
            else
                atm.Parent=nil
                L.FogEnd=if sky==0 then 13700 elseif sky==1 then 21200 else 27200
                L.FogStart=if sky==0 then 1080 elseif sky==1 then 1750 else 2400
                L.FogColor=if sky==0 then start elseif sky==1 then Color3.fromRGB(184,227,244) else Color3.fromRGB(197,231,243)
            end
        end)
        return 'ready' """
    print(c.exec(code),flush=True)
    def shot(k,j,t):
        cmd=f"""local w=workspace.FlightPlayback local b=w.Director
            b:Fire("seek",{t}) b:Fire("pause")
            w:SetAttribute("Lens",{j}) w:SetAttribute("Cloud",{k})
            return w:GetAttribute("State") """
        c.exec(cmd);time.sleep(.24)
        c.shot(f"{name}sky{k}{j}t{round(t)}")
    if '1' in part:
        for k in [1,2,3,4,5]:
            for t in [0,18,34.4,50,58]:shot(k,0,t)
            print("Sky",k,flush=True)
    if '2' in part:
        for j in (1,2,3,4):
            for t in (24.5,26,28,30.48):shot(1,j,t)
            print("Lens",j,flush=True)
    print(c.log()[-350:])
if __name__=='__main__':
    name=sys.argv[1]
    with Project(name+'.rbxlx') as c:
        try:trial(c,name,sys.argv[2] if len(sys.argv)>2 else '12')
        finally:c.play(False)
