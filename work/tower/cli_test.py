from params import *
import json,subprocess
module=OUT/'Roblox'/'MechazillaController.luau'
text=module.read_text(encoding='utf8')
meta=json.loads((OUT/'Reference'/'Rig.json').read_text(encoding='utf8'))['meshes']
head=(HERE/'mock_api.luau').read_text()
tail=(HERE/'mock_test.luau').read_text()
names="local filenames={"+','.join('{'+','.join('"'+n['name']+'"' for n in meta['LOD'+str(i)])+'}' for i in range(3))+'}'
code=head+'\n'+names+'\nlocal function loadModule()\n'+text+'\nend\nlocal Impl=loadModule()\n'+tail
path=HERE/'check_runtime.luau'
path.write_text(code,encoding='utf8')
exe=HERE.parent/'booster'/'runtime'/'luau'
compile_=subprocess.run([str(exe/'luau-compile.exe'),'--null',str(module)],text=True,capture_output=True)
print(compile_.returncode,compile_.stdout,compile_.stderr);compile_.check_returncode()
with (AUDIT/'luau.tsv').open('w',encoding='utf8') as data:
    sv=subprocess.run([str(exe/'luau.exe'),str(path)],stdout=data,stderr=subprocess.PIPE,text=True)
print(sv.returncode,sv.stderr)
sv.check_returncode()
print('Runtime rows',len((AUDIT/'luau.tsv').read_text().splitlines()))
