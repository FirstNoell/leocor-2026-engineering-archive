import os
import time
from functools import partial
import streamlit as st
from .ai import answer, gemini_select
from .budget import DailyBudget
from .repository import public_evidence
from .visualization import coverage_chart, leadflow_comparison_chart, archive_counts, featured_metrics

@st.cache_resource
def budget():
    return DailyBudget(20)

def setting(key, default=''):
    if key in os.environ:
        return os.environ[key]
    try:
        return st.secrets.get(key,default)
    except FileNotFoundError:
        return default

def display_evidence(e):
    with st.container(border=True):
        st.caption(f'{e.id}  ·  {e.status.upper()}')
        st.markdown(f'**{e.title}**')
        st.write(e.claim)
        st.caption(e.source)
        if e.source_url:
            st.link_button('Open source',e.source_url)

PROJECT_LABELS = {
    'gblr': ('01 / RESEARCH', 'From discovery to defensible evidence'),
    'leadflow': ('02 / AUTOMATION', 'From raw records to reliable decisions'),
    'techdetector': ('03 / PRODUCT', 'From website signals to useful intelligence'),
}


def go(page, project=None):
    st.session_state['archive_page'] = page
    if project is not None:
        st.session_state['project_choice'] = project


def overview(a):
    st.markdown('<div class="archive-hero"><div class="archive-kicker">LEOCOR / PERSONAL ENGINEERING ARCHIVE / 2026</div><h1>Build with purpose.<br>Validate with evidence.</h1><p>A year of automation, AI and the discipline of proving what works.</p><div class="archive-author">LEONCIO U. CORONADO JR. &nbsp; / &nbsp; PHILIPPINES</div></div>', unsafe_allow_html=True)
    c = archive_counts(a)
    for col, (label, value) in zip(st.columns(3), [('Projects',c['projects']),('Documented records',c['documented']),('Engineering milestones',c['milestones'])]):
        with col:
            with st.container(border=True):
                st.metric(label,value)
    left, right = st.columns(2)
    left.button('Explore the engineering journey',on_click=go,args=('Timeline',),use_container_width=True)
    right.button('Ask Gemini about my work',on_click=go,args=('Ask LeoCor AI',),type='primary',use_container_width=True)
    st.subheader('Three projects. One engineering philosophy.')
    for p in a.projects:
        label, headline = PROJECT_LABELS.get(p.id, ('PROJECT',p.name))
        with st.container(border=True):
            st.caption(label)
            st.subheader(p.name)
            st.markdown('**'+headline+'**')
            st.write(p.description)
            st.caption('  /  '.join(p.stack))
            st.button('Explore project and evidence',key='open_'+p.id,on_click=go,args=('Projects',p.id))
    st.subheader('Milestones measured, not assumed')
    metrics=featured_metrics(a)
    for col,e in zip(st.columns(len(metrics) or 1),metrics):
        with col:
            with st.container(border=True):
                st.metric(e.metric.label,f'{e.metric.value:,}')
                st.caption(e.id+' · '+e.metric.unit)
    st.caption('These are separate recorded measurements, not a combined score.')
    st.plotly_chart(coverage_chart(a),use_container_width=True,config={'displayModeBar':False})
    st.caption(f"{c['pending']} evidence records remain pending and are excluded from Gemini selection. Documentation is not an independent audit.")
    st.subheader('What the work taught me')
    for title, detail, ref in [
        ('Separate AI judgment from approval','The September LeadFlow integration illustrates why a missing AI result must remain under review.','LF-003'),
        ('Cloud success is not the same as full validation','Google Business Lead Research separates standalone cloud execution from local AI/RAG validation.','GBLR-004'),
        ('Observed signals have limits','Website Technology Detector treats technology fit as evidence, not purchasing intent.','WTD-004')]:
        with st.container(border=True):
            st.markdown('**'+title+'**')
            st.write(detail)
            st.caption('Supporting record: '+ref)
    st.caption('Personal reflection draft: author review before publication.')
    st.button('Read the supporting records',on_click=go,args=('Evidence',))


def projects(a):
    st.caption('ARCHIVE / PROJECTS')
    st.title('Project explorer')
    names={p.id:p.name for p in a.projects}
    selected=st.selectbox('Project',list(names),format_func=names.get,key='project_choice')
    p=next(p for p in a.projects if p.id==selected)
    label,headline=PROJECT_LABELS.get(p.id,('PROJECT',p.name))
    st.caption(label)
    st.header(headline)
    st.write(p.description)
    st.caption(' / '.join(p.stack) if p.stack else 'Stack awaiting evidence review')
    if selected=='leadflow':
        st.subheader('Two runs, different decision stages')
        fig=leadflow_comparison_chart(a)
        if fig is not None:
            st.plotly_chart(fig,use_container_width=True,config={'displayModeBar':False})
            st.caption('LF-003: September CRM-AI integration (one completed Gemini qualification). LF-004: Azure pipeline execution. Not equivalent AI classification results.')
    if selected=='techdetector':
        st.link_button('View Actor listing on Apify','https://apify.com/motivational_nickel/website-technology-detector')
    st.subheader('Evidence trail')
    for e in a.evidence:
        if e.project_id==selected:
            display_evidence(e)


def timeline(a):
    st.caption('ARCHIVE / JOURNEY')
    st.title('2026 engineering journey')
    st.write('Explore the milestones and the records that support them.')
    st.caption('Year-only milestones have no confirmed month or day. They are grouped separately, not placed at an invented date.')
    names={p.id:p.name for p in a.projects}
    lookup={e.id:e for e in a.evidence}
    selected=st.selectbox('Filter by project',['all',*names],format_func=lambda x:'All projects' if x=='all' else names[x])
    visible=[m for m in a.milestones if selected=='all' or m.project_id==selected]
    for heading,group in [('Dated milestones',[m for m in visible if len(m.period)>4]),('Year-level milestones',[m for m in visible if len(m.period)==4])]:
        if group:
            st.subheader(heading)
        for m in sorted(group,key=lambda x:(x.period,x.id)):
            with st.container(border=True):
                st.caption(f'{m.period}  /  {names[m.project_id]}')
                st.subheader(m.title)
                st.write(m.detail)
                with st.expander(f'Supporting evidence ({len(m.evidence_ids)})'):
                    for i in m.evidence_ids:
                        display_evidence(lookup[i])
    if not visible:
        st.info('No documented milestone yet.')


def evidence_page(a):
    st.caption('ARCHIVE / SOURCE INDEX')
    st.title('Evidence explorer')
    st.write('Trace each curated claim to its source. Documentation is not an independent audit.')
    names={p.id:p.name for p in a.projects}
    selected=st.selectbox('Project filter',['all',*names],format_func=lambda x:'All projects' if x=='all' else names[x])
    status=st.radio('Evidence status',['All','Documented','Pending'],horizontal=True)
    q=st.text_input('Filter by title, project, claim or evidence ID')
    records=[e for e in a.evidence if (selected=='all' or e.project_id==selected) and (status=='All' or e.status==status.lower()) and q.casefold() in (' '.join([e.title,e.claim,names[e.project_id],e.id])).casefold()]
    st.caption(f'{len(records)} matching records')
    for e in records:
        display_evidence(e)
    if not records:
        st.info('No matching records.')

def ai_page(a):
    st.title('Ask LeoCor AI')
    st.write('Gemini selects and orders relevant archive evidence. The interface displays the original curated claims, not invented factual prose.')
    key=str(setting('GEMINI_API_KEY','')).strip()
    model=str(setting('GEMINI_MODEL','')).strip()
    enabled=str(setting('GEMINI_ENABLED','false')).lower()=='true' and bool(key and model)
    st.caption('Gemini configured' if enabled else 'Keyword search available · Gemini not enabled')
    examples=['How was the research pipeline tested?','What did Azure deployment actually validate?','How does the project handle unsupported AI claims?']
    sample=st.selectbox('Example question',['Write my own question',*examples])
    question=st.text_area('Ask about the archive',value='' if sample== 'Write my own question' else sample,max_chars=400,key=f'question_{sample}')
    st.caption('Do not enter personal, client or confidential information. With Gemini enabled, your question and public-safe archive claims are sent to Google.')
    use_ai=st.checkbox('Use Gemini for evidence selection',value=enabled,disabled=not enabled)
    if st.button('Explore evidence',type='primary'):
        if not question.strip():
            st.warning('Enter a question first.')
            return
        selector=None
        if use_ai:
            now=time.monotonic()
            if now-st.session_state.get('last_ai',-1000)<8 or not budget().reserve():
                st.warning('AI request limit reached. Showing local keyword matches.')
            else:
                st.session_state['last_ai']=now
                selector=partial(gemini_select,api_key=key,model=model)
        with st.spinner('Finding evidence…'):
            st.session_state['archive_answer']=answer(question,public_evidence(a),selector)
            st.session_state['archive_question']=question
    result=st.session_state.get('archive_answer')
    if result:
        st.caption(f"Question: {st.session_state['archive_question']} · Mode: {result.mode}")
        st.write(result.message)
        for e in result.evidence:
            display_evidence(e)

def roadmap(a):
    st.caption('ARCHIVE / NEXT CHAPTER')
    st.title('Looking forward to 2027')
    st.write('The next chapter: turn technical learning into useful, reliable work.')
    for g in a.goals:
        with st.container(border=True):
            st.caption(g.status.upper())
            st.subheader(g.title)
            st.write(g.detail)
    st.caption('Proposed wording requires the author’s final review before publication.')
