from release import *
import bundle,shutil,sys
stage=p/'recovery'
stage.mkdir(exist_ok=True)
bundle.rb=stage
bundle.publish_local(p/('LocalRun'+sys.argv[1]+'Final.rbxlx'))
for name in ['Hoist.ogg','Truck.ogg']:
    assert (lib/'Audio'/name).read_bytes()==(install/'Audio'/name).read_bytes()
    shutil.copy2(lib/'Audio'/name,stage/name)
print('Local staging complete')

