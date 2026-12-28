"""Run matched release tests in an unpublished scratch place. No place edits are saved here."""
from crashtest import *
import journey,fieldqa,stress,reviewqa,citytest
def status(stage):
    print(stage,flush=True)
def test(c,name,sections):
    if 'review' in sections:
        status("Scene controls")
        reviewqa.check(c,name)
    else:start(c)
    if 'stress' in sections:
        status("Airborne collision stress")
        stress.exercise(c,name)
    if 'journey' in sections:
        status("Default flight")
        c.exec("local b=workspace.FlightPlayback.Director b:Fire('mode',1) b:Fire('speed',1) return true")
        journey.tour(c,name)
    if 'field' in sections:
        status("Six impacts")
        for spec in ['4S.5','5B','1B','1S','2S','3B']:
            fieldqa.run(c,name,spec)
            v=json.loads((here/(name+'field'+spec+'.json')).read_text())
            f=v['frames']
            assert max(q['lost'] for q in f.values())==0
            assert f['burst']['actual']>=15
            if spec=='4S.5':
                assert f['end']['ymax']<146 and f['end']['kin']['PeakRise']<198, f['end']
    if 'city' in sections:
        status("Starbase")
        citytest.visit(c,name,range(1,10))
    print(c.log()[-440:])
if __name__=='__main__':
    name=sys.argv[1]
    assert name.startswith('LocalRun') and name[8:].isdecimal() and int(name[8:])>=29
    with Project(name+'.rbxlx') as c:
        try:test(c,name,sys.argv[2:] or ['review','stress','journey','field','city'])
        finally:c.play(False)

