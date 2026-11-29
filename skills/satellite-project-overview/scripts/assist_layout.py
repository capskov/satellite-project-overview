#!/usr/bin/env python3
"""Optional, deterministic layout helper. Agent supplies geometry, dimensions and policy.
Never moves anchors, silently drops required labels or overwrites inputs.
Dependencies: Python 3.10+, shapely>=2.0.
"""
import argparse, json, math
from dataclasses import dataclass
from pathlib import Path
from functools import lru_cache
from shapely.geometry import Point, LineString, Polygon, box, shape
from shapely.ops import unary_union
from shapely.prepared import prep

@dataclass
class Candidate:
    key: tuple
    label: str
    rect: tuple
    edge: str
    fraction: float
    port: tuple
    anchor: tuple
    angle: float
    length: float
    cost: float
    layout: int
    ink: object
    leader: object
    footprint: object
    def record(self):
        return {k:getattr(self,k) for k in ('label','rect','edge','fraction','port','anchor','angle','length','cost','layout')}

def solve(scene):
    labels=scene['labels']; ids=[l['id'] for l in labels]
    if len(set(ids))!=len(ids): raise ValueError('duplicate label IDs')
    if not labels: raise ValueError('no labels')
    cfg=scene.get('search',{}); bounds=box(*scene['bounds']); gap=float(cfg.get('gap',7)); route_gap=float(cfg.get('route_gap',3)); pen=float(cfg.get('leader_width',1.6)); radius=float(cfg.get('marker_radius',5)); depth=int(cfg.get('chain_depth',3)); budget=int(cfg.get('repair_budget',1800)); cap=int(cfg.get('candidates_per_label',120)); attempts=int(cfg.get('optimize_candidates',16)); passes=int(cfg.get('passes',2));
    if min(gap,route_gap,pen,radius)<0 or depth<0 or budget<1 or cap<1: raise ValueError('invalid search configuration')
    if any(not all(math.isfinite(float(v)) for v in l['anchor']) for l in labels): raise ValueError('nonfinite anchor')
    cluster=cfg.get('joint_cluster',[])
    if not isinstance(cluster,list) or len(set(cluster))!=len(cluster) or any(i not in ids for i in cluster): raise ValueError('joint_cluster must contain unique existing label IDs')
    limit=int(cfg.get('joint_work',1500000))
    if limit<1: raise ValueError('joint_work must be positive')
    joint_report={'requested':cluster,'status':'not_needed' if cluster else 'not_requested','work':0,'budget':limit}
    route_lines=[LineString(r['points']) for r in scene.get('routes',[])]
    routes=[line.buffer(float(r.get('width',6))/2+route_gap) for line,r in zip(route_lines,scene.get('routes',[]))]
    fixed=[shape(g) for g in scene.get('obstacles',[])]
    static=unary_union(routes+fixed); prepared=prep(static); fixed_prepared=prep(unary_union(fixed))
    incident={l['id']:[line.distance(Point(l['anchor']))<=1e-6 for line in route_lines] for l in labels}
    nodes={l['id']:Point(l['anchor']).buffer(float(l.get('radius',radius))+route_gap) for l in labels}
    all_nodes=unary_union(list(nodes.values())); prepared_nodes=prep(all_nodes)
    candidates={}; lookup={}; locked=set(); events=[]
    def make(l,k,edge,f,d,t,layout,rect=None):
        ax,ay=map(float,l['anchor']); v=l['layouts'][layout]; w,h=float(v['width']),float(v['height']);
        if not all(math.isfinite(n) and n>0 for n in [w,h]): raise ValueError('invalid label size')
        if edge not in ('top','right','bottom','left') or not 0<f<1: return None
        horiz=edge in ('top','bottom'); sign=-1 if f<.5 else 1; tang=t*sign
        if rect is None:
            if edge=='bottom': px,py=ax-tang,ay-d; x,y=px-f*w,py-h
            elif edge=='top': px,py=ax-tang,ay+d; x,y=px-f*w,py
            elif edge=='right': px,py=ax-d,ay-tang; x,y=px-w,py-f*h
            else: px,py=ax+d,ay-tang; x,y=px,py-f*h
        else:
            x,y=map(float,rect[:2]); px,py={'top':(x+f*w,y),'bottom':(x+f*w,y+h),'left':(x,y+f*h),'right':(x+w,y+f*h)}[edge]
        dx,dy=ax-px,ay-py; out={'top':-dy,'bottom':dy,'left':-dx,'right':dx}[edge]; tan=dx if horiz else dy; span=w if horiz else h
        if out<=0 or tan*(.5-f)>=0 or min(f,1-f)*span<=float(l.get('corner_clearance',8)): return None
        length=math.hypot(dx,dy); angle=math.degrees(math.acos(max(-1,min(1,tan*(1 if f<.5 else -1)/length))))
        if out<=float(l.get('radius',radius))+route_gap: return None
        shadow=float(l.get('shadow',2)); rectgeom=box(x-shadow,y-shadow,x+w+shadow,y+h+shadow)
        if not bounds.covers(rectgeom.buffer(gap/2)) or prepared.intersects(rectgeom) or prepared_nodes.intersects(rectgeom): return None
        if l.get('pointer','line')=='triangle':
            half=float(l.get('tip_width',12))/2
            if min(f,1-f)*span<=half+float(l.get('corner_clearance',8)): return None
            p1=(px-half,py) if horiz else (px,py-half); p2=(px+half,py) if horiz else (px,py+half)
            lead=Polygon([p1,(ax,ay),p2]).buffer(pen/2)
        else: lead=LineString([(ax,ay),(px,py)]).buffer(pen/2)
        # Exempt only the small neighborhood of the label's own anchor, not any other feature.
        own=Point(ax,ay).buffer(float(l.get('departure_radius',radius+route_gap+5)))
        effective=lead.difference(own)
        if not bounds.covers(lead) or fixed_prepared.intersects(lead) or any((effective if is_own else lead).intersects(r) for r,is_own in zip(routes,incident[l['id']])) or any(lead.intersects(n) for key,n in nodes.items() if key!=l['id']): return None
        pref=l.get('preferred_edges',[]); ew=float(cfg.get('edge_preference_cost',9)); angle_cost=float(cfg.get('angle_cost',.12)); cost=length+angle_cost*abs(angle-float(cfg.get('preferred_angle',125)))+float(v.get('cost',0))+(ew if pref and edge not in pref else 0)
        footprint=rectgeom.buffer(gap/2).union(lead.buffer(gap/2))
        return Candidate((l['id'],k),l['id'],(x,y,w,h),edge,f,(px,py),(ax,ay),angle,length,cost,layout,rectgeom,lead,footprint)
    edges=cfg.get('edges',['top','bottom','left','right']); fractions=cfg.get('fractions',[.18,.32,.68,.82]); distances=cfg.get('distances',[14,22,34,50,70,96,130,175,230]); tangents=cfg.get('tangents',[10,20,35,55,80]);
    for l in labels:
        cs=[]; k=0
        if 'locked' in l:
            p=l['locked']; c=make(l,k,p['edge'],p['fraction'],0,0,p.get('layout',0),p['rect']);
            if c is None: raise ValueError('locked label violates constraints: '+l['id'])
            cs=[c]; locked.add(l['id'])
        else:
            for j in range(len(l['layouts'])):
                for edge in edges:
                    for f in fractions:
                        for d in distances:
                            for t in tangents:
                                c=make(l,k,edge,float(f),float(d),float(t),j); k+=1
                                if c is not None: cs.append(c)
            explicit=[]
            for p in l.get('proposed',[]):
                c=make(l,k,p['edge'],p['fraction'],0,0,p.get('layout',0),p['rect']); k+=1
                if c is not None: explicit.append(c)
            cs.sort(key=lambda c:(c.cost,c.key))
            # Keep diversity rather than letting one side consume the whole candidate budget.
            selected=(explicit+cs[:max(1,cap//3)])[:cap]; seen={c.key for c in selected}
            # Spatially spread candidates retain distant and alternate-side placements.
            cells=set()
            for c in cs:
                x,y,w,h=c.rect; cell=(c.edge,c.layout,round(x/max(16,w*.35)),round(y/max(12,h*.5)))
                if cell in cells: continue
                cells.add(cell)
                if c.key not in seen: selected.append(c); seen.add(c.key)
                if len(selected)>=cap: break
            if len(selected)<cap: selected.extend(c for c in cs if c.key not in seen and len(selected)<cap)
            cs=sorted(selected[:cap],key=lambda c:(c.cost,c.key))
        candidates[l['id']]=cs; lookup.update({c.key:c for c in cs})
    @lru_cache(maxsize=500000)
    def pair(a,b):
        return lookup[a].footprint.intersects(lookup[b].footprint)
    def blockers(c,state):
        return [i for i,q in state.items() if i!=c.label and pair(*sorted([c.key,q.key]))]
    order=sorted(labels,key=lambda l:(l['id'] not in locked, -int(l.get('priority',0)),len(candidates[l['id']]),l['id']))
    state={}
    for l in order:
        i=l['id']; c=next((q for q in candidates[i] if not blockers(q,state)),None)
        if c: state[i]=c
        elif i in locked: raise ValueError('locked labels conflict: '+i)
    before=dict(state)
    # Search a small ejection chain with reversible state. Never evict a lock or permanently lose a placed label.
    def repair(i,state,forced=None):
        work=[0]; root=dict(state); root.pop(i,None)
        def insert(target,s,trail,remaining,chosen=None):
            if target in trail: return
            for c in ([chosen] if chosen is not None else candidates[target]):
                work[0]+=1
                if work[0]>budget: return
                bs=blockers(c,s)
                if any(b in locked or b in trail for b in bs) or len(bs)>remaining: continue
                trial={j:q for j,q in s.items() if j not in bs}; trial[target]=c
                seq=sorted(bs,key=lambda b:(len(candidates[b]),b)); rem=remaining-len(bs)
                # Backtrack across sibling relocations as well as ancestor candidates.
                def rehome(k,st,protected,left):
                    if k==len(seq):
                        yield st,left; return
                    b=seq[k]
                    for ns,nleft in insert(b,st,protected,left):
                        yield from rehome(k+1,ns,protected|{b},nleft)
                        if work[0]>budget:return
                yield from rehome(0,trial,trail|{target},rem)
                if work[0]>budget:return
        result=next(insert(i,root,set(),depth,forced),None)
        return (result[0] if result else None),work[0]
    def metrics(s):
        values=list(s.values()); missing=[i for i in ids if i not in s]; collisions=sum(pair(*sorted([a.key,b.key])) for n,a in enumerate(values) for b in values[n+1:]);
        return {'placed':len(s),'unplaced':missing,'conflict_pairs':collisions,'total_leader_length':round(sum(c.length for c in values),2),'mean_leader_length':round(sum(c.length for c in values)/max(1,len(values)),2),'max_leader_length':round(max((c.length for c in values),default=0),2),'min_angle':round(min((c.angle for c in values),default=0),2),'max_angle':round(max((c.angle for c in values),default=0),2),'cost':round(sum(c.cost for c in values),3)}
    def accept(i,old,new,work,kind):
        changed=[j for j in ids if (old.get(j).key if j in old else None)!=(new.get(j).key if j in new else None)]
        events.append({'target':i,'kind':kind,'changed':changed,'work':work,'before_cost':metrics(old)['cost'],'after_cost':metrics(new)['cost'],'before':[old[j].record() for j in changed if j in old],'after':[new[j].record() for j in changed if j in new]})
    for l in order:
        i=l['id']
        if i not in state:
            trial,work=repair(i,state)
            if trial is not None and len(trial)>len(state): accept(i,state,trial,work,'recover'); state=trial
    for _ in range(passes):
        changed=False
        for i in sorted(state,key=lambda j:(-state[j].cost,j)):
            if i in locked: continue
            current=state[i]; baseline=sum(c.cost for c in state.values()); best=None; bestcost=baseline; bestwork=0
            for q in [c for c in candidates[i] if c.cost<current.cost-1e-6][:attempts]:
                trial,work=repair(i,state,q)
                if trial is None or set(trial)!=set(state): continue
                total=sum(c.cost for c in trial.values())
                if total<bestcost-1e-6: best=trial;bestcost=total;bestwork=work
            if best is not None: accept(i,state,best,bestwork,'improve'); state=best;changed=True
        # A repair may become feasible after a neighboring cluster was improved.
        for l in order:
            i=l['id']
            if i not in state:
                trial,work=repair(i,state)
                if trial is not None and len(trial)>len(state): accept(i,state,trial,work,'recover');state=trial;changed=True
        if not changed: break
    # Optional Agent-selected cluster: simultaneous constrained search, not a full-map reset.
    if cluster and any(i not in state for i in cluster):
        movable=set(cluster)-locked
        fixed_state={i:c for i,c in state.items() if i not in movable}
        domains={i:[c for c in candidates[i] if not blockers(c,fixed_state)] for i in sorted(movable)}
        work=[0]
        def joint(dom, chosen):
            if not dom:return chosen
            if work[0]>=limit:return None
            i=min(dom,key=lambda j:(len(dom[j]),j not in state,j))
            for c in dom[i]:
                if work[0]>=limit:return None
                work[0]+=1
                nxt={}; failed=False
                for j,vals in dom.items():
                    if j==i:continue
                    avail=[]
                    for q in vals:
                        if work[0]>=limit:return None
                        work[0]+=1
                        if not pair(*sorted((c.key,q.key))):avail.append(q)
                    if not avail:failed=True;break
                    nxt[j]=avail
                if not failed:
                    result=joint(nxt,{**chosen,i:c})
                    if result is not None:return result
            return None
        trial=joint(domains,dict(fixed_state))
        joint_report.update(work=work[0],status='budget_exhausted' if trial is None and work[0]>=limit else 'no_candidate_solution' if trial is None else 'recovered')
        if trial is not None and len(trial)>len(state):
            accept(next(i for i in cluster if i not in state),state,trial,work[0],'joint_cluster_recover');state=trial
    initial=metrics(before); final=metrics(state)
    if final['conflict_pairs'] or any(state[i].key!=before[i].key for i in locked): raise RuntimeError('invariant violation')
    return {'schema':'spo-layout-assist/0.2','status':'complete' if not final['unplaced'] else 'needs_agent_review','initial':initial,'final':final,'initial_layout':[before[i].record() for i in ids if i in before],'layout':[state[i].record() for i in ids if i in state],'events':events,'joint_search':joint_report,'candidate_counts':{i:len(candidates[i]) for i in ids},'limitations':['Candidate search is bounded, not a proof of infeasibility.','Agent supplies obstacles, actual text dimensions and final visual review.','All unplaced labels are reported; never silently removed.']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('scene');p.add_argument('output');a=p.parse_args();
    if Path(a.scene).resolve()==Path(a.output).resolve():p.error('output must differ from input')
    s=json.loads(Path(a.scene).read_text(encoding='utf-8'));r=solve(s);Path(a.output).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'status':r['status'],'initial':r['initial'],'final':r['final'],'chain_events':sum(len(e['changed'])>1 for e in r['events'])},ensure_ascii=False))
if __name__=='__main__': main()
