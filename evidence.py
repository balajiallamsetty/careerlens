"""Local-only evidence review. Suggestions never write confirmed skills."""
import io
import re
import unicodedata
import zipfile
from functools import lru_cache
from pathlib import Path
import numpy as np
import pymupdf
from docx import Document
from prepare_model import ROOT, FILES, valid


def _read(blob, suffix):
    if suffix == '.pdf' and blob.startswith(b'%PDF-'):
        with pymupdf.open(stream=blob, filetype='pdf') as pdf:
            if pdf.needs_pass or pdf.is_encrypted or not 1 <= len(pdf) <= 10:
                raise ValueError('Choose an unencrypted PDF of up to 10 pages.')
            return '\n'.join(page.get_text(sort=True) for page in pdf)
    if suffix != '.docx' or not blob.startswith(b'PK'):
        raise ValueError('Choose a PDF or DOCX document.')
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        names = set(z.namelist())
        items = z.infolist()
        if not {'[Content_Types].xml', 'word/document.xml'} <= names:
            raise ValueError('Invalid DOCX package.')
        if len(items) > 500 or len(names) != len(items) or sum(i.file_size for i in items) > 25*1024**2:
            raise ValueError('Oversized or duplicate entries.')
        for item in items:
            name = item.filename.lower()
            if ('..' in name.split('/') or name.startswith('/') or ':' in name or '\\' in name
                    or 'vbaproject' in name or item.flag_bits & 1):
                raise ValueError('Unsafe package.')
            if name.endswith(('.xml', '.rels')):
                xml = z.read(item).lower()
                if any(key in xml for key in (b'<!doctype', b'<!entity', b'macroenabled')):
                    raise ValueError('Unsupported document type.')
    doc = Document(io.BytesIO(blob))
    paras = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            paras.append(': '.join(cell.text for cell in row.cells))
    return '\n'.join(paras)


def extract(blob, suffix):
    if not 0 < len(blob) <= 5*1024**2:
        raise ValueError('Choose a nonempty file up to 5 MiB.')
    try:
        text = _read(blob, suffix.lower()).strip()
    except Exception:
        raise ValueError('Use a readable, unencrypted PDF (≤10 pages) or standard DOCX.') from None
    if not 0 < len(text) <= 30000:
        raise ValueError('Use 1–30,000 characters of selectable text or enter your details manually.')
    fields = {'education': [], 'certifications': [], 'projects': [], 'experience': []}
    aliases = {'qualifications':'education', 'academic qualifications':'education',
               'certificates':'certifications', 'certification':'certifications',
               'academic projects':'projects', 'project':'projects', 'work history':'experience',
               'work experience':'experience', 'professional experience':'experience'}
    headings = [*fields, *aliases, 'skills', 'technical skills', 'summary', 'awards', 'interests', 'languages']
    current = ''
    for line in text.splitlines():
        line = line.strip()
        heading = re.match(r'^('+'|'.join(headings)+r')(?:\s*[:–-]\s*|$)', line, re.I)
        if heading:
            name = heading[1].lower()
            current = aliases.get(name, name)
            line = line[heading.end():].strip()
        if line and current in fields:
            fields[current].append(line)
    return dict(text=text, **{k:'\n'.join(v) for k,v in fields.items()})


@lru_cache(maxsize=1)
def encoder():
    import onnxruntime as ort
    from tokenizers import Tokenizer
    if not all(valid(ROOT / Path(k).name, v) for k, v in FILES.items()):
        raise FileNotFoundError('Run python prepare_model.py')
    tokenizer = Tokenizer.from_file(str(ROOT / 'tokenizer.json'))
    tokenizer.enable_truncation(max_length=256)
    tokenizer.enable_padding()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    return tokenizer, ort.InferenceSession(str(ROOT/'model.onnx'), opts, providers=['CPUExecutionProvider'])


def encode(texts):
    tok, session = encoder()
    vectors = []
    for offset in range(0,len(texts),16):
        batch = tok.encode_batch(texts[offset:offset+16])
        data = {key: np.asarray([getattr(x, attr) for x in batch], dtype=np.int64)
                for key, attr in [('input_ids','ids'),('attention_mask','attention_mask'),('token_type_ids','type_ids')]}
        output = session.run(None, data)[0]
        pooled = (output * data['attention_mask'][:,:,None]).sum(1)
        vectors.extend(pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-10))
    return np.asarray(vectors)


@lru_cache(maxsize=1)
def public_index(labels):
    return encode(list(labels))


def norm(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def suggest(text):
    from engine import catalog
    skills = catalog()['skills']
    aliases = {norm(a): k for k,v in skills.items() for a in [k,*v['aliases']]}
    pattern = re.compile(r'(?<![\w+#])(?:'+'|'.join(map(re.escape, sorted(aliases,key=len,reverse=True)))+r')(?![\w+#])')
    exact, candidates = [], {}
    for raw in text.splitlines():
        if '@' in raw or '://' in raw:
            continue
        line = norm(raw)
        if not re.search(r'\b(?:no|not|never|studying|(?<!machine )(?<!deep )learning|want|aspiring|without)\b',line):
            exact.extend(aliases[m[0]] for m in pattern.finditer(line))
        for item in re.split(r'[,|;:•]',line):
            words = re.findall(r'[\w.+#-]+',item)
            for length in range(min(len(words),4),0,-1):
                for i in range(len(words)-length+1):
                    phrase = ' '.join(words[i:i+length])
                    if phrase not in aliases and len(phrase)>2 and not phrase.isnumeric():
                        candidates[phrase] = None
    result = dict(exact=list(dict.fromkeys(exact)), suggestions=[], mode='Aliases only', truncated=len(candidates)>100)
    try:
        labels = tuple(skills)
        index = public_index(labels)
        phrases = list(candidates)[:100]
        scores = encode(phrases) @ index.T if phrases else []
    except (ImportError, OSError, RuntimeError, ValueError):
        return result
    result['mode'] = 'MiniLM + aliases'
    best = {}
    for phrase, row in zip(phrases, scores):
        for i in np.argsort(-row, kind='stable')[:3]:
            key = labels[i]
            if row[i] >= .65 and key not in exact and row[i] > best.get(key,{}).get('score',0):
                best[key] = dict(phrase=phrase, skill=key, score=round(float(row[i]),4))
    result['suggestions'] = sorted(best.values(),key=lambda v:-v['score'])
    return result
