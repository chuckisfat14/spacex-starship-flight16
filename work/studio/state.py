from control import *
with Project(sys.argv[1]+'.rbxlx') as c:
    print(c.status(),flush=True)
    print(c.log()[-1000:],flush=True)
    print(c.run("get_studio_state"),flush=True)
