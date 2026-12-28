"""Keep full resolution material sources alongside the environment."""
from ground_kit import *
import shutil
def build():
    base=out/'Starbase'/'Ground'
    dest=base/'Textures'
    dest.mkdir(parents=True,exist_ok=True)
    plan=[]
    for mat,length in zip(matlist,repeat):
        for layer in ['BaseColor','Normal','Roughness','Metallic']:
            name=mat+'_'+layer+'.png'
            if layer=='Metallic':
                Image.new('L',(1024,1024),0).save(dest/name,optimize=True)
            else:shutil.copyfile(folderG/name,dest/name)
            with Image.open(dest/name) as im:
                assert im.size==(1024,1024)
                im.verify()
        plan.append(f'| [{mat}](Textures/{mat}_BaseColor.png) | {length:.2f} m | [Normal](Textures/{mat}_Normal.png) · [Roughness](Textures/{mat}_Roughness.png) · [Metallic](Textures/{mat}_Metallic.png) |')
    (base/'Guide.md').write_text("""# Boca Chica ground materials

The [local and portable places](../../Roblox/Guide.md) both assemble close ground detail at runtime. These are the unscaled, 1024 × 1024 PNG sources. For Blender, use sRGB for Base Color and non-color data for the other maps. Feed Normal through a tangent-space Normal Map node. All eight surfaces are dielectric.

| Surface and base color | Nominal repeat | Data maps |
| --- | ---: | --- |
"""+'\n'.join(plan)+"""

The original [coastline and streets](../References.md) determine where surface patches go. Triangles follow the city paving and coastal meshes. Near the camera, the client recycles tufts of grass and small stones. Grading, individual plant locations, sand grains, pebbles, shell pieces, road wear and aggregate are visual estimates. No additional terrain collision is introduced.

## Studio

[GroundDetail](../../Roblox/Source/GroundDetail.luau) streams nearby lots. A detail patch fades into the mapped surface over distance. The full place indexes 1,550 lots. The lighter coast and street meshes in Portable use 966. On clients that accept the combination of static texture data and procedural meshes, the material can use additional roughness and normal maps. The tested build rejected this combination, so it displays base color with baked fine shading and the near-field geometry. Portable reduces the color maps to 512 pixels. Original vehicle and satellite materials have a separate path.

The eight materials and individual geometry clusters are created for this scene. The [map credits](../README.md) apply to the underlying site layout.
""",encoding='utf-8')
if __name__=='__main__':build()
