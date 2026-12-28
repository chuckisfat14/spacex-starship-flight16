from pathlib import Path
from PIL import Image
import shutil
p=Path(__file__).resolve().parent
lib=p/'Flight16_Stack'
dest=lib/'Realtime'
dest.mkdir(exist_ok=True)
for tex in (lib/'PBR').glob("*.png"):
    
    if tex.stem.startswith(('Ceramic','Steel')):sz=1024
    elif tex.stem.startswith(('MZ2_', 'B23_Shell')):sz=768
    else:sz=512
    a=Image.open(tex).convert('RGB').resize((sz,sz),Image.Resampling.LANCZOS)
    a.save(dest/tex.name,compress_level=3)
print('Budget:',sum(Image.open(f).width**2*4 for f in dest.glob('*.png'))/1024**2,'MiB')

