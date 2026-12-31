import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import re
from .models import Archive

def coverage_chart(archive: Archive):
    rows = [{'Project':p.name,'Documented':sum(e.project_id==p.id and e.status=='documented' for e in archive.evidence),'Pending':sum(e.project_id==p.id and e.status=='pending' for e in archive.evidence)} for p in archive.projects]
    frame = pd.DataFrame(rows).melt(id_vars='Project',var_name='Evidence status',value_name='Records')
    fig=px.bar(frame,y='Project',x='Records',color='Evidence status',orientation='h',barmode='stack',color_discrete_map={'Documented':'#54D6C7','Pending':'#7187A1'},template='plotly_dark')
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',height=290,margin=dict(l=0,r=8,t=10,b=10),legend=dict(orientation='h',y=-.25),yaxis_title=None)
    fig.update_xaxes(dtick=1)
    return fig


def archive_counts(a: Archive):
    return {'projects':len(a.projects),'documented':sum(e.status=='documented' for e in a.evidence),'pending':sum(e.status=='pending' for e in a.evidence),'milestones':len(a.milestones)}


def featured_metrics(a: Archive):
    by_id={e.id:e for e in a.evidence if e.status=='documented' and e.metric is not None}
    return [by_id[i] for i in ('GBLR-001','LF-004','WTD-005') if i in by_id]


def leadflow_splits(a: Archive):
    records={e.id:e for e in a.evidence if e.status=='documented'}
    rows=[]
    for eid,label,pattern in [('LF-003','September CRM-AI',r'(\d+) keep, (\d+) review and (\d+) exclude candidates'),('LF-004','Azure pipeline',r'(\d+) approved, (\d+) review and (\d+) excluded')]:
        e=records.get(eid)
        if e is None or e.metric is None:
            return []
        match=re.search(pattern,e.claim)
        if not match:
            return []
        values=tuple(map(int,match.groups()))
        if sum(values)!=e.metric.value:
            return []
        rows.append((label,*values))
    return rows


def leadflow_comparison_chart(a: Archive):
    rows=leadflow_splits(a)
    if not rows:
        return None
    fig=go.Figure()
    for idx,label,color in [(1,'Keep / approved','#54D6C7'),(2,'Review','#E7BA72'),(3,'Exclude / candidate','#A6AFC1')]:
        values=[r[idx] for r in rows]
        fig.add_bar(name=label,y=[r[0] for r in rows],x=values,orientation='h',marker_color=color,text=[str(v) if v>=10 else '' for v in values],textposition='inside',hovertemplate='%{y}: %{x} records<extra>'+label+'</extra>')
    fig.update_layout(barmode='stack',template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',height=300,margin=dict(l=5,r=12,t=10,b=50),legend=dict(orientation='h',y=-.25),xaxis_title='Records (separate runs)')
    return fig
