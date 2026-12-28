"""Reopen a scratch place on an identified Studio start page after a switch."""
from control import *
name,token=sys.argv[1:3]
source=(here/(name+'.rbxlx')).resolve(strict=True)
assert source.parent in (here,root/'outputs'/'Roblox')
with Studio() as c:
    for j in range(9):
        options=json.loads(text(c.call("list_roblox_studios")))["studios"]
        if any(o['id']==token for o in options):break
        time.sleep(1.5)
    for o in options:
        print(o["id"],o.get('mode'),o.get('file') if o.get('file') in ['ShowTest.rbxlx','EventLoop.rbxlx',source.name] else bool(o.get('file')),o.get("state"))
        if "try" in sys.argv and o["id"]==token and not o.get("file") and not o.get("persistedToCloud"):
            print(text(c.call('open_place',studio_id=token,file_path=str(source))))
