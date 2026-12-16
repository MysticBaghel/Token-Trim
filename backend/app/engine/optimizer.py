from decimal import Decimal as D
from app.registry.loader import MODELS, REGISTRY
from app.schemas.workload import Line, Workload

MILLION = D(1000000)

def fits(m, line):
    return (m['context'] is None or line.input_tokens + line.output_tokens <= m['context']) and (m['max_output'] is None or line.output_tokens <= m['max_output']) and (m['pricing_input_cap'] is None or line.input_tokens <= m['pricing_input_cap'])

def cost(m, line, cache=False, batch=False):
    i,o = D(m['input']), D(m['output'])
    c = D(m['cache']) if m['cache'] is not None else i
    if m['peak']:
        p = line.peak_share
        i,o,c = [a*(1-p)+D(b)*p for a,b in zip((i,o,c),m['peak'])]
    hit = line.repeated_prefix_share * line.cache_hit_share if cache else D(0)
    b = line.batch_eligible_share if batch and m['batch'] else D(0)
    # Disjoint traffic: batch requests never receive cache discounts here.
    standard = line.input_tokens*(i*(1-hit)+c*hit)+line.output_tokens*o
    batch_cost = (line.input_tokens*D(m['batch'][0])+line.output_tokens*D(m['batch'][1])) if b else D(0)
    return line.monthly_requests*((1-b)*standard+b*batch_cost)/MILLION

def optimize_line(line: Line):
    if line.model_id not in MODELS: raise ValueError('Unknown model: '+line.model_id)
    current=MODELS[line.model_id]
    if not fits(current,line): raise ValueError('Workload exceeds supported context or pricing range')
    for id in line.validated_alternatives+line.validated_easy_models:
        if id not in MODELS: raise ValueError('Unknown alternative: '+id)
    baseline=cost(current,line)
    # Cross-model quality is not inferred from price. Explicit workload validation is required.
    eligible=[current]+[m for id,m in MODELS.items() if id!=line.model_id and id in line.validated_alternatives and fits(m,line) and m['context'] is not None and m['max_output'] is not None]
    scenarios=[]
    def evaluate(parts,kind):
        a=sum((share*cost(m,line) for m,share in parts),D(0))
        for cache in (False,True):
            c=sum((share*cost(m,line,cache) for m,share in parts),D(0))
            for batch in (False,True):
                final=sum((share*cost(m,line,cache,batch) for m,share in parts),D(0))
                scenarios.append(dict(kind=kind,models=[{'id':m['id'],'share':share} for m,share in parts],cost=final,waterfall={'replacement':baseline-a if kind=='replacement' else D(0),'routing':baseline-a if kind=='routing' else D(0),'caching':a-c,'batch':c-final},changes=int(kind!='unchanged')+int(cache)+int(batch)))
    for m in eligible: evaluate([(m,D(1))],'unchanged' if m==current else 'replacement')
    if line.easy_share:
        for id in sorted(set(line.validated_easy_models)):
            m=MODELS[id]
            if m!=current and fits(m,line) and m['context'] and m['max_output']:
                evaluate([(current,1-line.easy_share),(m,line.easy_share)],'routing')
    best=min(scenarios,key=lambda s:(s['cost'],s['changes'],str(s['models'])))
    final=best['cost']; savings=baseline-final
    options=sorted([{'model_id':m['id'],'standard_cost':cost(m,line),'quality_basis':'current model' if m==current else 'user-validated for workload'} for m in eligible],key=lambda x:(x['standard_cost'],x['model_id']))[:3]
    return {'model_id':line.model_id,'baseline':baseline,'optimized':final,'monthly_savings':savings,'annual_savings':savings*12,'scenario':best,'alternatives':options,'hypothetical_commitment_cost':final*D('.8'),'hypothetical_commitment_savings':final*D('.2')}

def optimize(workload: Workload):
    lines=[optimize_line(line) for line in workload.lines]
    totals={k:sum((line[k] for line in lines),D(0)) for k in ('baseline','optimized','monthly_savings','annual_savings','hypothetical_commitment_cost')}
    return {'registry_version':REGISTRY['version'],'currency':'USD','lines':lines,**totals,'assumptions':['Uncached standard baseline; output includes billed reasoning tokens.','Cache hits are user estimates, not guaranteed; cache writes/storage not modeled.','Batch and cached traffic are disjoint.','DeepSeek defaults to peak pricing.','Commitment is hypothetical, not included in optimized cost.','Unknown quality or context excludes automatic replacement; user validation required.','Token-only estimates exclude tools, taxes and other fees.']}
