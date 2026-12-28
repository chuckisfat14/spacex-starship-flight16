import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from stage_lighting import *
sc=equip()
view(sc,0,68,(0,.95,0),31,1470,796)
render(sc,PV/'10_stock.png',12)
bpy.data.collections['B23_Fragments'].hide_render=True
bpy.data.collections['B23_Example_288'].hide_render=False
view(sc,24,19,(0,0,.98),34,1430,890)
render(sc,PV/'10.png',12)
import shutil
shutil.copyfile(PV/'10.png',O/'Progress.png')
progress(10)

