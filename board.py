import json
from fit import check, number


def panel(source, spec):
    records = {}
    active = False
    for line in source.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():
            continue
        head, raw = line.removesuffix('|').split('||', 1)
        head = json.loads(head)
        kind = head['type']
        if kind == 'DOCHEAD':
            active = json.loads(raw)['docType'] == 'PCB'
        elif active and kind in ('COMPONENT', 'ATTR', 'POLY'):
            key = kind, head['id']
            if raw:
                records[key] = json.loads(raw)
            else:
                records.pop(key, None)
    outline, = [r['path'] for (k, _), r in records.items() if k == 'POLY' and r['layerId'] == 11]
    if outline[2] != 'L' or len(outline) != 11:
        raise ValueError('仅支持单个轴对齐矩形板框')
    coords = outline[:2] + outline[3:]
    points = list(zip(coords[::2], coords[1::2]))
    x0, x1 = sorted(set(coords[::2]))
    y0, y1 = sorted(set(coords[1::2]))
    if points[0] != points[-1] or len(set(points)) != 4 or any(a != c and b != d for (a,b),(c,d) in zip(points,points[1:])):
        raise ValueError('矩形板框不闭合或有斜边')
    width, depth = (x1-x0)*.0254, (y1-y0)*.0254
    refs = {r['value']: r['parentId'] for (k, _), r in records.items() if k == 'ATTR' and r['key'] == 'Designator'}
    ports = []
    margin = spec['margin_mm']
    if not number(margin) or margin < 0:
        raise ValueError('请提供非负单边余量')
    for ref, (z,w,h) in spec['faces'].items():
        part = records['COMPONENT', refs[ref]]
        if part['layerId'] != 1 or part['angle'] != 0 or not y0 <= part['y'] <= y0+200:
            raise ValueError(f'{ref} 不是受支持的前沿顶层零度器件')
        x = (part['x']-x0)*.0254
        a,b = w/2+margin,h/2+margin
        if not (a < x < width-a and 2+b < z < 14-b):
            raise ValueError(f'{ref} 开孔超出前壁')
        for other in ports:
            u,v,d,e = other['opening']
            if abs(x-u) <= a+d/2 and abs(z-v) <= b+e/2:
                raise ValueError('开孔重叠')
        ports.append(dict(ref=ref,face=[x,z,w,h],opening=[x,z,2*a,2*b]))
    if check(ports,margin):
        raise ValueError('余量不足')
    return dict(width=width,depth=depth,ports=ports,margin_mm=margin)
