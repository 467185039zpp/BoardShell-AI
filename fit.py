import argparse
import json
import math
from pathlib import Path


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def check(ports, margin):
    if not isinstance(ports, list) or not ports:
        raise ValueError('ports 应为非空列表')
    if margin is not None and (not number(margin) or margin < 0):
        raise ValueError('单边余量应为非负毫米数')
    issues = []
    for port in ports:
        ref, face, opening = port['ref'], port['face'], port['opening']
        for rect in (opening, face):
            if rect is None:
                continue
            if not isinstance(rect, list) or len(rect) != 4 or not all(map(number, rect)) or min(rect[2:]) <= 0:
                raise ValueError(f'{ref} 需要矩形中心坐标和正的宽、高')
        missing = [k for k, v in [('face', face), ('opening', opening), ('margin_mm', margin)] if v is None]
        if missing:
            issues.append(dict(ref=ref, status='未验证', missing=missing))
            continue
        # 两侧中较小的净空等于半尺寸差减去中心偏移量。
        gap = [(opening[i+2] - face[i+2]) / 2 - abs(opening[i] - face[i]) for i in (0, 1)]
        if min(gap) < margin - 1e-9:
            suggested = face[:2] + [max(opening[i], face[i] + 2 * margin) for i in (2, 3)]
            issues.append(dict(ref=ref, status='开孔余量不足', shortfall_mm=[max(0, margin-g) for g in gap], suggested_opening=suggested))
    return issues


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='同一平面内的矩形接口开孔检查，单位 mm')
    parser.add_argument('panel', type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.panel.read_text(encoding='utf-8-sig'))
        issues = check(data['ports'], data.get('margin_mm'))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))
    print(json.dumps({'checked': len(data['ports']), 'issues': issues}, ensure_ascii=False, indent=2))
    raise SystemExit(int(bool(issues)))
