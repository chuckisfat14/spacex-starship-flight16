from place import *
import shutil
from PIL import Image
def build(v=59,ui=55):
    review=rb/'Review'
    path=review/'OnBoard'
    path.mkdir(exist_ok=True)
    rows=[]
    def copy(name,dest):
        asset=p/(name+'.png')
        with Image.open(asset) as image:
            assert image.size[0]>1000
            fmt='jpg' if image.format=='JPEG' else 'png'
        if asset==p/'cv4_16352.png':shutil.copy2(asset,review/('Recovery.'+fmt))
        if dest=='instruments-menu':
            with Image.open(asset) as image:image.save(review/'Scenes.png')
        output=path/(dest+'.'+fmt)
        shutil.copy2(asset,output)
        return output.relative_to(review).as_posix()
    def view(group,name,title,keys,caption):
        src=copy(name,group.lower()+'-'+('menu' if title=='Select a scene' else str(len(rows)+1).zfill(2)))
        rows.append(dict(group=group,source=src,title=title,keys=keys,caption=caption))
    view('Boarding',f'walk{v}_B_00','Walk up to Pad 2','F5 • T • Walk up and ride','Follow B23 straight to the booster. Take S43 on the right for Tower 2. Your avatar uses Roblox’s default R6 animations while you explore.')
    view('Boarding','latestBooster','Attach at the booster','Hold E • Attach','Walk close to the bare hull and hold E in the standard Roblox prompt. Your avatar goes limp immediately at T−10. Hold E again to release the rope and resume normal movement.')
    view('Boarding',f'walk{v}_stairs_12','Climb Tower 2','W A S D • Stairs','Follow the steel wayfinding signs for twelve levels. Use the upper gangway to reach the tiled side of Ship 43.')
    view('Boarding',f'walk{v}_lift_05','Take the lift','Hold E • Ride lift','Step into the cage at the foot of Tower 2. Hold E to go up. The lift and stairs meet at the same gangway.')
    view('Boarding','latestShip','Hang from Ship 43','Hold E • Attach','The black line connects directly to Ship. Your own avatar keeps R6-compatible clothing and accessories. Right-drag and scroll to frame the ride.')
    view('Ride',f'walk{v}_B_03','Start the countdown','L • Launch','The access structures disappear as the countdown starts. The rope and five loose joints continue straight through liftoff. The booster returns to the tower and then travels by road.')
    view('Ride','continuous47_S_03281','Climb out of the atmosphere','V • Camera','The upper stage clears the coastline. Stay on Auto cam for the tether view. Use V to change views without disconnecting.')
    view('Ride','continuous47_S_15804','Drift in orbit','Right-drag • Scroll','Stay with your avatar or use O for the onboard camera. The planet turns below the ship as the flight compresses to a single lap.')
    view('Ride','continuous47_S_18736','Cross back into the atmosphere','O • Onboard','The orbital camera passes back to local terrain. The same avatar and rope remain active while the stage returns from the west-northwest.')
    view('Recovery','cv0_05900','Follow Super Heavy','T • Booster catch','The landing burn settles Booster 23 between the arms. The carriage lowers it to the mount to reconnect for offload.')
    view('Recovery','cv0_11400','Swing onto the transporter','T • Unload and transfer','The arm angles change independently while the captured booster moves across the pad. The load is kept upright as it settles into the stand.')
    view('Recovery','cv0_16400','Haul the booster','T • Convoy to Mega Bay 1','Two modular trucks support the black stand. Three escorts light the route through the production district. Select Booster with V to stay with the convoy.')
    view('Recovery','cv4_16352','Turn for deorbit','C • External Ship camera','One inner engine lights during the return maneuver. The camera increases the apparent distance to Earth while the instruments follow the simulated trajectory.')
    view('Recovery','cv4_18500','Enter over the ocean','T • Reentry','The plasma layer gathers around the heat shield. Switch to the ground camera with G to wait for the returning stage.')
    view('Recovery','cv0_23100','Catch the second stage','T • Ship catch','The final engine shuts down as the arms take the load. Watch the carriage descend and the service head swing back into position.')
    view('Instruments',f'inst{ui}_menu','Select a scene','T • Scenes','Choose a recovery chapter, start a ride, or play an alternate impact. Space pauses playback. H hides the interface.')
    view('Instruments',f'inst{ui}_both','Measure both stages','K • Sensors     J • 3D map','Both displays start off. K shows body-frame angular rate, proper acceleration and magnetic field. Tower 2 is the position origin. X points east, Y up and Z south.')
    view('Instruments',f'inst{ui}_lap','Plot the orbit','J • 3D map','Drag to rotate. Cycle Both to focus on one stage. Use + and − to zoom and Reset to restore the view. The grid becomes a globe at orbital range.')
    view('Instruments',f'inst{ui}_transfer','Check arm height','K • Sensors','During transfer the coordinates show where the centre of the booster moves relative to the tower. Gravity produces a support reading on the mount and nearly zero on the orbiting stage.')
    view('Night',f'yard{ui}_12','See the pad at night','N • Lighting','Cycle between the mission clock, night and day. During the recovery the automatic light changes from daylight through dusk and back.')
    view('Night',f'yard{ui}_07','Visit Starbase','I • P • Starbase sign','Select a place while exploring. Press F for free flight. Use Q and E to change height and hold Shift to travel faster.')
    view('Night',f'yard{ui}_05','Explore the village','I • P • Starbase Village','Streetlights and window glow mark the streets while the land beyond the settlement stays dark. Press I again for the launch.')
    (review/'OnBoard.html').write_text((p/'onboard.html').read_text(encoding='utf8').replace('__SCREENS__',json.dumps(rows,ensure_ascii=False)),encoding='utf8')
if __name__=='__main__':build(int(sys.argv[1]) if len(sys.argv)>1 else 59)

