--!optimize 2
-- Two optional panels, sharing exactly the samples exposed on FlightPlayback.
-- Map geometry stays inside a viewport at metre, site and orbital scales.
local F=require(script.Parent.Flight)
local R=require(script.Parent.Recovery)
local Theme=require(script.Parent.HudTheme)
local Input=game:GetService("UserInputService")
local V,C,U,XY,RGB=Vector3.new,CFrame.new,UDim2.fromOffset,Vector2.new,Color3.fromRGB
local X,Y,Z=Vector3.xAxis,Vector3.yAxis,Vector3.zAxis
local ZERO=Vector3.zero
local format,abs,clamp,log=string.format,math.abs,math.clamp,math.log10
local body,mono,strong=Enum.Font.GothamMedium,Enum.Font.RobotoMono,Enum.Font.GothamBold
local left,right,centre=Enum.TextXAlignment.Left,Enum.TextXAlignment.Right,Enum.TextXAlignment.Center
local plate,edge=Theme.launch.panel,Theme.launch.rule
local main,sub,dim=RGB(244,248,252),Theme.launch.secondary,Theme.launch.dim
local palette={B=Theme.stage.B,S=Theme.stage.S,T=main}
local tag={B="B23",S="S43",T="T2"}
local rowNames={"Gyro   °/s","Accel   m/s²","Field   µT","Tower   m"}
local Instruments={}
Instruments.__index=Instruments

local function make(kind,parent,name)
    local n=Instance.new(kind)
    n.Name=name
    n.Parent=parent
    return n
end
local function frame(parent,name,x,y,w,h,color,alpha)
    local o=make("Frame",parent,name)
    o.BackgroundColor3=color or plate
    o.BorderSizePixel=0 o.Size=U(w,h) o.Position=U(x,y)
    o.BackgroundTransparency=alpha or 0
    return o
end
local function round(p,r)
    make("UICorner",p,"Corners").CornerRadius=UDim.new(0,r or 8)
end
local function label(parent,text,x,y,w,h,size,font,color,align)
    local l=make("TextLabel",parent,text~="" and text or "Reading")
    l.Size=U(w,h) l.Position=U(x,y)
    l.BackgroundTransparency=1 l.Font=font or body l.Text=text l.TextSize=size
    l.TextColor3=color or main l.TextXAlignment=align or left
    return l
end
local function button(parent,key,x,y,w,fn)
    local a=make("TextButton",parent,key)
    a.Text=key a.Font=strong a.TextSize=12
    a.TextColor3=main a.BorderSizePixel=0 a.BackgroundColor3=Theme.launch.button
    a.Position=U(x,y) a.Size=U(w,26)
    a.Activated:Connect(fn)
    round(a,5)
    return a
end
local function sheet(parent,name,title,w,h,hide)
    local panel=frame(parent,name,0,0,w,h,plate,.055)
    panel.Visible=false
    round(panel,11)
    label(panel,title,17,8,w-66,28,13,strong,main).Name="Heading"
    button(panel,"×",w-41,9,29,hide).TextSize=19
    frame(panel,"Divider",16,45,w-32,1,edge,.35)
    local scale=make("UIScale",panel,"Adaptive")
    return panel,scale
end
local function sensorRows(panel,kind,top)
    local color=palette[kind]
    local card=frame(panel,tag[kind],15,top,356,156,plate,1)
    local dot=frame(card,"Online",2,10,8,8,color) round(dot,4)
    label(card,if kind=="B" then "B23    SUPER HEAVY" else "S43    STARSHIP",17,0,178,27,13,strong,color)
    local state=label(card,"",164,0,192,27,12,mono,sub,right)
    local rows={state=state,dot=dot,color=color,axes={}}
    for j,key in {"X","Y","Z"} do
        rows.axes[j]=label(card,key,94+(j-1)*87,26,87,18,11,strong,dim,right)
    end
    for i=1,4 do
        local dy=44+(i-1)*26
        if i==4 then rows.datum=frame(card,"Datum",0,dy,356,1,edge,.5) end
        local row={}
        row[0]=label(card,rowNames[i],1,dy,94,26,13,body,if i==4 then color else sub)
        for c=1,3 do
            row[c]=label(card,"—",94+(c-1)*87,dy,87,26,14,mono,if i==4 then color else main,right)
        end
        rows[i]=row
    end
    return rows
end
local function signed(q,places)
    if abs(q)<.5*10^(-places) then return format("%."..places.."f",0) end
    if abs(q)>=999999 then return format("%+.1e",q) end
    return format("%+."..places.."f",q)
end
local function unit(q)
    if q>=100000 then return format("%.0f km",q/1000)
    elseif q>=1000 then return format("%.2f km",q/1000)
    else return format("%.1f m",q) end
end
local function readings(set,data)
    local online=data and data.Online
    set.dot.BackgroundColor3=if online then set.color else set.offline
    set.state.Text=if not data then "NO STAGE" elseif not online then "SIGNAL LOST"
        else "Range  "..unit(data.SpanM)
    local km=data and data.SpanM>=10000
    local factor=if km then .001 else 1
    set[4][0].Text=if km then "Tower   km" else "Tower   m"
    for i=1,4 do
        local q=if not online then nil elseif i==1 then data.GyroDegS elseif i==2 then data.AccelMps2
            elseif i==3 then data.FieldUT else data.PositionM*factor
        for j=1,3 do
            local n=if not q then 0 elseif j==1 then q.X elseif j==2 then q.Y else q.Z
            local dp=if i==4 and (not km or abs(n)>=999.99) or abs(n)>=999.99 then 1 else 2
            set[i][j].Text=if q then signed(n,dp) else "—"
        end
    end
end
local function sensors(self,parent,command)
    local panel,sc=sheet(parent,"Vehicle instruments","ONBOARD INSTRUMENTS",386,444,function() command("sensors") end)
    self.sensorPanel,self.sensorScale=panel,sc
    self.rows={B=sensorRows(panel,"B",51),S=sensorRows(panel,"S",211)}
    frame(panel,"Midline",16,205,354,1,edge,.36)
    frame(panel,"Foot",16,370,354,1,edge,.36)
    self.axesNote=label(panel,"Gyro, acceleration and field use each vehicle’s axes.",17,378,355,18,12,body,sub)
    self.supportNote=label(panel,"+Y points to the nose. Acceleration includes support.",17,397,355,18,12,body,sub)
    label(panel,"Tower 2 origin     •     X east     Y up     Z south",17,416,355,18,12,strong,main)
end
local function stock(world,kind,color,alpha)
    local part=make("Part",world,kind)
    part.Anchored=true part.CanCollide=false part.CanQuery=false part.CanTouch=false
    part.CastShadow=false part.Color=color part.Material=Enum.Material.SmoothPlastic
    part.Transparency=alpha or 0
    return part
end
local function rod(part,a,b,w)
    local delta=b-a
    local length=delta.Magnitude
    if length<.008 then part.Parent=nil return end
    local p=(b+a)*.5
    part.CFrame=CFrame.lookAt(p,b,if abs(delta.Unit.Y)>.998 then X else Y)
    part.Size=V(w,w,length)
end
local function plot(self,a,b,w,color,opacity)
    if (b-a).Magnitude<.035 then return end
    self.used+=1
    local p=self.pool[self.used]
    if not p then
        p=stock(self.world,"Segment",color)
        self.pool[self.used]=p
    end
    p.Parent=self.world p.Color=color p.Transparency=opacity or 0
    rod(p,a,b,w)
end
local function dot(self,k)
    local c=palette[k]
    local circle=stock(self.world,k,c)
    circle.Shape=Enum.PartType.Ball
    circle.Size=Vector3.one*(if k=="T" then 1.75 else 2.5)
    local name=frame(self.mask,tag[k],0,0,40,21,plate,.04)
    round(name,4)
    label(name,tag[k],0,0,40,21,13,strong,c,centre)
    return {ball=circle,label=name}
end
local function initMap(self,parent,command)
    local panel,scale=sheet(parent,"Tower map","TOWER 2    /    3D POSITION",406,444,function() command("map") end)
    self.mapPanel,self.mapScale=panel,scale
    local mask=frame(panel,"Chart",11,50,384,285,Theme.launch.chart)
    mask.ClipsDescendants=true
    self.mask=mask
    local screen=make("ViewportFrame",mask,"World")
    screen.BackgroundTransparency=1 screen.Size=UDim2.fromScale(1,1) screen.Active=true
    screen.Ambient=RGB(235,240,248) screen.LightColor=RGB(77,84,95)
    screen.LightDirection=V(-1,-1,.4)
    local cam=make("Camera",screen,"Inspection")
    cam.FieldOfView=40 screen.CurrentCamera=cam
    self.cam=cam
    self.world=make("WorldModel",screen,"Coordinates")
    self.pool={} self.used=0
    local globe=stock(self.world,"Earth",RGB(22,66,97),.38)
    globe.Shape=Enum.PartType.Ball
    self.globe=globe
    self.markers={}
    for _,key in {"T","B","S"} do self.markers[key]=dot(self,key) end
    self.axes={}
    for _,text in {"X  E","Y  U","Z  S"} do
        table.insert(self.axes,label(mask,text,0,0,36,15,11,strong,dim,centre))
    end
    self.meshLegend=label(mask,"",10,260,360,19,11,mono,sub)
    self.snap=button(panel,"Both",12,344,66,function()
        self.focus=if self.focus=="Both" then "B" elseif self.focus=="B" then "S" else "Both"
        self.snap.Text=tag[self.focus] or "Both"
        self.zoom=1 self.extent=nil self.dirty=true
    end)
    local function zoom(f)
        self.zoom=clamp(self.zoom*f,.45,8) self.dirty=true
    end
    button(panel,"−",84,344,31,function() zoom(.8) end).TextSize=19
    button(panel,"+",120,344,31,function() zoom(1.25) end).TextSize=17
    button(panel,"Reset",157,344,60,function()
        self.yaw,self.pitch,self.zoom=.53,.29,1
        self.extent=nil self.focus="Both" self.snap.Text="Both" self.dirty=true
    end)
    self.dragHint=label(panel,"Drag to rotate",220,344,167,26,12,body,sub,right)
    self.coords={}
    for i,k in {"B","S"} do
        label(panel,tag[k],15,376+(i-1)*23,42,22,13,strong,palette[k])
        self.coords[k]=label(panel,"",55,376+(i-1)*23,335,22,13,mono,main,right)
    end
    self.originNote=label(panel,"+X east      +Y up      +Z south        •        T2 at (0, 0, 0)",15,421,377,18,11,body,sub)
    local grab
    screen.InputBegan:Connect(function(io)
        if io.UserInputType==Enum.UserInputType.MouseButton1 or io.UserInputType==Enum.UserInputType.Touch then
            grab=io self.lastPointer=io.Position
        end
    end)
    screen.InputChanged:Connect(function(io)
        if io.UserInputType==Enum.UserInputType.MouseWheel then zoom(1.17^io.Position.Z) end
    end)
    Input.InputChanged:Connect(function(io)
        if not grab or not panel.Visible then return end
        if io==grab or (grab.UserInputType==Enum.UserInputType.MouseButton1 and io.UserInputType==Enum.UserInputType.MouseMovement) then
            local delta=io.Position-self.lastPointer
            self.lastPointer=io.Position
            self.yaw-=delta.X*.012 self.pitch=clamp(self.pitch+delta.Y*.012,-1.48,1.48)
            self.dirty=true
        end
    end)
    Input.InputEnded:Connect(function(io)

        if io==grab or io.UserInputType==Enum.UserInputType.MouseButton1 then grab=nil end
    end)
end
local function applyTheme(self,theme)
    self.theme=theme
    for _,panel in {self.sensorPanel,self.mapPanel} do
        panel.BackgroundColor3=theme.panel
        panel.Heading.TextColor3=theme.heading
        panel.Divider.BackgroundColor3=theme.rule
        for _,item in panel:GetChildren() do
            if item:IsA("TextButton") then
                item.BackgroundColor3=theme.button
                item.TextColor3=theme.buttonText
            end
        end
    end
    self.sensorPanel.Midline.BackgroundColor3=theme.rule
    self.sensorPanel.Foot.BackgroundColor3=theme.rule
    for _,rows in self.rows do
        rows.offline=theme.dim
        rows.state.TextColor3=theme.secondary
        rows.datum.BackgroundColor3=theme.rule
        for _,axis in rows.axes do axis.TextColor3=theme.dim end
        for i=1,3 do rows[i][0].TextColor3=theme.secondary end
        for _,cell in rows[4] do
            cell.TextColor3=if theme==Theme.explore then theme.accent else rows.color
        end
    end
    for _,note in {self.axesNote,self.supportNote,self.dragHint,self.originNote,self.meshLegend} do
        note.TextColor3=theme.secondary
    end
    self.mask.BackgroundColor3=theme.chart
    for _,axis in self.axes do axis.TextColor3=theme.dim end
    for _,marker in self.markers do marker.label.BackgroundColor3=theme.panel end
    self.dirty=true
end
local function project(self,q)
    local v=self.cam.CFrame:PointToObjectSpace(q)
    local f=142.5/math.tan(math.rad(self.cam.FieldOfView*.5))
    local z=math.max(1,-v.Z)
    return 192+f*v.X/z,142.5-f*v.Y/z
end
local function worldLabel(self,labelObject,p,dx,dy,placed)
    local x,y=project(self,p)
    local w,h=labelObject.Size.X.Offset,labelObject.Size.Y.Offset
    local function bound(a,b) return clamp(a,4,380-w),clamp(b,5,258-h) end
    local a,b=bound(x+dx,y+dy)
    local function free(u,v)
        for _,rect in placed do
            if u+w+2>rect[1] and v+h+2>rect[2] and u<rect[3]+2 and v<rect[4]+2 then return false end
        end
        return true
    end
    if not free(a,b) then
        for _,row in {{-w-7,-h/2},{-w/2,h*.5},{-w/2,-h-6},{8,4},{-w-7,-h-10},{12,-h-10},{-w,-2*h}} do
            a,b=bound(x+row[1],y+row[2])
            if free(a,b) then break end
        end
    end
    if not free(a,b) then
        -- A stacked launch and a distant approach can both project the
        -- two centres onto a single pixel next to the tower marker.
        local ax,ay=bound(x+dx,y+dy)
        for i=1,7 do
            for _,sign in {1,-1} do
                a,b=bound(ax,ay+sign*i*(h+4))
                if free(a,b) then break end
                a,b=bound(ax+sign*i*(w+3),ay)
                if free(a,b) then break end
            end
            if free(a,b) then break end
        end
    end
    labelObject.Position=U(a,b)
    table.insert(placed,{a,b,a+w,b+h})
end
local function nice(q)
    local logn=math.floor(log(q))
    local k=10^logn
    local m=q/k
    return k*(if m<=1.25 then 1 elseif m<=2.8 then 2 elseif m<=7 then 5 else 10)
end
local function axisSystem(self,o,size,spacing,earth)
    local extent=math.min(62,spacing*math.floor(52/spacing))
    local d=earth and 0 or math.floor(extent/spacing)
    for n=-d,d do
        if n~=0 then
            plot(self,o-X*extent+Z*(n*spacing),o+X*extent+Z*(n*spacing),.153,self.theme.rule,.34)
            plot(self,o-Z*extent+X*(n*spacing),o+Z*extent+X*(n*spacing),.153,self.theme.rule,.34)
        end
    end
    local ends={}
    for j,a in {X,Y,Z} do
        local l=if j==2 then size+6 else size
        local p=o+a*l
        plot(self,o-a*(if earth then 5 elseif j==2 then 12 else extent),p,.27,self.theme.axis,.21)
        local across=if j==2 then X else Y
        for _,s in {-1,1} do plot(self,p,p-2*a+s*across*.67,.41,self.theme.secondary,.07) end
        ends[j]=p
    end
    return ends
end
local function coords(data)
    if not data then return "—" end
    local q=data.PositionM
    local km=data.SpanM>10000
    if km then q*=.001 end
    local f=if km then "%+.2f    %+.2f    %+.2f  km" else "%+.1f    %+.1f    %+.1f  m"
    return format(f,q.X,q.Y,q.Z)
end
local function trace(self,k,t,pos,off,scale,earth)
    local q=math.clamp(t,F.start,F.hit[k])
    local a=math.max(0,q-(if earth then 160 elseif q>129 and k=="B" and F.recovery then 43 else 16))
    if q<=a then return end
    local count=if earth then 83 else 41
    local p=pos
    for i=1,count do
        local tm=q-(q-a)*i/count
        local nextPos=select(4,F.pose(k,tm))*scale+off
        if nextPos.Magnitude>146 then break end
        plot(self,p,nextPos,.45,palette[k],i*.49/count)
        p=nextPos
    end
end
local function map(self,data,t)
    local low,high=ZERO,ZERO
    local rows={T=ZERO}
    for _,k in {"B","S"} do
        self.coords[k].Text=coords(data[k])
        if data[k] and (self.focus=="Both" or self.focus==k) then
            local p=data[k].PositionM
            rows[k]=p low=low:Min(p) high=high:Max(p)
        end
    end
    local lastUsed=self.used self.used=0
    local middle=(low+high)*.5
    local span=math.max((high-low).Magnitude*.52,68)
    local earth=span>R.radius*.22
    if earth then
        middle=R.base-Y*R.radius
        span=R.radius*1.078
    end
    local scale=44/span
    local o=-middle*scale
    local angle=CFrame.fromOrientation(-self.pitch,self.yaw,0)
    local centre3=if self.focus~="Both" and rows[self.focus] and self.zoom>1 then
        (o+rows[self.focus]*scale)*clamp((self.zoom-1)*.68,0,1) else ZERO
    self.cam.CFrame=CFrame.lookAt(centre3+angle.ZVector*160,centre3,Y)
    self.cam.FieldOfView=math.deg(2*math.atan(math.tan(math.rad(20))/self.zoom))
    if earth then
        local r=R.radius*scale
        self.globe.Parent=self.world self.globe.Size=Vector3.one*(r*2)
        self.globe.CFrame=C(ZERO)
        for i=0,65 do
            local u,v=i*2*math.pi/66,(i+1)*2*math.pi/66
            for _,ax in {X,Y} do
                local p1=(math.cos(u)*ax+math.sin(u)*Z)*r
                local p2=(math.cos(v)*ax+math.sin(v)*Z)*r
                plot(self,p1,p2,.22,RGB(65,134,161),.4)
            end
        end
        self.meshLegend.Text="EARTH   /   R 6,371 km     •     "..format("%d%% OF LAP",math.floor(R.space(t)*100+.5))
    else
        self.globe.Parent=nil
    end
    local units=nice(span*.32)
    local spacing=units*scale
    if not earth then self.meshLegend.Text="GRID   /   "..unit(units).."     •     TOWER FRAME" end
    local ends=axisSystem(self,o,if earth then 12 else 38,spacing,earth)
    local placed={}
    for _,k in {"S","B","T"} do
        local marker=self.markers[k]
        marker.label.Visible=rows[k]~=nil
        marker.ball.Parent=if rows[k] then self.world else nil
        if not rows[k] then continue end
        local p=o+rows[k]*scale
        marker.ball.Position=p
        if k~="T" then
            local color=palette[k]
            local q=o+rows[k]*V(1,0,1)*scale
            if not earth then
                plot(self,o,q,.29,color,.32)
                plot(self,q,p,.35,color,.13)
                local pointer=data[k].BodyY
                if pointer then plot(self,p,p+pointer*4.6,.74,color) end
            end
            trace(self,k,t,p,o,scale,earth)
        end
        worldLabel(self,marker.label,p,if k=="B" then -46 else 7,if k=="T" then 3 else -12,placed)
    end
    for j,p in ends do
        self.axes[j].Visible=not earth
        if not earth then worldLabel(self,self.axes[j],p,-18,-12,placed) end
    end
    for i=self.used+1,lastUsed do self.pool[i].Parent=nil end
    self.dirty=false
end
function Instruments.new(parent,command)
    local self=setmetatable({yaw=.53,pitch=.29,zoom=1,focus="Both",dirty=true},Instruments)
    self.controls=parent.Controls
    sensors(self,parent,command)
    initMap(self,parent,command)
    return self
end
function Instruments:update(st)
    local theme=if st.walk then Theme.explore else Theme.launch
    if self.theme~=theme then applyTheme(self,theme) end
    local size=workspace.CurrentCamera.ViewportSize
    local controls=self.controls
    local show=not st.hide and not st.menu and not controls.CameraMenu.Visible
    local s,m=show and st.sensors,show and st.map
    -- The control grid has two rows in Explore and three during playback.
    local head=controls.AbsolutePosition.Y-controls.Parent.AbsolutePosition.Y+controls.AbsoluteSize.Y+10
    if self.size~=size or self.head~=head or self.sensorPanel.Visible~=s or self.mapPanel.Visible~=m then
        local pad=if size.X<920 then 12 else 30
        local w=if s and m then 810 else 408
        local bottom=controls.Parent.Telemetry:GetAttribute("ReadoutHeight") or 134
        local h=size.Y-bottom-head
        local scale=math.clamp(math.min((size.X-pad*2)/w,h/444),.27,1)
        local top=head+math.max(0,(h-444*scale)*.45)
        self.sensorPanel.Position=U(pad,top)
        self.mapPanel.Position=UDim2.new(1,-pad-406*scale,0,top)
        self.sensorScale.Scale=scale self.mapScale.Scale=scale
        self.size=size self.head=head self.dirty=true
    end
    self.sensorPanel.Visible=s self.mapPanel.Visible=m
    if not s and not m then return end
    local tick=st.data.last
    if s and (self.last~=tick or self.dirty) then
        for k,ui in self.rows do readings(ui,st.data.values[k]) end
    end
    self.last=tick
    if m and (self.dirty or tick~=self.chart and os.clock()-(self.drawn or 0)>.075) then
        self.drawn=os.clock() self.chart=tick
        map(self,st.data.values,tick)
    end
    self.dirty=false
end
return Instruments
