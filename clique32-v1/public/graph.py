"""Small, dependency-free reader for the published graph format."""
import json
from pathlib import Path

def load_graph(directory=None):
    base = Path(directory) if directory else Path(__file__).resolve().parent
    meta = json.loads((base / 'instance.json').read_text())
    data = (base / meta['graph_file']).read_bytes()
    n, stride = meta['n'], meta['row_bytes']
    if len(data) != n * stride:
        raise ValueError('incorrect graph length')
    rows = [int.from_bytes(data[i*stride:(i+1)*stride], 'little') for i in range(n)]
    return meta, rows

def is_clique(vertices, rows):
    vertices = list(vertices)
    if len(vertices) != len(set(vertices)):
        return False
    if any(type(v) is not int or not 0 <= v < len(rows) for v in vertices):
        return False
    return all((rows[u] >> v) & 1 for j,u in enumerate(vertices) for v in vertices[j+1:])
