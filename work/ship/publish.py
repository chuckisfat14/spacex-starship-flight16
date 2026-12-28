import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from handoff import *
opt=sys.argv[-1]
if opt=='fbx':fbx_publish()
else:publish_native(opt=='fragment')

