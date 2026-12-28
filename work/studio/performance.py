"""Reduce unmutated Studio frame telemetry to offline test reports."""
from place import *
import csv,collections,statistics,math
labels={1:"Booster ground",7:"Ship ground",4:"Ship into tower",5:"Booster into tower",2:"Ship scrape",3:"Booster scrape"}
builds={'LocalRun29':'Full','LocalRun30':'Portable'}
raw=[]
def cases():
    raw.clear()
    byBuild={}
    for b,edition in builds.items():
        tests={}
        for m,label in labels.items():
            scores={}
            for kind in ("Live","Authored"):
                if m in (2,3) and kind=='Authored':continue
                prefix=b+'_'+kind+str(m)
                names=[prefix+'_R1',prefix+'_R2'] if m not in (2,3) else [prefix]
                runs=[rows(n) for n in names]
                analysis=[]
                frames=[]
                costs=[]
                for j,report in enumerate(runs):
                    assert report['selected']==kind and report['mode']==m
                    stop=7000 if m in (2,3) else 9800
                    last=-999999
                    assert report['frames'][0][0]<0, names[j]
                    sample=[]
                    for t,ms in report["frames"]:
                        assert t>last, (names[j],last,t)
                        last=t
                        if t>=stop:break
                        if t<0:continue
                        frames.append(ms);sample.append(ms)
                        raw.append((edition,label,kind,j+1,t,ms))
                    assert last>=stop and abs(sum(sample)-stop)<125,(names[j],last,sum(sample))
                    analysis.append(round(1000/statistics.mean(sample),2))
                    costs.extend(z['sim'] for z in report['checks'] if 0<=z['t']<(7 if m in (2,3) else 9.8) and z.get('sim',-1)>=0)
                def hi(k):
                    return max(r['analysis'].get(k,0) for r in runs)
                assert hi("Expired")==0
                assert (kind!="Live" and hi("Peak")==0) or (kind=="Live" and hi("Peak")>0)
                if kind=="Live":
                    expected={1:486,7:479,4:1012,5:1019,2:26,3:26}
                    assert hi('Flights')==expected[m],(m,kind,hi('Flights'))
                med,p95,p99=np.percentile(frames,[50,95,99]).round(2)
                scores[kind]=dict(runs=analysis,numberOfFrames=len(frames),fps=round(1000/statistics.mean(frames),2),
                    medianMs=float(med),p95Ms=float(p95),p99Ms=float(p99),maxMs=max(frames),over50ms=sum(v>50 for v in frames),
                    peakActive=hi('Peak'),bodiesLaunched=hi('Flights'),maxRangeStuds=hi('MaxRadius'),maxRiseStuds=hi('PeakRise'),
                    sampledPhysicsP95Ms=round(float(np.percentile(costs,95)),2) if costs else None,expired=hi('Expired'))
            tests[label]=scores
        byBuild[edition]=tests
    return byBuild
def run():
    perf=cases()
    folder=rb/'Review'
    with (folder/'Frame_times.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['edition','scene','debris','run','time_after_contact_ms','frame_ms'])
        w.writerows(raw)
    (p/'metrics.json').write_text(json.dumps(perf,indent=2),encoding='utf8')
    large=[d for d in perf['Full'].values() if 'Authored' in d]
    minfps=min(v["Live"]["fps"] for v in large)
    maxfps=max(v["Live"]["fps"] for v in large)
    maxdelta=max(abs(v['Live']['fps']-v['Authored']['fps']) for v in large)
    worst=max(v['Live']['maxMs'] for v in large)
    hitches=sum(v['Live']['over50ms'] for v in large)
    total=sum(v['Live']['numberOfFrames'] for v in large)
    text=['# Debris performance in Roblox Studio','','These paired measurements were collected before the Starlink and terrain update. See [the current build checks](Checks.md) for the latest Studio tests.','',
      f'**Live physics is the default.** In the full place, the four large impacts averaged {minfps:.2f} to {maxfps:.2f} FPS in live mode. The largest difference between paired modes was {maxdelta:.2f} FPS. Of {total:,} live frames, {hitches} took longer than 50 ms. The slowest took {worst:.1f} ms. Open **Scenes** and select **Live physics** to switch to Choreographed if a device struggles with the physics load.',
      '',
      'Each large impact has two complete runs per motion mode in each edition. The order of the two modes was reversed in the second round. Recording was off, game sounds were muted and the regular HUD was visible. Setup preceded the measurement window. The two editions were tested in different Studio sessions on one PC. Compare modes within an edition. Device load and the exact resting positions of loose parts vary.',
      '',
      'The comparison covers the first 9.8 seconds from contact. Frame time is the interval reported by the client’s PreRender signal. FPS is 1,000 divided by the mean interval in milliseconds, pooling both runs. The 95th percentile means 95% of intervals were at or below that time. The worst frame can be more noticeable than a small difference in the average.',
      '',
      'Each window ends at the first crossing of 9.8 seconds. The first portable Ship strike logged a second timeline segment after 9.866 seconds. Only the first uninterrupted window contributes to the figures. A separate portable test stopped before the end of its window and was replaced with a complete run. The analysis checks that timestamps increase and the measured intervals span each window.',
      '',
      'Live physics uses Roblox rigid bodies. Choreographed uses anchored poses and precomputed paths. Both modes render the same stages, fragments, tower cuts and effects. Peak counts refer to independent live bodies, which can each have several welded mesh children.',
      '',
      '[Compare frame times on the chart](../../Start.html#motion) · [View the recorded 3D paths](Paths.html) · [Individual frame intervals](Frame_times.csv) · [Machine-readable results](../Validation.json) · [Play controls](../Guide.md)']
    for ed,metrics in perf.items():
        text+=['','## '+ed+' place','',
          '| Scene | Peak live bodies | Live FPS | Scripted FPS | Live p95 | Scripted p95 | Worst live frame | Live frames over 50 ms |',
          '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
        small=[]
        for label,both in metrics.items():
            a=both["Live"]
            if 'Authored' not in both:
                small.append((label,a));continue
            b=both["Authored"]
            row=f'| {label} | {a["peakActive"]} | {a["fps"]:.2f} | {b["fps"]:.2f} | {a["p95Ms"]:.1f} ms | {b["p95Ms"]:.1f} ms | {a["maxMs"]:.1f} ms | {a["over50ms"]} of {a["numberOfFrames"]} |'
            text.append(row)
            print(ed,row)
        text+=['','### Run-to-run variation','',
            'Differences this small in average frame rate can reflect ordinary changes in system load. The separate runs show how much the results moved. All entries are frames per second.','',
            '| Scene | Live 1 | Live 2 | Scripted 1 | Scripted 2 |',
            '| --- | ---: | ---: | ---: | ---: |']
        for label,both in metrics.items():
            if 'Authored' not in both:continue
            vals=both["Live"]["runs"]+both["Authored"]["runs"]
            text.append('| '+label+' | '+' | '.join(format(v,'.2f') for v in vals)+' |')
        text+=['','### Physics cost','',
             'The client sampled Roblox Stats.PhysicsStepTimeMs about every 0.17 seconds during each run. This measures the physics step separately from total frame time. Other work can overlap a physics step, so the two numbers should not be added together.',
             '',
             '| Scene | Live physics step p95 | Scripted physics step p95 | Peak rise | Farthest horizontal travel |',
             '| --- | ---: | ---: | ---: | ---: |']
        for label,both in metrics.items():
            if 'Authored' not in both: continue
            a=both['Live']; b=both['Authored']
            text.append(f'| {label} | {a["sampledPhysicsP95Ms"]:.2f} ms | {b["sampledPhysicsP95Ms"]:.2f} ms | {a["maxRiseStuds"]/3.5:.1f} m | {a["maxRangeStuds"]/3.5:.1f} m |')
        text+=['', 'Travel and rise are measured from each piece’s own release point. The table uses the highest observed value across the two timing runs. The interactive viewer uses a separate recording and measures from the first sample of each piece, so its maxima will differ.','', 'The two single-run scrape checks covered 7 seconds each. Each released one section and 25 small fragments.']
        for label,a in small:text.append(f'- {label} averaged {a["fps"]:.2f} FPS, with a 95th-percentile frame time of {a["p95Ms"]:.1f} ms.')
    text+=['','## How to compare on another PC','',
        '1. Open **Scenes** and choose **Booster strike**. Keep the automatic camera at normal speed.',
        '2. Watch through the falling structure and the first contacts with the ground. **Restart** repeats the shot.',
        '3. In **Scenes**, switch **Live physics** to **Choreographed** to restart the same scene. Switch it back for a fresh live run.',
        '4. Cycle the camera button to **Chase** to follow a panel or **Overhead** to inspect spread. Camera changes alter the rendering load, so use the same view for timing comparisons.',
        '',
        '## Stability checks','',
        'One early portable test produced an extreme secondary bounce when a shard hit the ground. Both editions now limit extreme increases in speed and spin while allowing the initial debris spray. The tables above use the revised builds. A separate stress test forces one falling shard upward at 540 studs/s, checks the speed correction after 0.32 seconds and tracks it to rest. No impulses were injected during performance measurement.','',
        'The high-speed test paths and the 40 m/s collapse threshold are fictional game settings. This is a playback stress test. It provides no real-world structural prediction.']
    (folder/'Performance.md').write_text('\n'.join(text)+'\n',encoding='utf8')
if __name__=='__main__':run()

