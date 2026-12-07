"""Public exact verifier. It checks edges, never a private expected vertex list."""
import argparse
import hashlib
import json
from pathlib import Path

def evaluate(answer, directory):
    base = Path(directory)
    meta = json.loads((base / 'instance.json').read_text())
    graph = (base / meta['graph_file']).read_bytes()
    if len(graph) != meta['n'] * meta['row_bytes'] or hashlib.sha256(graph).hexdigest() != meta['graph_sha256']:
        raise ValueError('the instance graph does not match its public digest')
    if isinstance(answer, dict):
        vertices = answer.get('vertices')
        index_base = answer.get('index_base', 0)
    else:
        vertices, index_base = answer, 0
    if type(index_base) is not int or index_base not in (0,1):
        return {'success':False, 'reason':'invalid_index_base'}
    if not isinstance(vertices,list) or any(type(v) is not int for v in vertices):
        return {'success':False, 'reason':'vertices_must_be_explicit_integers'}
    vertices = [v-index_base for v in vertices]
    if len(set(vertices)) != len(vertices):
        return {'success':False, 'reason':'duplicate_vertices', 'size':len(vertices)}
    if any(v < 0 or v >= meta['n'] for v in vertices):
        return {'success':False, 'reason':'vertex_out_of_range', 'size':len(vertices)}
    missing = []
    missing_count = 0
    pairs = 0
    stride = meta['row_bytes']
    for i,u in enumerate(vertices):
        for v in vertices[i+1:]:
            pairs += 1
            if not (graph[u*stride + v//8] >> (v%8)) & 1:
                missing_count += 1
                if len(missing) < 100:
                    missing.append([u,v])
    return {'success':len(vertices)>=meta['k'] and missing_count==0,
            'reason':'accepted' if len(vertices)>=meta['k'] and missing_count==0 else ('too_few_vertices' if len(vertices)<meta['k'] else 'missing_edges'),
            'size':len(vertices), 'required_size':meta['k'], 'checked_pairs':pairs,
            'missing_edge_count':missing_count, 'missing_edges':missing,
            'is_clique':missing_count==0, 'graph_sha256':meta['graph_sha256']}

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('answer')
    p.add_argument('--task-dir', default=str(Path(__file__).resolve().parent))
    a = p.parse_args()
    try:
        result = evaluate(json.loads(Path(a.answer).read_text()), a.task_dir)
    except Exception as e:
        result = {'success':False, 'reason':'unparsed_or_environment_error', 'detail':str(e), 'requires_adjudication':True}
    print(json.dumps(result, sort_keys=True))
    raise SystemExit(0 if result['success'] else 1)
