-- Limit contact pairs in the local cinematic. The player and ground retain Default.
local physics=game:GetService("PhysicsService")
local groups={"F16Shards","F16Panels","F16Tower"}
for _,group in groups do
    if not physics:IsCollisionGroupRegistered(group) then physics:RegisterCollisionGroup(group) end
end
for _,a in groups do
    for _,b in groups do
        physics:CollisionGroupSetCollidable(a,b,a=="F16Tower" and b=="F16Tower" or a=="F16Panels" and b=="F16Panels")
    end
end
workspace:SetAttribute("ContactGroups",true)

