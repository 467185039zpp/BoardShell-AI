import json
import sys
from pathlib import Path
import bpy
import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from board import panel

source, config, target = map(Path, sys.argv[sys.argv.index('--')+1:])
if bpy.data.filepath:
    raise ValueError('请用空白后台会话运行')
target.mkdir(exist_ok=True, parents=True)


def box(name, size, center):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def cut(base, tool):
    mod = base.modifiers.new('开孔', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = tool
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool, do_unlink=True)


for name, spec in json.loads(config.read_text(encoding='utf-8-sig')).items():
    if not name.isidentifier():
        raise ValueError('案例名无效')
    data = panel(source, spec)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    units = bpy.context.scene.unit_settings
    units.system = 'METRIC'
    units.scale_length = .001
    units.length_unit = 'MILLIMETERS'
    w, d = data['width']+1, data['depth']+1
    body = box('前壁开孔底壳', (w+4,d+4,14), (w/2,d/2,7))
    cut(body, box('内腔',(w,d,14),(w/2,d/2,9)))
    volume = (w+4)*(d+4)*14-w*d*12
    for port in data['ports']:
        x,z,a,b = port['opening']
        cut(body,box(port['ref'],(a,4,b),(x+.5,-1,z)))
        volume -= 2*a*b
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    if not all(e.is_manifold for e in mesh.edges) or abs(mesh.calc_volume()-volume) > .05:
        raise ValueError('网格不闭合或切除体积异常')
    mesh.free()
    bpy.ops.wm.stl_export(filepath=str(target/(name+'.stl')))
    bpy.ops.wm.save_as_mainfile(filepath=str(target/(name+'.blend')))
    (target/(name+'.json')).write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(name, '闭合网格，开孔数', len(data['ports']))
