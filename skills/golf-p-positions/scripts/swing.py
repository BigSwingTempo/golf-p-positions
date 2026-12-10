#!/usr/bin/env python3
"""Deterministic helpers for the golf-p-positions agent skill."""
import argparse
import json
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter


# Reference line for each measurable position, and the image rotation that opens the face for a
# right-handed golfer from down the line (+1 clockwise, -1 counter-clockwise). Mirrored for left-handers.
CLUBFACE_RULES={'P2':('spine',-1),'P4':('lead forearm',1),'P6':('spine',-1)}
# At P3 and P5 the shaft can lie flat to the camera, where turning the face barely moves the line in the image.
NOT_MEASURABLE=('P1','P3','P5','P7')
DEFAULT_TOLERANCE=3.0
DEFAULT_POINT_ERROR=1.0
STATUS_COLOURS={'open':'#ff6b4a','closed':'#4aa8ff','neutral':'#4ade80','too_close_to_call':'#ffc83d'}


def run(args, capture=False):
    return subprocess.run(args, check=True, text=True, capture_output=capture)


def fresh(path):
    path.mkdir(parents=True, exist_ok=True)
    if any(path.iterdir()):
        raise SystemExit(f'Use an empty output directory: {path}')


def font(size):
    try:
        return ImageFont.truetype('DejaVuSans-Bold.ttf', size)
    except OSError:
        return ImageFont.load_default(size=size)


def prepare(video, work):
    fresh(work)
    frames = work / 'frames'
    frames.mkdir()
    probe = json.loads(run(['ffprobe','-v','error','-select_streams','v:0',
        '-show_streams','-show_format','-show_frames','-show_entries',
        'stream=width,height,avg_frame_rate,r_frame_rate:format=duration:frame=best_effort_timestamp_time',
        '-of','json',str(video)], True).stdout)
    run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(video),'-map','0:v:0',
         '-fps_mode','passthrough','-start_number','1',str(frames/'frame_%06d.png')])
    files = sorted(frames.glob('frame_*.png'))
    if not files:
        raise SystemExit('No decoded video frames.')
    timestamps = [f.get('best_effort_timestamp_time') for f in probe.get('frames', [])]
    # Avoid mislabeling if the decoder and probe do not agree on frame count.
    aligned = len(timestamps) == len(files)
    rows = [{'index':i+1, 'file':str(p.relative_to(work)),
             'timestamp_seconds':float(timestamps[i]) if aligned and timestamps[i] not in (None,'N/A') else None}
            for i,p in enumerate(files)]
    with Image.open(files[0]) as first:
        size = first.size
    manifest = {'source':str(video.resolve()), 'stream':probe['streams'][0],
                'duration_seconds':probe.get('format',{}).get('duration'),
                'decoded_size':list(size),'frame_count':len(files),'frames':rows}
    (work/'manifest.json').write_text(json.dumps(manifest,indent=2))
    cols, per_page, tw, band = 5, 30, 180, 28
    th = round(tw*size[1]/size[0])
    for start in range(0,len(files),per_page):
        page = files[start:start+per_page]
        sheet = Image.new('RGB',(cols*tw,math.ceil(len(page)/cols)*(th+band)), '#20252a')
        d = ImageDraw.Draw(sheet)
        for j,p in enumerate(page):
            x,y = j%cols*tw,j//cols*(th+band)
            with Image.open(p) as frame:
                thumb = frame.convert('RGB')
                thumb.thumbnail((tw,th),Image.Resampling.LANCZOS)
                sheet.paste(thumb,(x+(tw-thumb.width)//2,y+band+(th-thumb.height)//2))
            d.text((x+6,y+3),f'{start+j+1:04d}',font=font(19),fill='white')
        sheet.save(work/f'contact_{start//per_page+1:03d}.jpg',quality=93,subsampling=0)
    print(f'Decoded {len(files)} frames. Inspect numbered contact sheets in {work}.')


def load_exports(folder, names):
    for name in names:
        with Image.open(folder/name) as frame:
            yield frame.convert('RGB')


def build_collage(images, size, tile_width, square, captions=None):
    """Lay out ten frames in two columns, drawing any caption on its finished tile."""
    th=tile_width if square else round(tile_width*size[1]/size[0])
    gutter=6
    grid=Image.new('RGB',(2*tile_width+gutter,5*th+4*gutter),'#121212')
    d=ImageDraw.Draw(grid)
    for i,tile in enumerate(images):
        if square:
            side=min(tile.size); l=(tile.width-side)//2; t=(tile.height-side)//2
            tile=tile.crop((l,t,l+side,t+side))
        tile=tile.resize((tile_width,th),Image.Resampling.LANCZOS)
        if captions and captions[i]:
            draw_caption(tile,*captions[i])
        x,y=i%2*(tile_width+gutter),i//2*(th+gutter)
        grid.paste(tile,(x,y))
        d.text((x+round(tile_width*.03),y+round(tile_width*.02)),f'P{i+1}',font=font(max(16,round(tile_width*.07))),fill='white',stroke_width=2,stroke_fill='#121212')
    return grid


def export(work, selection, out, crop, scale, tile_width, square, clubface=None, tolerance=DEFAULT_TOLERANCE, point_error=DEFAULT_POINT_ERROR):
    m=json.loads((work/'manifest.json').read_text())
    selections=json.loads(selection.read_text())
    keys=[f'P{i}' for i in range(1,11)]
    if set(selections)!=set(keys):
        raise SystemExit('Selections must contain exactly P1 through P10.')
    indices=[selections[k] for k in keys]
    if any(type(n) is not int or not 1<=n<=m['frame_count'] for n in indices) or any(a>=b for a,b in zip(indices,indices[1:])):
        raise SystemExit('Frame indices must be valid integers in strictly increasing order.')
    width,height=m['decoded_size']
    if crop and not (0<=crop[0]<crop[2]<=width and 0<=crop[1]<crop[3]<=height):
        raise SystemExit('Crop outside source image or empty.')
    if scale<1 or tile_width<100:
        raise SystemExit('Scale must be >=1 and tile width >=100.')
    # Check the marks first, so a mistake in them cannot leave a half-finished export behind.
    results=load_clubface(clubface,tolerance,point_error,crop or [0,0,width,height]) if clubface else None
    fresh(out)
    chosen=[]
    for i,n in enumerate(indices,1):
        rec=m['frames'][n-1]
        with Image.open(work/rec['file']) as frame:
            im=frame.convert('RGB')
        if im.size!=(width,height):
            raise SystemExit('Video has changing frame sizes; normalize source first.')
        if crop: im=im.crop(crop)
        im=im.resize((im.width*scale,im.height*scale),Image.Resampling.LANCZOS)
        im=im.filter(ImageFilter.UnsharpMask(radius=2.0,percent=115,threshold=3))
        file=out/f'P{i:02d}.jpg'
        im.save(file,quality=97,subsampling=0,optimize=True)
        chosen.append({'position':f'P{i}','frame':n,'timestamp_seconds':rec['timestamp_seconds'],'file':file.name})
    size=im.size
    grid=build_collage(load_exports(out,[f'P{i:02d}.jpg' for i in range(1,11)]),size,tile_width,square)
    grid.save(out/'P1-P10.jpg',quality=95,subsampling=0,optimize=True)
    (out/'selection_manifest.json').write_text(json.dumps({'source':m['source'],'source_size':[width,height],
        'crop':crop,'scale':scale,'image_size':list(size),'collage_size':list(grid.size),'positions':chosen},indent=2))
    print(f'Exported 10 JPEGs at {size[0]}x{size[1]} and collage {grid.width}x{grid.height}.')
    if results:
        write_clubface(out,results,crop or [0,0,width,height],scale,size,tile_width,square,tolerance,point_error)


def zoom(work, frame, out, box, long_side):
    """Enlarge a source frame under a grid labelled in source pixels, for reading coordinates."""
    m=json.loads((work/'manifest.json').read_text())
    if type(frame) is not int or not 1<=frame<=m['frame_count']:
        raise SystemExit(f'Frame must be between 1 and {m["frame_count"]}.')
    if out.exists():
        raise SystemExit(f'Output already exists: {out}')
    width,height=m['decoded_size']
    left,top,right,bottom=box or (0,0,width,height)
    if not (0<=left<right<=width and 0<=top<bottom<=height):
        raise SystemExit('Box outside source image or empty.')
    if long_side<100:
        raise SystemExit('Long side must be >=100.')
    factor=max(1,long_side//max(right-left,bottom-top))
    with Image.open(work/m['frames'][frame-1]['file']) as source:
        crop=source.convert('RGB').crop((left,top,right,bottom))
    crop=crop.resize((crop.width*factor,crop.height*factor),Image.Resampling.NEAREST)
    step=next((n for n in (1,2,5,10,20,50,100,200,500,1000,2000) if n*factor>=80),5000)
    margin=70
    sheet=Image.new('RGB',(crop.width+margin,crop.height+margin),'#121212')
    sheet.paste(crop,(margin,margin))
    layer=Image.new('RGBA',sheet.size,(0,0,0,0))
    d=ImageDraw.Draw(layer)
    label=font(20)
    for value in range(math.ceil(left/step)*step,right+1,step):
        x=margin+(value-left)*factor
        d.line([(x,margin-10),(x,sheet.height)],fill=(255,235,59,140),width=1)
        d.text((x,margin-14),str(value),font=label,fill='white',anchor='mb')
    for value in range(math.ceil(top/step)*step,bottom+1,step):
        y=margin+(value-top)*factor
        d.line([(margin-10,y),(sheet.width,y)],fill=(255,235,59,140),width=1)
        d.text((margin-14,y),str(value),font=label,fill='white',anchor='rm')
    out.parent.mkdir(parents=True,exist_ok=True)
    Image.alpha_composite(sheet.convert('RGBA'),layer).convert('RGB').save(out)
    print(f'Frame {frame}: {out} shows x {left}-{right}, y {top}-{bottom} at {factor}x, grid every {step} source px.')


def tilt(line):
    """Image angle of an undirected line from vertical: clockwise positive, in [-90, 90)."""
    (x0,y0),(x1,y1)=line
    return wrap(math.degrees(math.atan2(x1-x0,y0-y1)))


def wrap(angle):
    return (angle+90)%180-90


def line_error(line, point_error):
    """Estimated angle error of a line whose two ends are each located to +/-point_error."""
    return math.degrees(math.atan(math.sqrt(2)*point_error/math.dist(*line)))


def classify(deviation, uncertainty, tolerance):
    """Only give a verdict when the whole error range sits on one side of the neutral boundary."""
    size=abs(deviation)
    if size+uncertainty<=tolerance:
        return 'neutral'
    if size-uncertainty>tolerance and size+uncertainty<90:
        return 'open' if deviation>0 else 'closed'
    return 'too_close_to_call'


def measure(position, face, reference, handedness, tolerance, point_error):
    """Compare the clubface line with the position's reference line. Positive deviation is open."""
    name,opens=CLUBFACE_RULES[position]
    mirror=1 if handedness=='right' else -1
    lean=mirror*tilt(reference)
    if name=='spine' and lean<=0:
        raise SystemExit(f'{position}: the spine line leans away from the ball; check the points and handedness '
                         '(a mirrored video shows the opposite handedness).')
    deviation=opens*mirror*wrap(tilt(face)-tilt(reference))
    uncertainty=math.hypot(line_error(face,point_error),line_error(reference,point_error))
    status=classify(deviation,uncertainty,tolerance)
    warning=None
    if name!='spine' and opens*lean>0:
        status='too_close_to_call'
        warning='The lead forearm leans the unexpected way in the image, so the open direction is undetermined.'
    return {'status':status,'reference':name,'deviation_deg':round(deviation,1),'uncertainty_deg':round(uncertainty,1),
            'face_tilt_deg':round(tilt(face),1),'reference_tilt_deg':round(tilt(reference),1),'warning':warning}


def read_point(value, position, field, bounds):
    if (not isinstance(value,list) or len(value)!=2
            or any(type(n) not in (int,float) or not math.isfinite(n) for n in value)):
        raise SystemExit(f'{position}: {field} must be [x, y] in source pixels.')
    if not (bounds[0]<=value[0]<=bounds[2] and bounds[1]<=value[1]<=bounds[3]):
        raise SystemExit(f'{position}: {field} {value} is outside the exported image area.')
    return tuple(value)


def read_line(entry, position, keys, field, bounds):
    if not isinstance(entry,dict) or set(entry)!=set(keys):
        raise SystemExit(f'{position}: {field} must contain exactly {" and ".join(keys)}.')
    line=tuple(read_point(entry[k],position,f'{field}.{k}',bounds) for k in keys)
    if line[0]==line[1]:
        raise SystemExit(f'{position}: {field} needs two different points.')
    return line


def read_annotations(data, tolerance, point_error, bounds):
    """Validate the agent's marks and calculate a result for each position that gets one."""
    if not isinstance(data,dict) or set(data)!={'handedness','view','positions'}:
        raise SystemExit('Annotations must contain exactly handedness, view and positions.')
    if data['handedness'] not in ('right','left'):
        raise SystemExit('handedness must be "right" or "left".')
    if data['view']!='down_the_line':
        raise SystemExit('Only the "down_the_line" view is supported for clubface checks.')
    marks=data['positions']
    if not isinstance(marks,dict) or set(marks)!=set(CLUBFACE_RULES):
        raise SystemExit(f'positions must contain exactly {", ".join(CLUBFACE_RULES)}. '
                         'P1, P3, P5 and P7 are reported as not measurable, and P8-P10 are not annotated.')
    results={p:{'status':'not_measurable'} for p in NOT_MEASURABLE}
    for position,entry in marks.items():
        if isinstance(entry,dict) and entry.get('status')=='unreadable':
            if set(entry)!={'status','reason'} or not isinstance(entry['reason'],str) or not entry['reason'].strip():
                raise SystemExit(f'{position}: an unreadable position needs only status and a reason.')
            results[position]={'status':'unreadable','reason':entry['reason'].strip()}
            continue
        if not isinstance(entry,dict) or set(entry)!={'clubface','reference'}:
            raise SystemExit(f'{position}: give clubface and reference, or status "unreadable" and a reason.')
        face=read_line(entry['clubface'],position,('heel','toe'),'clubface',bounds)
        reference=read_line(entry['reference'],position,('start','end'),'reference',bounds)
        results[position]={**measure(position,face,reference,data['handedness'],tolerance,point_error),
                           'clubface_points':face,'reference_points':reference}
    return results


def caption_for(result, tolerance):
    """Return the headline, its colour and a detail line, or None when a position has no label."""
    status=result.get('status')
    if status is None:
        return None
    if status=='not_measurable':
        return 'Clubface: not measurable','#ffffff','The face cannot be judged from this view'
    if status=='unreadable':
        return 'Clubface: not readable','#ffffff',result['reason']
    if result['warning']:
        return 'Clubface: TOO CLOSE TO CALL',STATUS_COLOURS[status],f"Open direction undetermined against the {result['reference']}"
    size=abs(result['deviation_deg'])
    side='open' if result['deviation_deg']>0 else 'closed'
    headline={'too_close_to_call':'too close to call'}.get(status,status).upper()
    detail=f"{size:.1f}\u00b0 {side} vs {result['reference']}, \u00b1{result['uncertainty_deg']:.1f}\u00b0 est. (neutral \u00b1{tolerance:g}\u00b0)"
    return f'Clubface: {headline}',STATUS_COLOURS[status],detail


def draw_caption(im, headline, colour, detail):
    """Draw a two-line band across the bottom of the image, shrinking the text until it fits."""
    pad=round(im.width*.02)
    size=max(14,round(im.width*.04))
    d=ImageDraw.Draw(im)
    while size>10 and max(d.textlength(headline,font=font(size)),d.textlength(detail,font=font(round(size*.68))))>im.width-2*pad:
        size-=1
    small=round(size*.68)
    height=round(size*1.25+small*1.25+pad*1.4)
    box=(0,im.height-height,im.width,im.height)
    im.paste(Image.blend(im.crop(box),Image.new('RGB',(im.width,height),'#101418'),.78),box)
    d.text((pad,box[1]+round(pad*.6)),headline,font=font(size),fill=colour)
    d.text((pad,box[1]+round(pad*.6+size*1.25)),detail,font=font(small),fill='#e8e8e8')


def stamp(im, colour, shapes):
    """Paint antialiased lines and dots, working only on the region they touch."""
    extent=[]
    for points,width in shapes:
        extent+=[(x-width,y-width) for x,y in points]+[(x+width,y+width) for x,y in points]
    left=max(0,math.floor(min(x for x,_ in extent))); top=max(0,math.floor(min(y for _,y in extent)))
    right=min(im.width,math.ceil(max(x for x,_ in extent))); bottom=min(im.height,math.ceil(max(y for _,y in extent)))
    if left>=right or top>=bottom:
        return
    ss=3
    mask=Image.new('L',((right-left)*ss,(bottom-top)*ss),0)
    d=ImageDraw.Draw(mask)
    for points,width in shapes:
        pts=[((x-left)*ss,(y-top)*ss) for x,y in points]
        if len(pts)==1:
            (x,y),r=pts[0],width*ss/2
            d.ellipse((x-r,y-r,x+r,y+r),fill=255)
        else:
            d.line(pts,fill=255,width=round(width*ss))
    mask=mask.resize((right-left,bottom-top),Image.Resampling.LANCZOS)
    im.paste(Image.new('RGB',mask.size,colour),(left,top),mask)


def dashes(centre, angle, length, dash):
    """Split a line of the given image tilt and length, centred on a point, into dashes."""
    ux,uy=math.sin(math.radians(angle)),-math.cos(math.radians(angle))
    count=max(1,round(length/(2*dash)))
    start=-count*dash
    return [(centre[0]+ux*(start+2*k*dash+a),centre[1]+uy*(start+2*k*dash+a)) for k in range(count+1) for a in (0,dash)]


def draw_lines(im, result, to_image):
    """Draw the reference line, the clubface line, and both as long guides through the clubhead."""
    if 'clubface_points' not in result:
        return
    heel,toe=map(to_image,result['clubface_points'])
    start,end=map(to_image,result['reference_points'])
    colour=STATUS_COLOURS[result['status']]
    width=max(3,round(im.width/400))
    centre=((heel[0]+toe[0])/2,(heel[1]+toe[1])/2)
    length=max(2.2*math.dist(heel,toe),im.width*.14)
    dash=max(4,round(im.width/160))
    def guide(angle):
        points=dashes(centre,angle,length,dash)
        return [([points[i],points[i+1]],width*.6) for i in range(0,len(points),2)]
    stamp(im,'#000000',[([start,end],width+3)]+[(s,w+2) for s,w in guide(result['reference_tilt_deg'])])
    stamp(im,'#ffffff',[([start,end],width)]+guide(result['reference_tilt_deg']))
    stamp(im,'#000000',[(s,w+2) for s,w in guide(result['face_tilt_deg'])]+[([heel,toe],width+3),([heel],width*2.4+3),([toe],width*2.4+3)])
    stamp(im,colour,guide(result['face_tilt_deg'])+[([heel,toe],width),([heel],width*2.4),([toe],width*2.4)])


def load_clubface(path, tolerance, point_error, bounds):
    if tolerance<0 or point_error<=0:
        raise SystemExit('Neutral tolerance must be >=0 and point error must be >0.')
    try:
        data=json.loads(path.read_text())
    except (OSError,ValueError) as error:
        raise SystemExit(f'Could not read clubface marks from {path}: {error}')
    return read_annotations(data,tolerance,point_error,bounds)


def write_clubface(exports, results, crop, scale, size, tile_width, square, tolerance, point_error):
    """Write annotated copies to a clubface folder, leaving the clean images untouched."""
    out=exports/'clubface'
    out.mkdir()
    to_image=lambda point:((point[0]-crop[0])*scale,(point[1]-crop[1])*scale)
    keys=[f'P{i}' for i in range(1,11)]
    names=[f'P{i:02d}.jpg' for i in range(1,11)]
    captions=[caption_for(results.get(k,{}),tolerance) for k in keys]
    def drawn():
        for key,im in zip(keys,load_exports(exports,names)):
            draw_lines(im,results.get(key,{}),to_image)
            yield im
    for name,im,caption in zip(names,drawn(),captions):
        if caption:
            draw_caption(im,*caption)
        im.save(out/name,quality=97,subsampling=0,optimize=True)
    grid=build_collage(drawn(),size,tile_width,square,captions)
    grid.save(out/'P1-P10.jpg',quality=95,subsampling=0,optimize=True)
    (out/'clubface_manifest.json').write_text(json.dumps({
        'measurement':'2D image angle against a body reference line, not a true 3D clubface angle',
        'deviation_sign':'positive is open, negative is closed',
        'neutral_tolerance_deg':tolerance,'point_error_px':point_error,'positions':results},indent=2))
    summary=', '.join(f"{k} {results[k]['status']}" for k in keys if k in results)
    print(f'Wrote clubface copies to {out}. {summary}.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('prepare'); p.add_argument('video',type=Path); p.add_argument('work',type=Path)
    p=sub.add_parser('export'); p.add_argument('work',type=Path); p.add_argument('selections',type=Path); p.add_argument('out',type=Path)
    p.add_argument('--crop',type=int,nargs=4); p.add_argument('--scale',type=int,default=3)
    p.add_argument('--grid-tile-width',type=int,default=816); p.add_argument('--square-grid',action='store_true')
    p.add_argument('--clubface',type=Path,metavar='MARKS.json',help='also write a clubface check to a clubface folder; off by default')
    p.add_argument('--neutral-tolerance',type=float,help=f'with --clubface: neutral band in degrees (default {DEFAULT_TOLERANCE:g})')
    p.add_argument('--point-error',type=float,help=f'with --clubface: marking precision in source pixels (default {DEFAULT_POINT_ERROR:g})')
    p=sub.add_parser('zoom'); p.add_argument('work',type=Path); p.add_argument('frame',type=int); p.add_argument('out',type=Path)
    p.add_argument('--box',type=int,nargs=4); p.add_argument('--long-side',type=int,default=1400)
    a=parser.parse_args()
    if a.command=='prepare': prepare(a.video,a.work)
    elif a.command=='export':
        if not a.clubface and (a.neutral_tolerance is not None or a.point_error is not None):
            parser.error('--neutral-tolerance and --point-error need --clubface')
        tolerance=DEFAULT_TOLERANCE if a.neutral_tolerance is None else a.neutral_tolerance
        point_error=DEFAULT_POINT_ERROR if a.point_error is None else a.point_error
        export(a.work,a.selections,a.out,a.crop,a.scale,a.grid_tile_width,a.square_grid,a.clubface,tolerance,point_error)
    else: zoom(a.work,a.frame,a.out,a.box,a.long_side)

if __name__=='__main__': main()
