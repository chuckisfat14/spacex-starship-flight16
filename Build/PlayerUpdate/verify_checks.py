"""Validate the captured client measurements. No Studio connection is required."""
from pathlib import Path
import re, json
root=Path(__file__).resolve().parent

def read(label):
    return json.loads((root/(label+".json")).read_text(encoding="utf-8"))
def rows(record):
    line=record["results"]
    return [line[str(i+1)] for i in range(len(line))] if isinstance(line,dict) else line

flight=read("flightControls")
assert flight["fly"]==flight["again"]=="Fly" and flight["ret"]==flight["explore"]=="Walk"
assert flight["move"]["1"]>20 and flight["move"]["4"]>20
assert flight["descent"]["3"]<0 and flight["control"]["3"]<0 and flight["up"]["3"]>0
assert flight["tap"]>5 and flight["off"] and flight["respectsPause"] and flight["hover"]<.2
assert flight["lockAfterDown"]==flight["walkDefault"]=="Enum.MouseBehavior.Default"
print("Avatar moved forward %.2f studs. Camera displacement %.2f." % (flight["move"]["1"],flight["move"]["4"]))

launch=read("launchAudio")
assert launch["silent"]==0 and launch["floor"]>1 and launch["wraps"]>10 and launch["samples"]>80
sweep=read("audioSweep")
assert sweep["ended"]>=16.5 and sweep["roomChecks"]>0 and sweep["roarChecks"]>0
assert sweep["minStatic"]>0 and sweep["minRoar"]>0
assert not any(sweep[k] for k in ("stalls","engineStops","ambientStops"))
print("Pad through cutoff,",sweep["frames"],"frames and",sweep["roarChecks"],"engine checks.")
wind=read("wind")
assert wind["errors"]==0
for r in rows(wind):
    assert r["ambient"] and ((r["wind"]==r["gust"]==0) if r["orbit"] else min(r["wind"],r["gust"])>0)
print(launch["samples"],"continuous launch samples,",launch["wraps"],"loop wraps,",len(rows(wind)),"listener checks.")

shake=rows(read("vibration"))
assert len(shake)==20
for r in shake:
    assert 0<=r["rms"]<=r["peak"]<2
    if r["metres"]>=650 or not r["load"]: assert r["peak"]==0
assert all(after["peak"]>before["peak"] for before,after in zip(shake[:5],shake[1:6]))
assert all(after["peak"]<=before["peak"] for before,after in zip(shake[6:13],shake[7:14]))
assert all(s["v"]==0 for s in read("shakeSweep") if s["view"] in ("Walk","Fly","Paused","Menu"))
print("Maximum vertical vibration %.4f pixels at 1080p." % max(s["peak"] for s in shake))

payload=read("payload")
assert payload["n"]==payload["seen"]==payload["final"]==24 and payload["door"]==0
assert payload["samples"]==200 and payload["near"]<=2 and payload["nearestTwo"]>30
print("Payload minimum visible separation %.2f m." % payload["nearestTwo"])

m=read("mission")
assert m["ended"]=="Complete" and m["version"]=="PublishHD-2" and m["played"]==252
assert m["materials"]==837 and m["released"]==24 and m["lastPower"]==m["lastShake"]==0
assert not (m["windInSpace"] or m["windMissing"] or m["shakeErrors"] or m["anyStopped"])
assert {"Super Heavy caught","Starship caught","Double recovery complete"}<={p[1] for p in m["phases"]}
print("Mission complete,",m["frames"],"frames. During this run Studio reported",m["ambientSilent"],"zero ambient and",m["roarSilent"],"zero roar meter samples.")

plume=read("plume")
assert plume["nozzles"]==39 and plume["sheets"]==12
snap=plume["rows"]
if isinstance(snap,dict): snap=list(snap.values())
assert all(r["flow"]==r["valid"] and r["shake"]==0 for r in snap)
assert any(r["flow"]==33 and r["spray"]>0 for r in snap if abs(r["t"]-2.63)<.01)
scenes=read("scenes")
if isinstance(scenes,dict): scenes=list(scenes.values())
assert len(scenes)==6 and all(r["ambience"] and r["clock"]>r["t"] for r in scenes)
assert sum(1 for r in scenes if r.get("collapse"))==2
assert all(r["active"]=="Glancing contact" and not r["collapse"] for r in scenes if "scrape" in r["scene"])
print(len(snap),"paused exhaust checks,",len(scenes),"scenarios.")
for doc in (root/"README.md",root.parent/"Publish.md"):
    for link in re.findall(r"\]\(([^)]+)\)",doc.read_text(encoding="utf-8")):
        if not link.startswith("https://"): assert (doc.parent/link).exists(),link
print("Local documentation links verified.")
