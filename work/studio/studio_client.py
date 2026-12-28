"""Studio's bundled stdio MCP, scoped to our local test place."""
import subprocess,sys,json,time,queue,threading,os,base64
from pathlib import Path
here=Path(__file__).resolve().parent
from studio_paths import studio_path
cmd=studio_path()/'StudioMCP.exe'
class Studio:
    def __init__(self):
        self.proc=subprocess.Popen([str(cmd)],cwd=str(here),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        q=queue.Queue()
        self.reads=q
        self.count=0
        def readout():
            for line in self.proc.stdout:
                try:q.put(json.loads(line))
                except ValueError:pass
            q.put(None)
        threading.Thread(target=readout,daemon=True).start()
        self.rpc("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"Local Flight 16 asset test","version":"1.0"}})
        self.send({"jsonrpc":"2.0","method":"notifications/initialized"})
    def send(self,item):
        self.proc.stdin.write((json.dumps(item,ensure_ascii=False)+'\n').encode('utf8'));self.proc.stdin.flush()
    def rpc(self,op,args=None,timeout=40):
        self.count+=1
        self.send({"jsonrpc":"2.0","id":self.count,"method":op,"params":args or {}})
        while True:
            msg=self.reads.get(timeout=timeout)
            if msg is None:raise RuntimeError('Client closed')
            if msg.get("id")==self.count:
                if 'error' in msg:raise RuntimeError(str(msg['error'])[:300])
                return msg['result']
    def call(self,name,**args):return self.rpc('tools/call',{'name':name,'arguments':args})
    def close(self):
        self.proc.stdin.close()
        try:self.proc.wait(3)
        except subprocess.TimeoutExpired:self.proc.terminate()
    def __enter__(self):return self
    def __exit__(self,*exc):self.close()
if __name__=='__main__':
    with Studio() as client:
        tools=client.rpc('tools/list',timeout=15)
        (here/'mcp-api.json').write_text(json.dumps(tools,indent=2))
        names=[t['name'] for t in tools['tools']]
        print(names,flush=True)
        if 'list_roblox_studios' in names:
            studios=client.call('list_roblox_studios')
            print([x.get('text','')[:1000] for x in studios['content'] if x['type']=='text'])

