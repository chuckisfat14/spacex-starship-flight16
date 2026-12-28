from pathlib import Path
import math
HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'outputs'/'Mechazilla'
TRACK=HERE/'stages'
AUDIT=HERE/'audit'
RENDERS=HERE/'renders'
ATLAS='MZ2_Surface'
D=8.60
N_BAYS=22
BASE=10.0
PITCH=5.9
CROWN=BASE+N_BAYS*PITCH
ROOF=145.20
HEIGHT=146.30
SHIP_Y=-33.50
RAIL=132.00
LOW=114.55
CONTACT_X=4.82
CONTACT_Z=38.55
PIVOT_X=5.65
PIVOT_Y=-10.80
PIVOT_Z=124.00
QD=(-12.,2.8,80.10)
FACE=(0.,-28.80,80.10)
QD_PARK=-103.
SEAT_Z=RAIL-CONTACT_Z
ANGLE=34.
SCALE=3.5
PROJECT='MZ2_Starbase'
NAME='Mechazilla_Tower2'
TITLE='MECHAZILLA  /  STARBASE  /  TOWER 2'
STAGES=['Layout and proportions','Primary steelwork and shielding','Platforms, stairs and service access','Carriage, skates and traveling block','Left chopstick','Right chopstick','Mechanical rig and controls','Service details and PBR surfacing','LODs and collision proxies','Animation and clearance tests','FBX, Studio handoff and final validation']
GROUPS={'base':'01  Main structure','masts':'02  Structural supports','access':'03  Platforms and walkways','car':'04  Vertical carriage','left':'05  Left chopstick','right':'06  Right chopstick','pivot':'07  Pivot assemblies','mech':'08  Mechanical details','pipe':'09  Pipes and cables','power':'10  Lighting and electrical','sqd':'11  Quick disconnect','col':'12  Collision proxies','lod1':'13  LOD 1  ·  standard','lod2':'14  LOD 2  ·  distant','ref':'15  Interface datums','guide':'16  Layout envelopes','view':'17  Presentation'}
CONTROLS={
 'Static':'MZ_Tower','Car':'MZ_Carriage','SQD':'MZ_SQD','Head':'MZ_SQD_Tip',
 'ArmL':'MZ_Arm_L','ArmR':'MZ_Arm_R','HingeL':'MZ_Pivot_L','HingeR':'MZ_Pivot_R',
 'SlideL':'MZ_Sled_L','SlideR':'MZ_Sled_R','PushL':'MZ_Pusher_L','PushR':'MZ_Pusher_R',
 'RamL':'MZ_Ram_L','RamR':'MZ_Ram_R','RodL':'MZ_Rod_L','RodR':'MZ_Rod_R','Hoist':'MZ_Hoist_Lines',
 'ShoeL':'MZ_Stabilizer_L','ShoeR':'MZ_Stabilizer_R'}
FACEPTS=[(0,-D),(D,0),(0,D),(-D,0)]
# Coordinates in atlas eighths, measured from PNG top. 
TEX={
 'steel':(0,0,4,2), 'char':(4,0,4,2),
 'shield':(0,2,2,2), 'beam':(2,2,2,2), 'alloy':(4,2,2,2), 'dark':(6,2,2,2),
 'grate':(0,4,2,2), 'corr':(2,4,2,2), 'concrete':(4,4,2,2), 'plate':(6,4,2,2),
 'seal':(0,6,1,1), 'wire':(1,6,1,1), 'brass':(2,6,1,1), 'safety':(3,6,1,1),
 'hatch':(4,6,1,1), 'caution':(5,6,1,1), 'white':(6,6,1,1), 'rust':(7,6,1,1),
 'lamp':(0,7,1,1), 'lens':(1,7,1,1), 'vent':(2,7,1,1), 'weld':(3,7,1,1),
 'brick':(4,7,1,1),'rib':(5,7,1,1),'polish':(6,7,1,1),'bolts':(7,7,1,1)
}
SETS=['BaseColor','Normal','Roughness','Metallic']
PALETTE={
 'steel':((148,156,163),.48,.52), 'char':((39,44,50),.47,.36),
 'shield':((169,174,177),.40,.78), 'beam':((107,118,128),.51,.52), 'alloy':((174,178,181),.31,.89), 'dark':((61,69,77),.50,.55),
 'grate':((132,142,148),.55,.57),'corr':((151,157,159),.54,.54),'concrete':((164,154,141),.82,.0),'plate':((94,106,115),.58,.42),
 'seal':((28,31,34),.73,.03),'wire':((56,63,69),.53,.51),'brass':((166,125,78),.38,.72),'safety':((212,152,43),.56,.18),
 'hatch':((98,109,116),.46,.48),'caution':((223,165,49),.43,.33),'white':((201,203,200),.45,.23),'rust':((109,72,53),.67,.22),
 'lamp':((225,240,255),.21,.08),'lens':((48,76,89),.15,.51),'vent':((96,106,111),.52,.58),'weld':((126,136,138),.32,.83),
 'brick':((161,66,45),.48,.13),'rib':((44,49,54),.55,.50),'polish':((209,211,212),.22,.96),'bolts':((129,139,142),.48,.67)
}
