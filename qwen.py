import argparse
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen
from fit import number


def parse(text, provider='qwen'):
    if provider == 'minimax':
        text = re.sub(r'^\s*<think>.*?</think>', '', text, flags=re.S).strip()
        text = text.removeprefix('```json').removesuffix('```').strip()
    obj = json.loads(text)
    if not isinstance(obj, dict) or set(obj) != {'margin_mm', 'faces'}:
        raise ValueError('需要余量及接口列表')
    faces, m = obj['faces'], obj['margin_mm']
    if not number(m) or m < 0 or not isinstance(faces, dict) or not faces:
        raise ValueError('余量或位号缺失')
    for ref, dims in faces.items():
        if not re.fullmatch('[A-Z]+[0-9]+', ref) or not isinstance(dims, list) or len(dims) != 3 or not all(number(v) and v > 0 for v in dims):
            raise ValueError('需要位号、中心高度、宽、高，单位毫米')
    return {provider: obj}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='通过 MiniMax 或千问生成待核对的开孔配置')
    parser.add_argument('--provider', choices=['minimax','qwen'], default='minimax')
    parser.add_argument('description')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.provider == 'minimax':
        env, model, base = 'MINIMAX_API_KEY', 'MiniMax-M4', 'https://api.minimax.cn/v1'
    else:
        env, model, base = 'DASHSCOPE_API_KEY', 'qwen-plus', 'https://dashscope.aliyuncs.com/compatible-mode/v1'
    key = os.getenv(env)
    if not key:
        parser.error('未设置 '+env)
    if args.output.exists():
        parser.error('输出已存在')
    prompt = '只从用户输入提取明确提供的毫米参数，返回 JSON 对象：margin_mm 是单边余量，faces 是位号到 [中心距壳底高度,宽,高] 数组的映射。缺失、矛盾或单位不明返回空对象，禁止推测。'
    payload = dict(model=model, messages=[{'role':'system','content':prompt},{'role':'user','content':args.description}])
    if args.provider == 'qwen':
        payload.update(temperature=0, response_format={'type':'json_object'})
    req = Request(base+'/chat/completions', json.dumps(payload).encode(), {'Content-Type':'application/json','Authorization':'Bearer '+key})
    with urlopen(req, timeout=60) as response:
        reply = json.load(response)
    if not reply.get('choices'):
        parser.error(f"{model} 请求失败，状态码：{reply.get('base_resp', {}).get('status_code')}")
    print('模型：', reply.get('model',model), '请求编号：', reply.get('id'))
    result = parse(reply['choices'][0]['message']['content'], args.provider)
    with args.output.open('x', encoding='utf8') as out:
        json.dump(result, out, indent=2)
    print('请逐项核对模型输出再生成底壳：', result)
