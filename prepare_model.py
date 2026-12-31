"""Fetch only the official pinned MiniLM assets. Never accepts user documents."""
from pathlib import Path
import hashlib
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent / 'models'
REV = '1110a243fdf4706b3f48f1d95db1a4f5529b4d41'
FILES = {
    'onnx/model.onnx': '6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452',
    'tokenizer.json': 'be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037'
}


def valid(path, expected):
    if not path.is_file():
        return False
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest() == expected


def prepare():
    ROOT.mkdir(exist_ok=True)
    for name, digest in FILES.items():
        dst = ROOT / Path(name).name
        if valid(dst, digest):
            continue
        url = f'https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/resolve/{REV}/{name}'
        print('Fetching', name)
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            partial = Path(tmp) / dst.name
            with urllib.request.urlopen(url, timeout=120) as source, partial.open('wb') as f:
                while chunk := source.read(1024 * 1024):
                    f.write(chunk)
            if not valid(partial, digest):
                raise RuntimeError('Model checksum mismatch. Retry on a trusted network.')
            partial.replace(dst)
    print('MiniLM assets verified.')


if __name__ == '__main__':
    prepare()
