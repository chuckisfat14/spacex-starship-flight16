from spec import *
import json,datetime
def note(k,result,summary):
    result['stage']=k
    result['title']=LEVELS[k-1]
    result['summary']=summary
    result['checked_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    (W/'checks'/f'{k:02}.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    f=['# Ship 43 · Flight 16','',f'**{k} of 11 stages checked** · '+('Next up is '+LEVELS[k].lower() if k<11 else 'Assembly review complete')+'.','',
       '[Shared progress](../Build%20progress.md) · [Mission record](https://www.spacex.com/launches/starship-flight-16/) · [SpaceX rollout](https://x.com/SpaceX/status/2134363928826159404) · [S43 details by Max Evans](https://x.com/_MaxQ_/status/2134193019335159890)','']
    if (O/'Progress.png').exists():f.extend(['![Latest geometry review](Progress.png)',''])
    f+=['| Stage | What passed |','| --- | --- |']
    for i in range(1,k+1):
        d=json.loads((W/'checks'/f'{i:02}.json').read_text(encoding='utf-8'))
        f.append('| '+str(i)+'. '+d['title']+' | '+d['summary']+' |')
    f+=['','Each stage has an independent saved Blender checkpoint. The shape is reconstructed from photographs. Values beyond published overall dimensions are estimates.']
    (O/'Progress.md').write_text('\n'.join(f)+'\n',encoding='utf-8')
    print('CHECKED',k,summary,flush=True)

