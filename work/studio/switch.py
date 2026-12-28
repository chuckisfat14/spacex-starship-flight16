from control import *
if __name__=='__main__':
    origin,new=sys.argv[1:3]
    assert origin in ['NativeCheck','RenderCheck','RigTest','ReadyTest','ShowTest','EventLoop','Breakup','Location','PortableReview','MasterReview','Walkaround','EditReview'] or re.fullmatch(r'LocalRun\d+',origin)
    with Project(origin+'.rbxlx') as c:
        if 'Mode: Play' in c.status():c.play(False);time.sleep(1.7)
        assert (here/(origin+'.rbxlx.lock')).exists()
        result=c.run('save_place')
        print(result[:280],flush=True)
        if 'Saved' in result or 'NotNeeded' in result or 'no unsaved' in result:
            if new=='-':print(c.run("close_place"))
            else:c.switch(('work/studio/' if '/' not in new else '')+new+'.rbxlx')

