from studio_client import *
import re
root=here.parents[1]
def text(r):
    return '\n'.join(x.get("text","") for x in r.get("content",[]))
class Project(Studio):
    def __init__(self,place):
        super().__init__()
        self.place=place
        for i in range(12):
            listing=json.loads(text(self.call("list_roblox_studios")))["studios"]
            options=sorted([s for s in listing if s.get("file")==place and not s.get('persistedToCloud')],key=lambda s:s['id'])
            if options:
                self.id=options[0]['id']
                print('Connected:',place,self.id,options[0].get("mode"),flush=True)
                return
            time.sleep(1.2)
        raise RuntimeError("No connected local project "+place)
    def call(self,name,**kwargs):
        for turn in range(4):
            try:
                result=super().call(name,**kwargs)
            except queue.Empty:
                if name not in ('screen_capture','get_console_output','get_studio_state','list_roblox_studios') and not (name=='execute_luau' and (kwargs['code'].startswith('return ') or 'local function invoke() b:Fire(\'mode\'' in kwargs['code'])):raise
            else:
                if "No Roblox Studio instances are connected" not in text(result):return result
                if turn>=3:return result
            # A local Studio may briefly disconnect during capture or when swapping play/edit mode.
            self.close()
            time.sleep(.9)
            Studio.__init__(self)
            for attempt in range(12):
                response=super().call('list_roblox_studios')
                choices=json.loads(text(response)).get('studios',[])
                if any(o.get('id')==getattr(self,'id',None) and not o.get('persistedToCloud') for o in choices):break
                time.sleep(.7)
        raise RuntimeError('Studio reconnection timed out')
    def run(self,name,**kv):
        r=self.call(name,studio_id=self.id,**kv)
        if r.get('isError'): print('Error',text(r)[:400],flush=True)
        return text(r)
    def exec(self,code,mode='Client'):
        return self.run('execute_luau',datamodel_type=mode,code=code)
    def play(self,start=True):
        try:print(self.run("start_stop_play",is_start=start),flush=True)
        except queue.Empty:
            status=self.status()
            if ('Mode: Play' if start else 'Mode: Edit') not in status:raise
            print('Recovered Studio mode',flush=True)
    def log(self):
        return self.run('get_console_output')
    def shot(self,name,mode='Client',**args):
        r=self.call('screen_capture',studio_id=self.id,capture_id='ScreenCapture_1',datamodel_type=mode,**args)
        for x in r['content']:
            if x['type']=='image':
                (here/(name+'.png')).write_bytes(base64.b64decode(x['data']))
            else:print(x.get('text','')[:300],flush=True)
    def switch(self,path):
        p=(root/path).resolve(strict=True)
        assert root in p.parents and p.suffix=='.rbxlx'
        before={v['id'] for v in json.loads(text(self.call("list_roblox_studios")))['studios']}
        status=self.run("close_place")
        print(status,flush=True)
        assert '"closed":true' in status
        for i in range(12):
            time.sleep(1.65)
            options=json.loads(text(self.call("list_roblox_studios")))['studios']
            pages=[s['id'] for s in options if not s.get("file") and s.get("state")=="Place is not open" and (s['id']==self.id or s['id'] not in before)]
            if len(pages)==1:
                self.id=pages[0]
                opened=self.run("open_place",file_path=str(p))
                if '"opened":true' in opened: print(opened,flush=True);break
            if any(s.get('file')==p.name for s in options):break
        else:print('Place switch incomplete',flush=True)
        self.place=p.name
    def status(self):return self.run('get_studio_state')
if __name__=='__main__':
    with Project('LaunchLab.rbxlx') as c:
        print(c.status(),flush=True)
        print(c.run('list_roblox_skills')[:500],flush=True)
        c.play()
        time.sleep(6)
        print(c.status(),flush=True)
        print(c.log()[-2800:],flush=True)
        c.play(False)
