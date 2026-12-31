"""Offline smoke comparison on invented phrase probes. No live profile access."""
from pathlib import Path
import json
import math
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from engine import assess, catalog
from evidence import encode, norm
from prepare_model import REV

# Each tuple is a manually chosen job, phrase → intended canonical ID.
PROBES = [
('Software Developer', [('Coding','Programming'),('DSA','Data structures'),('Git','Git')]),
('Frontend Developer',[('ReactJS','React'),('JS','JavaScript'),('CSS3','CSS')]),
('Backend Developer',[('Python','Python'),('SQL','SQL'),('HTTP','HTTP')]),
('Full-Stack Developer',[('React.js','React'),('JavaScript','JavaScript'),('MongoDB','MongoDB')]),
('Data Analyst',[('Power BI','Power BI'),('data visualisation','Data visualization'),('SQL','SQL')]),
('Data Scientist',[('Pandas','Pandas'),('statistics','Statistics'),('cleaning data','Data cleaning')]),
('Machine Learning Engineer',[('machine learning models','Machine Learning'),('NumPy','NumPy'),('MLOps','MLOps')]),
('Artificial Intelligence Engineer',[('deep neural learning','Deep Learning'),('PyTorch','PyTorch'),('NLP','NLP')]),
('Cybersecurity Analyst',[('incident response','Incident response'),('analyzing logs','Log analysis'),('networking','Networking')]),
('Cloud Engineer',[('cloud computing','Cloud computing'),('Kubernetes','Kubernetes'),('Linux','Linux')])
]


def evaluate():
    skills = catalog()['skills']
    keys = list(skills)
    alias = {norm(a):k for k,v in skills.items() for a in [k,*v['aliases']]}
    pairs = [p for _,group in PROBES for p in group]
    phrases = [p[0] for p in pairs]
    tf = TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5)).fit(keys)
    lexical = (tf.transform(phrases) @ tf.transform(keys).T).toarray()
    semantic = encode(phrases) @ encode(keys).T
    output = {'model':REV, 'threshold':0.65, 'fixtures':'10 synthetic skill lists, 30 mentions, one intended role per list. No human validation or held-out claims.'}
    def nearest(row):
        return keys[row.argmax()] if row.max() >= .65 else None
    for method in ['M0','M1','M2','M3','M4','M4-no-semantic','M4-flat','M4-equal']:
        hits, offered, dcg, edges, satisfied, covered, needed, top = [0]*8
        for i,(target,group) in enumerate(PROBES):
            predicted = set()
            for j,(phrase,truth) in enumerate(group):
                idx = 3*i+j
                if method == 'M0':
                    label = next((k for k in keys if norm(phrase)==norm(k)),None)
                elif method == 'M1':
                    label = nearest(lexical[idx])
                elif method in ('M2','M3'):
                    label = nearest(semantic[idx])
                elif method == 'M4-no-semantic':
                    label = alias.get(norm(phrase))
                else:
                    label = alias.get(norm(phrase),nearest(semantic[idx]))
                hits += label == truth
                offered += label is not None
                if label:
                    predicted.add(label)
            rows = assess({'skills':list(predicted)})
            if method in ('M0','M1','M2','M4-equal'):
                rows.sort(key=lambda x:(-len(x['matched'])/len(x['weights']), x['id']))
            rank = [r['name'] for r in rows].index(target)+1
            if rank<=5:
                top+=1
                dcg+=1/math.log2(rank+1)
            row = rows[rank-1]
            plan = row['plan'] if method.startswith('M4') and method!='M4-flat' else [k for k in row['weights'] if k not in predicted]
            gold = set(row['weights']) - {truth for _,truth in group}
            covered += len(gold.intersection(plan))
            needed += len(gold)
            for skill in row['plan']:
                for dependency in skills[skill]['requires']:
                    edges += 1
                    satisfied += skill in plan and (dependency in predicted or dependency in plan and plan.index(dependency)<plan.index(skill))
        output[method] = {'link_precision':hits/offered if offered else None,'link_recall':hits/len(pairs),
                         'link_f1':2*hits/(offered+len(pairs)), 'P@5':top/50,'R@5':top/10,
                         'NDCG@5':dcg/10,'gap_coverage':covered/needed,'edge_consistency':satisfied/edges}
    return output


if __name__ == '__main__':
    print(json.dumps(evaluate(),indent=2))
