from params import *
def name(i,group):return 'B23_E%02d_'%i+group
def metadata():
    d=dict(units='metres',axes='Z up, tower toward +Y, X lateral',studs_per_metre=3.5,root='B23_Booster',collection='B23_SuperHeavy',ship=[0,0,H],contactL=[-PADX,0,ZPAD],contactR=[PADX,0,ZPAD],engines=[dict(id=i,primary=name(i,g),socket='B23_Exit_%02d'%i,exit=p,roblox=[p[0]*K,p[2]*K,-p[1]*K],clock_deg=a,cluster=g,gimballed=i<=13) for i,g,a,p in engines()])
    (W/'interfaces.json').write_text(json.dumps(d,indent=2),encoding='utf-8')
if __name__=='__main__':metadata()
