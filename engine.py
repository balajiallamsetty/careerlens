"""CareerLens v1. Original educational rubric, not labour-market statistics."""
import csv
from pathlib import Path
from graphlib import TopologicalSorter

ROOT = Path(__file__).parent
TIERS = {3:'essential', 2:'recommended', 1:'optional'}

def _rows(file):
    with (ROOT / file).open(encoding='utf8', newline='') as f:
        yield from csv.DictReader(f, delimiter='|')

def _list(text):
    return text.split(';') if text else []

def _load():
    skills, roles, aliases = {}, {}, {}
    for row in _rows('skills.csv'):
        name = row['name']
        requires = _list(row['requires'])
        stage = int(row['stage'])
        low = int(row['hours'])
        if (name in skills or not name or stage not in (1,2,3) or low < 1
                or not row['url'].startswith('https://') or not row['project'].strip()):
            raise ValueError(f'Invalid learning data for {name}')
        for alias in [name, *_list(row['aliases'])]:
            if aliases.setdefault(alias.casefold(), name) != name:
                raise ValueError(f'Ambiguous alias {alias}')
        skills[name] = dict(kind=row['kind'], stage=stage, low=low, high=low+max(2,low//2),
                            requires=requires, aliases=_list(row['aliases']),
                            url=row['url'], project=row['project'])
    graph = {k:set(v['requires']) for k,v in skills.items()}
    for k in TopologicalSorter(graph).static_order():
        if k not in skills:
            raise ValueError(f'Unknown prerequisite {k}')
        skills[k]['stage'] = max([skills[k]['stage']] + [skills[x]['stage'] for x in graph[k]])
    for row in _rows('roles.csv'):
        weights = {}
        for w, tier in TIERS.items():
            for key in _list(row[tier]):
                if key not in skills or key in weights:
                    raise ValueError(f'Invalid requirement {key}')
                weights[key] = w
        if len(weights) < 6 or 3 not in weights.values() or row['name'] in roles:
            raise ValueError(f"Invalid role {row['name']}")
        roles[row['name']] = dict(description=row['description'], weights=weights,
                                  subjects=_list(row['subjects']), interests=_list(row['interests']))
    if len(roles) != 10:
        raise ValueError('Expected ten careers')
    return skills, roles

SKILLS, ROLES = _load()

def catalog():
    def tags(key):
        return sorted({t for row in ROLES.values() for t in row[key]})
    return dict(skills=SKILLS, roles=list(ROLES), subjects=tags('subjects'), interests=tags('interests'))

def _expand(weights, known):
    """Propagate highest dependent weight to each unmet ancestor."""
    priority = {}
    def visit(skill, weight):
        if skill in known or priority.get(skill,0) >= weight:
            return
        priority[skill] = weight
        for parent in SKILLS[skill]['requires']:
            visit(parent, weight)
    for skill,weight in weights.items():
        visit(skill,weight)
    return priority

def _order(priority):
    remain = set(priority)
    while remain:
        ready = (s for s in remain if remain.isdisjoint(SKILLS[s]['requires']))
        current = min(ready,key=lambda s:(SKILLS[s]['stage'], -priority[s], s))
        yield current
        remain.remove(current)

def assess(profile):
    known = set(profile.get('skills',[])) | set(profile.get('done',[]))
    results = []
    for idx,(name,role) in enumerate(ROLES.items(),1):
        weights = role['weights']
        matched = [s for s in weights if s in known]
        earned = sum(weights[s] for s in matched)
        total = sum(weights.values())
        readiness = earned*100/total
        def alignment(key):
            tags = set(profile.get(key,[]))
            return 100*len(tags.intersection(role[key]))/len(tags) if tags else None
        interest, education = alignment('interests'), alignment('subjects')
        scale = 75 + 15*(interest is not None) + 10*(education is not None)
        fit = (75*readiness + 15*(interest or 0) + 10*(education or 0))/scale
        full = set(_expand(weights,set()))
        pending = _expand(weights,known)
        plan = list(_order(pending))
        waived = sorted(full - known - set(plan))
        gaps = {tier:[s for s,v in weights.items() if v==w and s not in known] for w,tier in TIERS.items()}
        results.append(dict(**role, name=name, id=f'R{idx:02}', readiness=readiness, compatibility=fit,
                            matched=matched, interest=interest, education=education, gaps=gaps, plan=plan,
                            progress=100*(len(full)-len(plan))/len(full), waived=waived,
                            covered=sorted(full & known), totalSteps=len(full), earned=earned, total=total))
    return sorted(results,key=lambda r:(-r['compatibility'],-r['readiness'],r['id']))
