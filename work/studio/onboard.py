from place import *
import shutil
from PIL import Image
def build(v=69,ui=69):
    review=rb/'Review'
    path=review/'OnBoard'
    path.mkdir(exist_ok=True)
    rows=[]
    def copy(name,dest):
        asset=p/(name+'.png')
        with Image.open(asset) as image:
            assert image.size[0]>1000
            fmt='jpg' if image.format=='JPEG' else 'png'
        if dest=='instruments-menu':
            with Image.open(asset) as image:image.save(review/'Scenes.png')
        output=path/(dest+'.'+fmt)
        shutil.copy2(asset,output)
        return output.relative_to(review).as_posix()
    def view(group,name,title,keys,caption):
        src=copy(name,group.lower().replace(' ','-')+'-'+('menu' if title=='Select a scene' else str(len(rows)+1).zfill(2)))
        rows.append(dict(group=group,source=src,title=title,keys=keys,caption=caption))
    view('Boarding',f'walk{v}_B_00','Walk up to Pad 2','Scenes • Walk up and ride','Follow B23 straight to the booster. Take S43 on the right for Tower 2. Your avatar uses Roblox’s default R6 animations while you explore.')
    view('Boarding',f'prompt{v}_B_attach','Attach at the booster','Hold E • Attach','Walk close to the bare hull and hold E in the standard Roblox prompt. Your avatar goes limp immediately at T−10. Hold E again on Detach to release the rope and resume normal movement.')
    view('Boarding',f'walk{v}_stairs_12','Climb Tower 2','Explore • Stairs','Follow the steel wayfinding signs for twelve levels. Use the upper gangway to reach the tiled side of Ship 43.')
    view('Boarding',f'walk{v}_lift_05','Take the lift','Hold E • Ride lift','Step into the cage at the foot of Tower 2. Hold E to go up. The lift and stairs meet at the same gangway.')
    view('Boarding',f'prompt{v}_S_letgo','Hang from Ship 43','Hold E • Attach','The black line connects directly to Ship. Your own avatar keeps R6-compatible clothing and accessories. Right-drag and scroll to frame the ride.')
    view('Ride',f'walk{v}_B_03','Start the countdown','Launch','The access structures disappear as the countdown starts. The rope and five loose joints continue straight through liftoff. The booster returns to the tower and then travels by road.')
    view('Ride',f'flight{v}/R03281','Climb out of the atmosphere','Auto cam','The upper stage clears the coastline. Stay on Auto cam for the tether view. Select the camera button to change views without disconnecting.')
    view('Ride',f'flight{v}/R15804','Drift in orbit','Right-drag • Scroll','Stay with your avatar or select Onboard. The planet turns below the ship as the flight compresses to a single lap.')
    view('Ride',f'flight{v}/R18736','Cross back into the atmosphere','Onboard','The orbital camera passes back to local terrain. The same avatar and rope remain active while the stage returns from the west-northwest.')
    view('Recovery',f'flight{v}/D0_05920','Follow Super Heavy','Scenes • Booster catch','The landing burn settles Booster 23 between the arms. The carriage lowers it to the mount to reconnect for offload.')
    view('Recovery',f'flight{v}/D0_11400','Swing onto the transporter','Scenes • Unload and transfer','The arm angles change independently while the captured booster moves across the pad. The load is kept upright as it settles into the stand.')
    view('Recovery',f'flight{v}/BTruck','Haul the booster','Scenes • Convoy to Mega Bay 1','Two modular trucks support the black stand. Three escorts light the route through the production district. Cycle the camera to Booster to stay with the convoy.')
    view('Recovery',f'flight{v}/D0_16352','Turn for deorbit','Camera • Ship','One inner engine lights during the return maneuver. The camera increases the apparent distance to Earth while the instruments follow the simulated trajectory.')
    view('Recovery',f'flight{v}/D0_18500','Enter over the ocean','Scenes • Reentry','The plasma layer gathers around the heat shield. Select Pad to wait for the returning stage.')
    view('Recovery',f'flight{v}/D0_23100','Catch the second stage','Scenes • Ship catch','The final engine shuts down as the arms take the load. Watch the carriage descend and the service head swing back into position.')
    view('Instruments',f'inst{ui}_menu','Select a scene','Scenes','Choose a recovery chapter, start a ride, or play an alternate impact. Space pauses playback. Select Hide controls to remove the interface.')
    view('Instruments',f'inst{ui}_both','Measure both stages','Sensors • 3D map','Both displays start off. Sensors shows body-frame angular rate, proper acceleration and magnetic field. Tower 2 is the position origin. X points east, Y up and Z south.')
    view('Instruments',f'inst{ui}_lap','Plot the orbit','3D map','Drag to rotate. Cycle Both to focus on one stage. Use + and − to zoom and Reset to restore the view. The grid becomes a globe at orbital range.')
    view('Instruments',f'inst{ui}_transfer','Check arm height','Sensors','During transfer the coordinates show where the centre of the booster moves relative to the tower. Gravity produces a support reading on the mount and nearly zero on the orbiting stage.')
    view('Night',f'yard{ui}_12','See the pad at night','Auto light','Cycle between the mission clock, night and day. During the recovery the automatic light changes from daylight through dusk and back.')
    view('Night',f'yard{ui}_07','Visit Starbase','Places • Starbase sign','Select a place while exploring. Choose Fly, hold Rise or Lower to change height and tap Cruise to change speed.')
    view('Night',f'yard{ui}_05','Explore the village','Places • Starbase Village','Streetlights and window glow mark the streets while the land beyond the settlement stays dark. Select Launch to return to the countdown.')
    view('Free cam',f'flight{ui}/V_free','Leave the fixed cameras','Free cam','Drag with a mouse or touch to orbit. Scroll or pinch to change distance. Middle-drag pans and Recenter restores the framing. Space pauses while the camera stays live.')
    view('Free cam',f'flight{ui}/V_freeOrbit','Choose your stage','S43 ⇄ B23','Select the stage button to switch between the orbiting Ship and the booster on the ground. Toggle Free cam off to return to the previous view.')
    view('Free cam',f'flight{ui}/Fly','Move through the city','Explore • Fly','Drag to look and hold an on-screen arrow to move. Use Rise or Lower for height. The lower-right speed selector cycles through Slow, Cruise and Fast.')
    view('Payload',f'flight{ui}/D6_08358','Open the payload bay','Scenes • Starlink deploy','The door tips inward and retracts behind the skin. All 24 satellites begin as separate models in the stack.')
    view('Payload',f'flight{ui}/D6_08675','Clear the slot','Ship 43 • Dispenser','The feed bar advances the bottom spacecraft along the rollers. The counter changes once it clears the hull.')
    view('Payload',f'flight{ui}/D6_09124','Extend both solar arrays','Starlink V3 • 02 / 24','Two blankets unroll as each satellite drifts away. The spread and speed are reconstructed for the compressed game clock.')
    view('Payload',f'flight{ui}/D6_12178','Look inside the dispenser','Starlink V3 • Interior','Follow the stack down past the trusses. Rewind and pause to see a satellite cross the rollers again.')
    view('Payload',f'flight{ui}/D6_12921','Finish the deployment','Starlink V3 • 24 / 24','The last spacecraft is free, the bay door is back in place and Ship continues its lap. Select Free cam for another angle.')
    view('Flight timing',f'flight{v}/D0_15520','Why the turn takes time','Game clock • T+02:35.2','The simulation compresses nearly a day of flight. At this point Ship is rotating for deorbit with its engines off. On the real launch clock the same timestamp fell during the booster’s boostback burn.')
    view('Flight timing',f'flight{v}/D0_21925','Steer with three engines','Ship • Landing flip','Watch the exhaust change direction with the nozzles. The landing sequence steps down from three firing engines to two, then one, before cutoff. The precise steering angles are simulated.')
    view('Ground',f'flight67/GDirt','Inspect the ground','Explore • Pad 2','The nearby ground adds material grain, small stones and tufts of grass. The plants fade as you gain altitude.')
    (review/'OnBoard.html').write_text((p/'onboard.html').read_text(encoding='utf8').replace('__SCREENS__',json.dumps(rows,ensure_ascii=False)),encoding='utf8')
if __name__=='__main__':build(*map(int,sys.argv[1:]))

