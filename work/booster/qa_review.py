import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from stage_lighting import *
sc=equip()
cases={
'serial':(143,-8,(*az(143,4.6,6.74)[:2],6.74),7.3,1110,850,19,86),
'cluster':(8.5,1,az(9,4.3,1.93),4.8,1260,900,22,163),
'plan':(11,-88,(0,0,1.6),11.3,1050,1050),
'crown':(55,-15,(5.21,0,65.54),6.7,1180,890,16,79),
'upper':(153,-3,az(145,4.2,50.87),6.44,1180,890),
'header':(150,-15,(0,0,33),80.,800,1740,124,52),
}
for key in sys.argv[sys.argv.index('--')+1:]:
    view(sc,*cases[key])
    render(sc,PV/(key+'.png'),10)
