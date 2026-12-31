"""Build a local art-direction contact sheet. No artwork is copied into game.zip."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from vision5 import _open, _metrics, _pixels

VISUAL = ('style','model','material','lighting','depth','motion','life')
CHECKS = ('artDirection','assetDetail','staging','characterMotion','playerChoice','revision')

def compare(project, build):
    """Allow technical prototypes without an art target. Final approval requires one."""
    target = Path(project)/'art-target.png'
    if not target.exists():
        return
    if target.is_symlink() or not target.is_file():
        raise ValueError('Use a regular project-local art-target.png')
    levels=sorted((build/'captures').glob('level-*.png'))
    if not levels:raise ValueError('Missing level captures')
    images=[]
    labels=[]
    for frame in levels:
        n=frame.stem.split('-')[-1]
        images.extend((target,frame,frame.with_name('moved-'+n+'.png')))
        labels.extend(('ART TARGET','CHAPTER '+str(int(n)+1),'AFTER INPUT'))
    board = Image.new('RGB',(1920,404*len(levels)),'#102332')
    draw = ImageDraw.Draw(board)
    for i, (src, title) in enumerate(zip(images,labels)):
        y,x = divmod(i,3)
        img = _open(src)
        if _metrics(_pixels(img.copy()))['blank']:
            raise ValueError('Empty art comparison image: '+src.name)
        fitted = ImageOps.contain(img,(624,352),Image.Resampling.LANCZOS)
        board.paste(fitted,(x*640+(640-fitted.width)//2,y*404+42+(352-fitted.height)//2))
        draw.text((x*640+12,y*404+12),title,fill='#F5E9C9',font_size=18)
    board.save(build/'art-review.jpg',quality=92)
