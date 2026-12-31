local F=require(script.Parent.Flight)
local Sensors=require(script.Parent.Sensors)
local Propellant=require(script.Parent.Propellant)
local Theme=require(script.Parent.HudTheme)
local R=require(script.Parent.Recovery)
local nozzles=require(script.Parent.Nozzles)
local points=require(script.Parent.Places).points
local gui=game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
local input=game:GetService("UserInputService")
local V=Vector2.new
local U=UDim2.new
local white=Color3.fromRGB(246,249,251)
local light,dark=Theme.launch.hint,Theme.launch.menu
local stageColor=Theme.stage
local amber,accent=stageColor.B,stageColor.S
local actionRed=Color3.fromRGB(255,112,114)
local regular=Enum.Font.GothamMedium
local bold=Enum.Font.GothamBold
local code=Enum.Font.RobotoMono
local views={"Auto","Booster","Onboard","Ground","Ship"}
local propLabels={estimate="EST. PROPELLANT",offloading="OFFLOADING",offloaded="OFFLOADED",unavailable="PROPELLANT"}
local View={}
View.chapters={
    [8]={"Double recovery",-10,0},[9]={"Booster catch",45,0},[10]={"Unload and transfer",81,0},
    [11]={"Convoy to Mega Bay 1",123,0},[12]={"Ship in orbit",68,4},[13]={"Reentry",159,4},
    [14]={"Ship catch",207,0},[15]={"Walk up and ride"},
    [16]={"Starlink deploy",80,6}
}
View.__index=View
local function bg(home,n,xy,wh,c,a)
    local frame=Instance.new("Frame")
    frame.Name=n frame.BorderSizePixel=0 frame.BackgroundColor3=c or dark frame.BackgroundTransparency=a or 0
    frame.Position=xy frame.Size=wh frame.Parent=home
    return frame
end
local function label(parent,val,x,y,w,h,size,font,color,align)
    local l=Instance.new("TextLabel")
    l.Name=val~='' and val or 'Readout'
    l.Size=UDim2.fromOffset(w,h) l.Position=UDim2.fromOffset(x,y)
    l.BackgroundTransparency=1 l.Font=font or regular l.Text=val l.TextSize=size
    l.TextColor3=color or white l.TextXAlignment=align or Enum.TextXAlignment.Left
    l.Parent=parent
    return l
end
local function round(o,r)
    local c=Instance.new('UICorner') c.CornerRadius=UDim.new(0,r) c.Parent=o
end
local function shade(item,reverse)
    local g=Instance.new("UIGradient")
    g.Rotation=reverse and 90 or -90 g.Transparency=NumberSequence.new({NumberSequenceKeypoint.new(0,.06),NumberSequenceKeypoint.new(.4,.37),NumberSequenceKeypoint.new(1,1)})
    g.Parent=item
end
function View.new()
    local self=setmetatable({},View)
    local ui=Instance.new("ScreenGui")
    ui.ZIndexBehavior=Enum.ZIndexBehavior.Sibling ui.IgnoreGuiInset=true ui.ResetOnSpawn=false ui.Name="Pad02" ui.DisplayOrder=15 ui.Parent=gui
    self.ui=ui
    local veil=bg(ui,"Loading",U(),UDim2.fromScale(1,1),dark)
    self.veil=veil
    local card=bg(veil,'Progress',U(.5,-162,.5,-60),UDim2.fromOffset(324,118),dark,1)
    label(card,"S T A R B A S E    /    P A D   0 2",0,0,320,20,13,bold,accent)
    label(card,"Starship Flight 16",0,25,324,39,30,bold)
    bg(card,"Track",U(0,0,0,81),U(1,0,0,2),white,.78)
    self.fill=bg(card,"Fill",U(0,0,0,81),U(0,0,0,2),white)
    self.msg=label(card,"Preparing stack",0,91,324,22,14,regular,light)
    return self
end
function View:progress(x,what)
    self.msg.Text=what self.fill.Size=U(math.clamp(x,0,1),0,0,2)
end
function View:ready(command)
    self.veil:Destroy()
    local wrap=bg(self.ui,"Film",U(),UDim2.fromScale(1,1),dark,1)
    self.wrap=wrap
    local top=bg(wrap,"Status",U(),U(1,0,0,114),dark) shade(top,true)
    local bottom=bg(wrap,"Telemetry",U(0,0,1,-194),U(1,0,0,194),dark) shade(bottom,false)
    self.bottom=bottom
    local tag=bg(wrap,'Title',U(.5,-155,0,15),UDim2.fromOffset(310,36),dark,1)
    self.tag=tag
    self.title=label(tag,"STARBASE    /    PAD 02",0,0,310,19,14,bold,white,Enum.TextXAlignment.Center)
    self.subtitle=label(tag,"FLIGHT 16    •    SIMULATION",0,19,310,18,11,regular,light,Enum.TextXAlignment.Center)
    -- Give Coordinates the same side margins and type size as the short labels.
    local width,height,gap=114,36,6
    local gridWidth,pitch=3*width+2*gap,height+gap
    local row=bg(wrap,"Controls",U(1,-32,0,15),UDim2.fromOffset(gridWidth,3*pitch-gap),dark,1)
    row.AnchorPoint=V(1,0) row.ZIndex=5
    local picker=bg(row,"CameraMenu",U(1,0,1,8),UDim2.fromOffset(264,237),dark,.035)
    picker.AnchorPoint=V(1,0)
    picker.Visible=false round(picker,10)
    self.picker=picker
    local buttons={}
    local function add(k,v,index)
        local b=Instance.new('TextButton') b.Name=k b.Text=v b.TextSize=13 b.Font=regular b.TextColor3=white
        b.AutoButtonColor=true b.BackgroundTransparency=.29 b.BackgroundColor3=dark b.BorderSizePixel=0
        b.Position=UDim2.fromOffset(index%3*(width+gap),(index//3)*pitch)
        b.Size=UDim2.fromOffset(width,height)
        round(b,7) b.Parent=row buttons[k]=b
        b.Activated:Connect(function()
            if k=="view" then
                if self.menu.Visible then command("scenes") end
                picker.Visible=not picker.Visible
                return
            end
            picker.Visible=false
            command(k)
        end)
    end
    add("scenes","Scenes",0)
    add("audio","Mute",1)
    add("walk","Explore",2)
    buttons.walk.TextColor3=actionRed
    buttons.walk.Font=bold
    buttons.walk.BackgroundTransparency=.16
    add("sensors","Sensors",3)
    add("map","Coordinates",4)
    add("lighting","Auto",5)
    add("view","Camera",6)
    add("free","Free cam",7)
    add("target","",8)
    buttons.target.Visible=false
    picker:GetPropertyChangedSignal("Visible"):Connect(function()
        buttons.view.TextColor3=if picker.Visible then accent else white
        if self.state then self.state.cameraMenu=picker.Visible end
    end)
    -- The same single-column row style is shared with the Scenes index.
    local function choice(parent,key)
        local b=Instance.new("TextButton") b.Name=key b.Text=""
        b.BackgroundTransparency=.87 b.BackgroundColor3=Theme.launch.choice
        b.BorderSizePixel=0 b.Size=UDim2.fromOffset(246,35)
        b.Parent=parent round(b,6)
        return b
    end
    label(picker,"CAMERA",15,10,218,22,13,bold,accent)
    self.angles={}
    for i=0,4 do
        local option=choice(picker,"Angle"..i)
        option.Position=UDim2.fromOffset(9,37+i*39)
        local name=label(option,views[i+1],10,0,180,35,13,regular,white)
        local mark=bg(option,"Selected",U(1,-22,.5,-4),UDim2.fromOffset(8,8),accent)
        round(mark,4)
        option.Activated:Connect(function()
            if not option.Interactable then return end
            picker.Visible=false
            command("angle",i)
        end)
        self.angles[i]={option,name,mark}
    end
    local restore=Instance.new("TextButton")
    restore.Name="ShowControls" restore.Text="Show controls" restore.Font=regular restore.TextSize=12
    restore.Size=UDim2.fromOffset(112,32) restore.AnchorPoint=V(1,1)
    restore.Position=U(1,-16,1,-16) restore.BackgroundTransparency=.52 restore.BackgroundColor3=dark
    restore.TextColor3=light restore.Parent=self.ui restore.Visible=false round(restore,7)
    restore.Activated:Connect(function() command("clean") end)
    self.restore=restore
    local menu=bg(row,"Index",U(1,0,1,8),UDim2.fromOffset(519,459),dark,.035)
    menu.AnchorPoint=V(1,0)
    round(menu,10)
    self.menu=menu menu.Visible=false
    self.headline=label(menu,"",15,10,272,22,13,bold,accent)
    self.headline.Name="Heading"
    self.options={}
    self.subhead=label(menu,"DAMAGE STUDIES",276,10,216,22,12,bold,light)
    for i=1,math.max(16,#points+2) do
        local b=choice(menu,"Choice"..i)
        local name=label(b,"",10,0,184,34,13,regular,white)
        local key=label(b,"",167,0,66,34,11,code,light,Enum.TextXAlignment.Right)
        name.Name="Title" key.Name="Hint"
        self.options[i]={b,name,key}
        b.Activated:Connect(function() command("choice",i) end)
    end
    local physics=Instance.new("TextButton")
    physics.Name="DebrisMotion" physics.Text="" physics.Parent=menu
    physics.BackgroundColor3=Color3.fromRGB(65,91,109)
    physics.BackgroundTransparency=.29 physics.BorderSizePixel=0
    physics.Size=UDim2.fromOffset(246,35) physics.Position=UDim2.fromOffset(264,388)
    round(physics,6)
    label(physics,"Debris",10,0,110,34,13,bold,white)
    self.motion=label(physics,"",91,0,142,34,13,regular,accent,Enum.TextXAlignment.Right)
    self.toggle=physics
    physics.Activated:Connect(function() command("physics") end)
    local rate=Instance.new("TextButton")
    rate.Name="PlaybackRate" rate.Text="" rate.Parent=menu
    rate.BackgroundColor3=physics.BackgroundColor3 rate.BackgroundTransparency=.29 rate.BorderSizePixel=0
    rate.Size=physics.Size rate.Position=UDim2.fromOffset(9,388)
    round(rate,6)
    label(rate,"Speed",10,0,110,34,13,bold,white)
    self.rateText=label(rate,"",89,0,144,34,13,regular,accent,Enum.TextXAlignment.Right)
    self.speed=rate
    rate.Activated:Connect(function() command("speed") end)
    self.menuFooter=label(menu,"",16,230,370,24,11,regular,light)
    local hide=restore:Clone()
    hide.Name="CleanView" hide.Text="Hide controls" hide.Parent=menu hide.Size=UDim2.fromOffset(111,26)
    hide.Position=U(1,-8,1,-5) hide.Visible=true hide.BackgroundColor3=Color3.fromRGB(65,91,109)
    hide.Activated:Connect(function() command("clean") end)
    self.clean=hide
    self.sceneTitles={"Launch to impact","Ship scrape","Booster scrape","Ship strike","Booster strike","Booster impact","Ship impact"}
    self.buttons=buttons
    local lhs=bg(bottom,'Clock',U(0,42,1,-132),UDim2.fromOffset(345,108),dark,1)
    self.phase=label(lhs,"",0,3,315,24,15,bold,accent)
    self.clock=label(lhs,"",0,23,335,55,40,code)
    self.hint=label(lhs,"",0,74,450,21,13,regular,light)
    local rhs=bg(bottom,'Stages',U(1,-41,1,-134),UDim2.fromOffset(454,106),dark,1)
    rhs.AnchorPoint=V(1,0)
    local ts=bg(bottom,'Flight path',U(0,43,1,-22),U(1,-86,0,2),white,.72)
    self.track=ts
    self.rhs=rhs
    local seek=Instance.new("TextButton")
    seek.Text="" seek.BackgroundTransparency=1 seek.Size=U(1,0,0,26) seek.Position=U(0,0,0,-12)
    seek.Activated:Connect(function(ev)
        picker.Visible=false
        local x=math.clamp((ev.Position.X-ts.AbsolutePosition.X)/math.max(1,ts.AbsoluteSize.X),0,1)
        command("timeline",F.start+x*(F.finish-F.start))
    end)
    seek.Parent=ts
    self.line=bg(ts,'Progress',U(),UDim2.fromScale(0,1),white)
    self.pips={}
    for _,t in {0,F.meco,F.sep,F.shipOff,F.hit.B,F.hit.S,0,0,0,0,0,0,0} do
        local u=(t-F.start)/(F.finish-F.start)
        local mark=bg(ts,"Cue",U(u,-3,.5,-3),UDim2.fromOffset(6,6),light)
        round(mark,4) table.insert(self.pips,{mark,t})
    end
    self.panels={}
    for i,k in ipairs({"B","S"}) do
        local part=bg(rhs,k,UDim2.fromOffset(247*(i-1),0),UDim2.fromOffset(207,106),dark,1)
        local l=label(part,k=="B" and "B23   /   SUPER HEAVY" or "S43   /   STARSHIP",0,0,207,18,12,bold,white)
        local pts={}
        for j,x in ipairs(nozzles[k]) do
            local xy=x[1]*1.36
            local pixel=if k=="B" then 5 elseif j<4 then 11 else 6
            local spot=bg(part,'Engine'..j,U(0,26+xy.X-pixel/2,0,46+xy.Z-pixel/2),UDim2.fromOffset(pixel,pixel),light)
            round(spot,8) pts[j]=spot
        end
        local h=label(part,"",65,21,142,23,17,code)
        local v=label(part,"",65,44,142,23,17,code)
        -- Use the same vehicle colours as Sensors and Coordinates.
        local ink=stageColor[k]
        local prop=bg(part,"Propellant",U(0,0,0,72),UDim2.fromOffset(207,29),dark,1)
        local caption=label(prop,"",0,0,153,20,12,bold,light)
        local amount=label(prop,"",153,0,54,20,16,code,ink,Enum.TextXAlignment.Right)
        caption.Name="Caption" amount.Name="Remaining"
        for _,readout in {l,h,v,caption,amount} do
            readout.TextStrokeColor3=dark readout.TextStrokeTransparency=.8
        end
        local track=bg(prop,"Track",U(0,0,0,23),U(1,0,0,4),light,.72)
        local fill=bg(track,"Fill",U(),UDim2.fromScale(1,1),ink)
        round(track,2) round(fill,2)
        local minimum=Instance.new("UISizeConstraint")
        minimum.MinSize=V(2,0) minimum.Parent=fill
        self.panels[k]={dots=pts,h=h,v=v,id=l,caption=caption,amount=amount,fill=fill}
    end
    local function scale(o) local node=Instance.new("UIScale") node.Parent=o return node end
    local sr,sl,sb=scale(row),scale(lhs),scale(rhs)
    local ms,ps=scale(menu),scale(picker)
    local function resize()
        local watch=self.exploring
        local w=workspace.CurrentCamera.ViewportSize.X
        local h=workspace.CurrentCamera.ViewportSize.Y
        local small=w<1024
        local margin=if small then 15 else 32
        local topY=if w<gridWidth+180 then 61 else 15
        local gridHeight=(if watch then 2 else 3)*pitch-gap
        row.Size=UDim2.fromOffset(gridWidth,gridHeight)
        buttons.view.Visible=not watch
        buttons.free.Visible=not watch
        row.Position=U(1,-margin,0,topY)
        local expanded=gridHeight+8+math.max(if watch then 0 else picker.Size.Y.Offset*.66,menu.Size.Y.Offset*.25)
        sr.Scale=math.clamp(math.min((w-2*margin)/gridWidth,(h-topY-38)/expanded),.4,1)
        tag.Visible=w>=1386
        local x=math.clamp(math.min((w-52)/883,(h-110)/279),.34,1)
        if watch then x=math.clamp(math.min((w-42)/390,(h-80)/241),.45,1) end
        -- In portrait, put the clock above the two stages. Preserve enough
        -- space for both percentages without shrinking the text to a few pixels.
        local stack=not watch and w<660 and h>=480
        local clockBase,edge=28,if small then 14 else 41
        local stages=x
        if stack then
            stages=math.clamp((w-34)/454,.48,1)
            x=math.clamp((w-34)/410,.46,1)
            edge=(w-454*stages)*.5
            clockBase+=106*stages+5
        elseif not watch then
            stages=math.clamp((w-2*margin-428*x)/454,x,1)
        end
        -- Short landscape windows still need space for the 120 px minimum
        -- instrument panel between the camera buttons and the stage meters.
        local depth=math.ceil(math.max(clockBase+104*x,28+106*stages))
        if self.monitoring then
            local available=h-topY-132
            local room=available-.55*gridHeight
            if depth>room then
                local factor=math.clamp((room-28)/(depth-28),.65,1)
                x*=factor stages*=factor
                if stack then clockBase=33+106*stages edge=(w-454*stages)*.5 end
                depth=math.ceil(math.max(clockBase+104*x,28+106*stages))
            end
            sr.Scale=math.clamp((available-depth)/gridHeight,.4,sr.Scale)
        end
        local room=(h-topY-(if watch then 10 else 38))/sr.Scale-gridHeight-8
        ms.Scale=math.clamp(math.min((w-30)/sr.Scale/menu.Size.X.Offset,room/menu.Size.Y.Offset),.25,1)
        ps.Scale=math.clamp(room/picker.Size.Y.Offset,.4,1)
        sl.Scale=x sb.Scale=stages
        lhs.Position=U(0,small and 17 or 42,1,-clockBase-104*x)
        rhs.Position=U(1,-edge,1,-28-106*stages)
        bottom:SetAttribute("ReadoutHeight",depth)
        local fade=math.max(194,depth+60)
        bottom.Position=U(0,0,1,-fade) bottom.Size=U(1,0,0,fade)
        for _,part in self.panels do
            part.id.TextSize=math.clamp(math.ceil(12/stages),12,15)
            part.caption.TextSize=part.id.TextSize
            part.amount.TextSize=math.clamp(math.ceil(16/stages),16,19)
            part.h.TextSize=math.clamp(math.ceil(17/stages),17,19)
            part.v.TextSize=part.h.TextSize
        end
        ts.Position=U(0,small and 17 or 43,1,-19)
        ts.Size=U(1,small and -34 or -86,0,2)
    end
    self.resize=resize
    workspace.CurrentCamera:GetPropertyChangedSignal('ViewportSize'):Connect(resize) resize()
end
function View:draw(t,st)
    self.state=st
    self.freeCamera=st.cam==5
    if st.hide or st.menu or st.walk then self.picker.Visible=false end
    self.restore.Visible=st.hide and st.restore==true
    self.wrap.Visible=not st.hide
    if st.hide then return end
    local watch=st.walk
    local theme=if watch then Theme.explore else Theme.launch
    if self.theme~=theme then
        self.theme=theme
        self.menu.BackgroundColor3=theme.menu
        self.headline.TextColor3=theme.accent
        self.menuFooter.TextColor3=theme.hint
        for _,row in self.options do
            row[1].BackgroundColor3=theme.choice
            row[3].TextColor3=theme.hint
        end
    end
    local monitoring=not watch and (st.sensors or st.map)
    if self.exploring~=watch or self.monitoring~=monitoring then
        self.exploring=watch
        self.monitoring=monitoring
        self.resize()
    end
    self.menu.Visible=st.menu or false
    self.title.Text=if watch then "STARBASE    /    TEXAS" else "STARBASE    /    PAD 02"
    self.subtitle.Text=if watch then "CITY EXPLORER" elseif F.mode==1 then "FLIGHT 16    •    SIMULATION" else "SIMULATION    /    "..string.upper(F.modes[F.mode])
    self.buttons.scenes.Text=if st.menu then "Close" elseif watch then "Places" else "Scenes"
    local selected=theme.accent
    self.buttons.scenes.TextColor3=if st.menu then selected else white
    self.buttons.sensors.TextColor3=if st.sensors then selected else white
    self.buttons.map.TextColor3=if st.map then selected else white
    self.buttons.lighting.Text=({"Auto","Night","Day"})[st.lighting+1]
    self.buttons.target.Visible=not watch and self.freeCamera and not F.graze
    self.buttons.target.Text=if st.freeFocus=="B" then "B23  ⇄" else "S43  ⇄"
    self.clean.Visible=not watch
    self.buttons.free.TextColor3=if self.freeCamera then accent else white
    if st.menu then
        self.headline.Text=if watch then "VISIT STARBASE" else "FLIGHT 16"
        self.subhead.Visible=not watch
        local route=st.route or points
        local rows=if watch then #route else 16
        local footer=if watch then 37+39*math.ceil(rows/2) else 424
        self.toggle.Visible=not watch
        self.speed.Visible=not watch
        self.rateText.Text=if st.speed==1 then "Normal   ›" elseif st.speed==.5 then "Half speed   ›" else "Quarter speed   ›"
        self.motion.Text=if st.physics.mode=="Live" then "Live physics   ›" else "Choreographed   ›"
        local col=if watch then 182 else 246
        local size=UDim2.fromOffset(2*col+27,footer+35)
        if self.menu.Size~=size then
            self.menu.Size=size
            self.resize()
        end
        for i,row in self.options do
            row[1].Visible=i<=rows
            if i>rows then continue end
            local half=math.ceil(rows/2)
            local right=if watch then i>half else i<=7
            local y=if watch then (i-1)%half elseif right then i-1 elseif i==16 then 5 elseif i>12 then i-7 else i-8
            row[1].Position=UDim2.fromOffset(if right then col+18 else 9,37+y*39)
            row[1].Size=UDim2.fromOffset(col,35)
            row[2].Size=UDim2.fromOffset(if watch then 139 else 166,34)
            row[3].Position=UDim2.fromOffset(if watch then col-33 else col-79,0)
            row[3].Size=UDim2.fromOffset(if watch then 22 else 66,34)
            local chapter=self.chapters[i]
            row[2].Text=if watch then route[i][1] elseif chapter then chapter[1] else self.sceneTitles[i]
            if watch then row[3].Text=string.format("%02d",i)
            elseif chapter then
                local s=chapter[2]
                row[3].Text=if i==15 then "Explore" elseif s<0 then "Full run" else string.format("+%02d:%02d",s//60,s%60)
            else row[3].Text=if i==1 then "Full run" elseif i<4 then "Local" elseif i<6 then "Collapse" else "Ground" end
            local active=if watch then st.place==route[i][1] elseif F.recovery then
                i~=15 and chapter~=nil and chapter[2]==(st.cue or -10)
                elseif st.cue then (st.cue=="B" and i==6 or st.cue=="S" and i==7) else F.mode==i
            row[2].TextColor3=if active then selected else white
            row[1].BackgroundTransparency=if active then .57 else .87
        end
        self.menuFooter.Position=UDim2.fromOffset(15,footer+3)
        self.menuFooter.Text=if watch then "© OpenStreetMap contributors · ODbL" elseif F.recovery then "Debris settings apply to damage studies." else "Changing debris mode restarts this scene."
    end
    self.buttons.walk.Text=if watch then "Launch" else "Explore"
    self.buttons.audio.Text=if st.audio.muted then "Unmute" else "Mute"
    for i,entry in self.angles do
        local option,name,mark=table.unpack(entry)
        local enabled=(i~=1 or F.visible("B")) and (i~=4 or F.visible("S"))
        local active=st.cam==i or (st.cam==6 and i==4)
        option.Interactable=enabled
        name.TextTransparency=if enabled then 0 else .6
        name.TextColor3=if active then accent else white
        mark.Visible=active
        option.BackgroundTransparency=if active then .57 else .87
    end
    if not watch and st.cam>=1 and st.cam<=4 then
        self.subtitle.Text="CAMERA    /    "..string.upper(views[st.cam+1])
    end
    self.track.Visible=not watch
    self.rhs.Visible=not watch
    if watch then
        if input.KeyboardEnabled then
            self.hint.Text=if st.fly then "Aim the camera and use WASD   •   Double-tap Space to stop" else "Double-tap Space to fly   •   Places to travel"
        else
            self.hint.Text=if st.fly then "Aim the camera to steer   •   Double-tap Jump to stop" else "Double-tap Jump to fly   •   Places to travel"
        end
    else
        self.hint.Text=if st.ended then "Open Scenes to watch again" elseif st.pause then "Space   Resume" else "Space   Pause"
    end
    self.phase.Text=if watch then (if st.fly then "STARBASE    /    FLYING" else "STARBASE    /    ON FOOT") elseif st.ended then "END OF SCENE" elseif st.pause then "PAUSED    /    "..string.upper(F.phase(t)) else string.upper(F.phase(t))
    if not watch and st.speed<1 then self.phase.Text..=if st.speed==.5 then "    /    0.5×" else "    /    0.25×" end
    if st.riderWaiting then
        self.phase.Text=if st.rider=="S" then "S43    /    ATTACHED" else "B23    /    ATTACHED"
        self.hint.Text="Select Launch to fly    •    Drag to look around"
    elseif F.recovery and not watch and not st.ended then
        if (st.inOrbit or st.focus=="S") and t>=18 then
            self.phase.Text=(if st.pause then "PAUSED    /    " else "")..string.upper(R.shipPhase(t))
        end
    end
    if not watch and st.cam==5 then
        self.hint.Text=if game:GetService("UserInputService").TouchEnabled then "Drag to rotate    •    Pinch to zoom" else "Drag to rotate    •    Scroll to zoom    •    Middle drag to pan"
        self.subtitle.Text=if st.freeFocus=="B" then "FREE CAM    /    SUPER HEAVY" else "FREE CAM    /    STARSHIP"
    end
    if not watch and F.recovery and st.inOrbit and t>=80 and t<131 then
        self.phase.Text=string.format("%sSTARLINK V3    %02d / 24",if st.pause then "PAUSED    /    " else "",R.released(t))
    end
    self.phase.TextColor3=if not watch and t>=F.shipOff and not F.recovery then amber else accent
    self.clock.TextSize=if watch then 32 else 40
    self.clock.Text=if watch then st.place elseif F.graze then string.format("%04.1f m/s",select(3,F.pose(F.kind,t)).Magnitude) else string.format("T%s%02d:%02d.%d",if t<0 then "−" else "+",math.floor(math.abs(t)/60),math.floor(math.abs(t))%60,math.floor(math.abs(t)*10)%10)
    self.line.Size=UDim2.fromScale(math.clamp((t-F.start)/(F.finish-F.start),0,1),1)
    local stamps=if F.recovery then {0,F.sep,44,64,80,101,122,129,163,170,191,214,232} elseif F.graze then {if F.events[1] then F.events[1].time else 27} else {0,F.meco,F.sep,F.shipOff,F.hit.B,F.hit.S}
    for i,v in self.pips do
        v[1].Visible=stamps[i]~=nil
        if stamps[i] then
            v[1].Position=U((stamps[i]-F.start)/(F.finish-F.start),-3,.5,-3)
            v[1].BackgroundColor3=if t>stamps[i] then white else light
        end
    end
    if watch then return end
    for k,part in self.panels do
        part.id.Parent.Visible=F.visible(k)
        if not F.visible(k) then continue end
        local down=t>=F.hit[k]
        local alt,speed=Sensors.altitudeSpeed(k,math.min(t,F.hit[k]))
        part.h.Text=if down then "IMPACT" elseif alt>=1e4 then string.format("%5.1f km",alt*.001) else string.format("%5d m",math.max(0,math.floor(alt+.5)))
        part.v.Text=if down then "" elseif speed>0.01 and speed<10 then string.format("%5.2f m/s",speed) else string.format("%5d m/s",math.floor(speed+.5))
        part.h.TextColor3=if down then amber else white
        local level,status=Propellant.sample(k,t,F)
        part.caption.Text=propLabels[status]
        part.amount.Text=Propellant.text(level)
        part.fill.Visible=level~=nil and level>0
        part.fill.Size=UDim2.fromScale((level or 0)*.01,1)
        for n,spot in ipairs(part.dots) do
            local f=F.thrust(k,n,t)
            spot.BackgroundColor3=if f>.05 then stageColor[k] else light
            spot.BackgroundTransparency=if down then .83 elseif f>.05 then 0 else .59
        end
    end
end
return View
