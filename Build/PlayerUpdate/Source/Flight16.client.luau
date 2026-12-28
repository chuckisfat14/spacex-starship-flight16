-- This is a local cinematic. Each viewer controls their own session.
local rs=game:GetService("ReplicatedStorage")
local run=game:GetService("RunService")
local input=game:GetService("UserInputService")
local player=game:GetService("Players").LocalPlayer
local view=require(rs:WaitForChild("Overlay")).new()
local function begin()
    local clock=os.clock()
    local F=require(rs.Flight)
    local R=require(rs.Recovery)
    local Director=require(rs.Director)
    local PBR=require(rs.pbr)
    local Portable=require(rs.Portable)
    local cam=workspace.CurrentCamera
    local hud=game:GetService("StarterGui")
    pcall(function() hud:SetCoreGuiEnabled(Enum.CoreGuiType.PlayerList,false) end)
    local portable=rs:WaitForChild("Packed",60)~=nil
    assert(portable,"Missing embedded models")
    local testing=rs:FindFirstChild("SilentTest")~=nil
    local music=require(rs.Soundtrack).new(portable,testing)
    local st={cam=0,speed=1,t=F.start,walk=false,pause=false,ended=false,hide=false,audio=music,
        sensors=false,map=false,lighting=0}
    cam.CameraType=Enum.CameraType.Scriptable
    cam.CFrame=CFrame.lookAt(Vector3.new(600,217,650),Vector3.new(0,225,60))
    local all,models={},{}
    local function showProgress(a,label)
        view:progress(a,label)
    end
    local shoreReady=not portable
    if portable then
        task.spawn(function()
            local ok,err=pcall(function()
                local a=game:GetService('AssetService')
                local maps={}
                for _,key in {"Boca","East","West","Scrub"} do
                    local im=Portable.image(key)
                    local result,tex=a:CreateDataModelContentAsync(Content.fromObject(im))
                    im:Destroy()
                    assert(result.Name=="Success",tostring(result))
                    maps[key]=tex
                end
                for _,source in {"Banks","Scrub"} do
                    local land=Portable.model(source,source=="Banks" and "Coast" or "Dune vegetation",Vector3.zero,function() end)
                    for _,part in land:GetDescendants() do
                        if part:IsA("MeshPart") then
                            part.TextureContent=maps[part.Finish.Value]
                            part.CastShadow=source=="Scrub"
                        end
                    end
                    land.Parent=workspace
                    print("F16",source,#land.Land:GetChildren())
                end
            end)
            if not ok then warn("F16 terrain",err) end
            shoreReady=true
        end)
    end
    local tasks={
        {'T','T0','Tower2',Vector3.zero,"Tower 2"},
        {'P','P0','Mount',Vector3.zero,"Launch mount"},
        {'S','S0','Ship43',Vector3.new(0,266,117.25),"Ship 43"},
        {'B','B0','Booster23',Vector3.new(0,12.95,117.25),"Super Heavy"},
        {'SF','SF','SF',Vector3.zero,"Ship fragments"},
        {'BF','BF','BF',Vector3.zero,"Booster fragments"},
        {'RF','RF','RF',Vector3.zero,"Hull panels"},
        {'DF','EF','DF',Vector3.zero,"Tower sections"}}
    for i,row in ipairs(tasks) do
        local home=if #row[1]==2 then rs else workspace
        local function progress(f) showProgress((i-1+f)*.66/#tasks,row[5]) end
        progress(0)
        local model=if portable then Portable.model(row[2],row[3],row[4],progress) else home:WaitForChild(row[3],30)
        assert(model,"Missing "..row[3])
        model.Parent=home
        table.insert(all,model)
        models[row[1]]=model
    end
    if not shoreReady then showProgress(.66,"Boca Chica") repeat task.wait() until shoreReady end
    local city=workspace:FindFirstChild("Starbase")
    if city then
        local timeout=os.clock()+25
        while os.clock()<timeout and city:GetAttribute("Status")~="Ready" and city:GetAttribute("Status")~="Error" do
            showProgress(.66+.005*(city:GetAttribute("Progress") or 0),"Starbase")
            task.wait(.1)
        end
        if city:GetAttribute("Status")~="Ready" then warn("Starbase loading",city:GetAttribute("Issue") or "in background") end
    end
    local rig=require(rs.Rig).new(models)
    local decoder=if portable then Portable.image else nil
    local night=require(rs.Night).new(function(u) showProgress(.665+.036*u,"Starbase lighting") end)
    local convoy=require(rs.Convoy).new(function(u) showProgress(.701+.022*u,"Booster transport") end)
    local painted,total=PBR.paint(all,decoder,function(pct,name) showProgress(.723+.187*pct,"Surface materials") end)
    print("F16 materials",painted,total)
    local orbit=require(rs.Orbit).new(models.S,function(u) showProgress(.91+.063*u,"Earth and atmosphere") end)
    local ground=require(rs.GroundDetail).new(portable)
    local cinema=require(rs.Cinema).new(orbit)
    local free=require(rs.FreeCam).new(st)
    local rider
    showProgress(.975,"Exhaust and deluge")
    local fx=require(rs.Effects).new(models,decoder,orbit)
    local debris=require(rs.Breakup).new(models)
    local damage=require(rs.TowerDamage).new(models,rig.tower)
    local nav=require(rs.Places).new(st,cam,player)
    local marker=Instance.new("Folder")
    marker.Name="FlightPlayback"
    local data=require(rs.Sensors).new(marker)
    st.data=data
    local physics=require(rs.Dynamics).new(marker)
    st.physics=physics physics.fx=fx
    damage.dynamics=physics debris.dynamics=physics
    marker:SetAttribute('Version',"PublishHD-2")
    marker:SetAttribute("PlaybackRate",st.speed)
    marker:SetAttribute("Materials",painted)
    marker:SetAttribute("Meshes",total)
    local function character(walk)
        if walk then nav:place(nav.index,st.fly) return end
        cam.CameraType=Enum.CameraType.Scriptable
        local ch=player.Character
        local root=ch and ch:FindFirstChild("HumanoidRootPart")
        local hum=ch and ch:FindFirstChildOfClass("Humanoid")
        if not root or not hum then return end
        root.Anchored=true hum.AutoRotate=false
        root.AssemblyLinearVelocity=Vector3.zero
        root.AssemblyAngularVelocity=Vector3.zero
        ch:PivotTo(CFrame.new(-7,-15,2))
    end
    player.CharacterAdded:Connect(function(ch)
        ch:WaitForChild("HumanoidRootPart",10)
        task.wait(.15)
        character(st.walk)
    end)
    showProgress(.982,"Director")
    local lastHud=-100
    local function paint(force)
        local t=st.t
        local playing=not (st.walk or st.pause or st.ended or st.menu)
        if force or playing then
            rig:pose(t)
            convoy:step(t,F.recovery and not st.walk)
            local contact=damage:step(t)
            if contact~=st.contact then
                st.contact=contact
                marker:SetAttribute("Contact",if contact then contact.cell else nil)
                marker:SetAttribute("Collapse",contact and contact.collapse or false)
            end
            fx:step(t)
            debris:step(t)
        end
        data:step(t,force)
        physics:tick(t,playing)
        fx:pause(not playing,st.speed)
        cinema:draw(cam,t,st,debris,damage)
        if force or math.abs(t-lastHud)>.038 then
            view:draw(t,st)
            lastHud=t
        end
    end
    local loaded
    local function configure(mode)
        if loaded==mode then return end
        damage:reset()
        F.prepare(mode)
        F.resolve(damage:scan())
        damage:prime()
        debris:prepare()
        music:scene()
        marker:SetAttribute('Duration',F.finish-F.start)
        marker:SetAttribute('ImpactB',F.hit.B)
        marker:SetAttribute('ImpactS',F.hit.S)
        marker:SetAttribute("Scenario",F.modes[mode])
        local ev=F.events[1]
        marker:SetAttribute("TowerTime",ev and ev.time or nil)
        marker:SetAttribute("TowerSpeedMps",ev and ev.speed or nil)
        marker:SetAttribute("TowerStage",ev and ev.kind or nil)
        loaded=mode
    end
    local function restart(mode,full,cue,preserve,camera)
        free:release()
        nav:leave()
        local keep=preserve and rider and rider:beginLaunch()
        if rider and not keep then rider:cancel() end
        rig:walkVolumes(false)
        physics:reset(-10)
        configure(mode)
        st.cue=cue st.startCam=camera or 0
        st.t=if full then F.start elseif type(cue)=="number" then cue elseif cue then F.hit[cue]-(if cue=="B" then 3.54 else 3.11) else F.intro()
        -- A late scene starts with earlier wreckage already on the ground.
        -- Launch only the physical bodies whose contacts occur after this cue.
        physics.since=st.t
        st.walk=false st.fly=false st.cam=st.startCam st.pause=false st.ended=false st.hide=false st.menu=false st.wreck=false
        damage:reset()
        fx:reset(st.t)
        if not keep then character(false) end
        paint(true)
    end
    local function explore()
        free:release()
        if rider then rider:cancel() end
        if st.walk then restart(8,true) return end
        if st.t>=math.min(F.hit.B,F.hit.S) or st.contact then
            st.fly=true st.wreck=true
        else
            restart(8,true)
        end
        st.walk=true st.menu=false st.hide=false
        rig:walkVolumes(true)
        nav:route()
        character(true)
        paint(true)
    end
    local function command(key,x)
        if st.riderWaiting then
            if key=="walk" or key=="launch" then restart(8,true,nil,true) return end
            if key=="choice" or key=="pause" or key=="view" or key=="reset" then rider:detach() end
        end
        if not st.walk and key=="free" then
            st.menu=false
            free:toggle()
        elseif not st.walk and key=="center" and st.cam==5 then free:reset()
        elseif not st.walk and st.cam==5 and (key=="target" or key=="view") then
            free:switch(if x=="B" or x=="S" then x elseif st.freeFocus=="S" then "B" else "S")
        elseif key=="flyMotion" then
            nav.motion=x
        elseif key=="flyRate" then st.cruise=((st.cruise or 1)+1)%3
        elseif key=="framing" and run:IsStudio() and st.cam==5 and type(x)=="table" then
            free:rotate(x[1],x[2])
            free:zoom(x[3])
            if x[4] then free.pan=x[4] end
        elseif key=="sensors" then
            st.sensors=if type(x)=="boolean" then x else not st.sensors
            st.menu=false st.hide=false
        elseif key=="map" then
            st.map=if type(x)=="boolean" then x else not st.map
            st.menu=false st.hide=false
        elseif key=="lighting" then
            st.lighting=if type(x)=="number" then x%3 else ((st.lighting or 0)+1)%3
            marker:SetAttribute("Illumination",({"Mission","Night","Day"})[st.lighting+1])
        elseif key=="walk" then explore() return
        elseif key=="reset" and not st.walk then restart(F.mode,false,st.cue,nil,st.startCam) return
        elseif key=="launch" then restart(if st.walk or F.graze then 8 else F.mode,true) return
        elseif key=="physics" and not st.walk then
            physics.mode=if x=="Live" or x=="Authored" then x elseif physics.mode=="Authored" then "Live" else "Authored"
            marker:SetAttribute("DebrisMode",physics.mode)
            if not F.recovery then restart(F.mode,false,st.cue) return end
        elseif key=="speed" and not st.walk then
            st.speed=if type(x)=="number" then math.clamp(x,.25,1) elseif st.speed==1 then .5 elseif st.speed==.5 then .25 else 1
            marker:SetAttribute("PlaybackRate",st.speed)
            physics:setSpeed(st.speed)
        elseif key=="scenes" then st.menu=not st.menu st.hide=false
        elseif key=="choice" then
            st.menu=false
            if st.walk then nav:place(x,st.fly)
            elseif x==6 or x==7 then restart(1,false,if x==6 then "B" else "S") return
            elseif x==15 then explore() return
            elseif view.chapters[x] then
                local chapter=view.chapters[x]
                restart(8,false,chapter[2],nil,chapter[3]) return
            elseif F.modes[x] then restart(x,false) return end
        elseif key=="mode" and F.modes[x] then restart(x,false) return
        elseif key=="audio" then if not testing then music:mute(not music.muted) end
        elseif key=="clean" or key=="hide" then
            st.hide=not st.hide st.menu=false st.restore=st.hide and key=="clean"
        elseif key=="orbit" and F.recovery and not st.walk then st.cam=if st.cam==2 then 0 else 2
        elseif key=="ground" and F.recovery and not st.walk then st.cam=if st.cam==3 then 0 else 3
        elseif key=="view" and not st.walk then st.cam=if st.cam>=4 then 0 else st.cam+1
        elseif key=="chase" and not st.walk then st.cam=if st.cam==4 then 0 else 4
        elseif key=="pause" and not st.walk then
            st.menu=false
            if st.ended then restart(F.mode,false,st.cue,nil,st.startCam) return else st.pause=not st.pause end
        elseif key=="timeline" or key=="seek" and type(x)=="number" then
            if st.walk then restart(F.mode,false,st.cue) end
            st.menu=false st.ended=false st.pause=false
            if key=="timeline" and physics.mode=="Live" then
                -- Give a tap near a contact tick enough lead-in to run the physical breakup.
                for _,ht in {if F.graze then F.events[1].time else F.hit.B,F.hit.S} do
                    if math.abs(x-ht)<.76 then x=ht-1.26 break end
                end
            end
            st.t=math.clamp(x,F.start,F.finish)
            physics:reset(st.t)
            fx:reset(st.t) damage:reset()
        elseif key=="angle" then
            if x==5 and st.cam~=5 then free:toggle()
            else st.cam=math.clamp(x,0,6) end
        elseif st.walk then
            if key=="reset" or key=="pause" then nav:place(nav.index+(if key=="reset" then 1 else -1),st.fly)
            elseif key=="view" then nav:place(nav.index,not st.fly,true) end
        end
        paint(true)
    end
    rider=require(rs.Rider).new(st,models,marker,function(kind) restart(8,true) end,orbit)
    view:ready(command)
    local instruments=require(rs.Instruments).new(view.wrap,command)
    -- Only playback consumes a key. Walk, chat and platform prompts stay native.
    input.InputBegan:Connect(function(io)
        if io.KeyCode==Enum.KeyCode.Space and not st.walk and not st.ended and not input:GetFocusedTextBox() then
            command("pause")
        end
    end)
    restart(8,true)
    marker.Parent=workspace
    if run:IsStudio() then
        local control=Instance.new("BindableEvent")
        control.Name="Director" control.Parent=marker
        control.Event:Connect(command)
    end
    print("F16 READY",marker:GetAttribute("Version"),os.clock()-clock)
    local sample,waiting=-100,nil
    run:BindToRenderStep("Launch simulation",Enum.RenderPriority.Camera.Value+1,function(dt)
        if not st.walk and not st.pause and not st.ended and not st.menu then
            st.t=math.min(st.t+math.min(dt,.1)*st.speed,F.finish)
            if st.t>=F.finish then st.ended=true paint(true) end
        end
        if st.walk then nav:step(dt) else paint(false) end
        rider:step(dt)
        free:draw(cam,st.t,orbit,dt)
        local active=not (st.walk or st.pause or st.ended or st.menu)
        local spaceRoot=if st.inOrbit then orbit:root() else nil
        local b,bp,bd,s,sp,sd=F.engineLoad(st.t,cam.CFrame.Position,spaceRoot,active)
        music:step(st.t,active,dt,st,b,bp,bd,s,sp,sd)
        local amplitude=cinema:vibration(cam,st,st.t,b,bd,s,sd)
        if testing then
            marker:SetAttribute("EngineB",b) marker:SetAttribute("EngineS",s)
            marker:SetAttribute("ShakeLimit",amplitude)
            marker:SetAttribute("SoundDistance",math.min(50000,bd,sd))
        end
        ground:step(cam,dt)
        fx:billboards(cam)
        if waiting~=st.riderWaiting then waiting=st.riderWaiting view:draw(st.t,st) end
        instruments:update(st)
        night:draw(st.t,cinema.night or 0,cam,rig,st.inOrbit,st.contact)
        if testing then marker:SetAttribute("Playhead",st.t) end
        if math.abs(st.t-sample)>.09 or st.walk or st.pause or st.ended or st.menu then
            marker:SetAttribute("Time",st.t)
            marker:SetAttribute("Instruments",instruments.sensorPanel.Visible)
            marker:SetAttribute("Map",instruments.mapPanel.Visible)
            marker:SetAttribute("OrbitView",st.inOrbit)
            marker:SetAttribute("Camera",st.cam)
            marker:SetAttribute("FreeTarget",if st.cam==5 then st.freeFocus else nil)
            marker:SetAttribute("Released",if F.recovery then R.released(st.t) else 0)
            marker:SetAttribute("BayOpen",if F.recovery then R.door(st.t) else 0)
            marker:SetAttribute("NightFactor",cinema.night)
            marker:SetAttribute("Illumination",({"Mission","Night","Day"})[(st.lighting or 0)+1])
            marker:SetAttribute("RailHeight",rig.tower.state.height)
            marker:SetAttribute("ArmL",rig.tower.state.left)
            marker:SetAttribute("ArmR",rig.tower.state.right)
            marker:SetAttribute("State",if st.walk then (if st.fly then "Fly" else "Walk") elseif st.ended then "Complete" elseif st.menu then "Menu" elseif st.pause then "Paused" else F.phase(st.t))
            marker:SetAttribute("Location",st.walk and st.place or nil)
            sample=st.t
        end
    end)
end
local ok,err=xpcall(begin,debug.traceback)
if not ok then
    warn("F16 FAILED",err)
    if view.msg and view.msg.Parent then
        local hint="Load failed. See F9 for the client error."
        if string.find(err,"budget") then hint="Out of graphics memory. Rejoin on a larger device."
        elseif string.find(err,"Editable") then hint="Check Mesh / Image APIs for this experience." end
        view:progress(1,hint)
    end
end
