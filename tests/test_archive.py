import json
import pytest
from pydantic import ValidationError
from src.repository import load_archive,public_evidence
from src.models import Archive
from src.ai import answer,validate_selection
from src.retrieval import retrieve
from src.budget import DailyBudget

@pytest.fixture
def archive(): return load_archive()

def test_three_projects(archive): assert len(archive.projects)==3

def test_only_documented_released(archive): assert {e.id for e in public_evidence(archive)}==({f'GBLR-00{i}' for i in range(1,6)} | {f'LF-00{i}' for i in range(2,7)} | {f'WTD-00{i}' for i in range(2,7)})

def test_duplicate_rejected(archive):
    d=archive.model_dump(); d['evidence'].append(d['evidence'][0]);
    with pytest.raises(ValidationError): Archive.model_validate(d)

def test_unknown_project_rejected(archive):
    d=archive.model_dump(); d['evidence'][0]['project_id']='unknown'
    with pytest.raises(ValidationError): Archive.model_validate(d)

def test_pending_milestone_rejected(archive):
    d=archive.model_dump(); d['milestones'][0]['evidence_ids']=['LF-001']
    with pytest.raises(ValidationError): Archive.model_validate(d)

def test_metric_bounds(archive):
    d=archive.model_dump(); d['evidence'][0]['metric']['value']=122
    with pytest.raises(ValidationError): Archive.model_validate(d)

def test_pending_metric_rejected(archive):
    d=archive.model_dump(); next(e for e in d['evidence'] if e['id']=='WTD-001')['metric']={'label':'x','value':10,'unit':'users'}
    with pytest.raises(ValidationError): Archive.model_validate(d)

def test_retrieval(archive):
    ids = {e.id for e in retrieve('Azure deployment', archive.evidence)}
    assert {'GBLR-004', 'LF-004'} <= ids
    assert retrieve('Google Business Lead Research Azure deployment', archive.evidence)[0].id == 'GBLR-004'

def test_no_pending_in_retrieval(archive):
    hits = retrieve('Apify actor production usage version', archive.evidence)
    assert all(e.status == 'documented' for e in hits)
    assert 'WTD-001' not in {e.id for e in hits}

def test_unknown_question(archive): assert not answer('What is the capital of Antarctica?',archive.evidence).evidence

def test_gemini_selection(archive):
    result=answer('What was the testing result?',archive.evidence,lambda q,c:'{"status":"supported","evidence_ids":["GBLR-001"]}')
    assert result.mode=='gemini' and result.evidence[0].metric.value==121

@pytest.mark.parametrize('raw', ['{"status":"supported","evidence_ids":["LF-001"]}', '{"status":"supported","evidence_ids":["FAKE"]}', '{"status":"supported","evidence_ids":[]}', '{"status":"supported","evidence_ids":["GBLR-001","GBLR-001"]}', '{"status":"insufficient","evidence_ids":["GBLR-001"]}', '{"status":"supported","evidence_ids":["GBLR-001"],"invented_claim":"x"}', 'not json'])
def test_invalid_ai(raw,archive):
    with pytest.raises(ValueError): validate_selection(raw,archive.evidence)

def test_ai_abstention(archive): assert not answer('Unknown',archive.evidence,lambda q,c:'{"status":"insufficient","evidence_ids":[]}').evidence

def test_ai_failure_fallback(archive):
    def fail(q,c): raise RuntimeError('secret must not be displayed')
    result=answer('Docker export',archive.evidence,fail)
    assert result.mode=='fallback' and result.evidence and 'secret' not in result.message

def test_ai_receives_no_pending(archive):
    def select(q,c):
        assert all(e.status=='documented' for e in c)
        return '{"status":"insufficient","evidence_ids":[]}'
    assert answer('anything',archive.evidence,select).mode=='gemini'

def test_invalid_question(archive): assert answer('x'*401,archive.evidence).mode=='invalid'

def test_budget():
    b=DailyBudget(2); assert b.reserve() and b.reserve() and not b.reserve()


def test_leadflow_execution_results_separate(archive):
    records = {e.id: e for e in public_evidence(archive)}
    local, cloud = records['LF-003'], records['LF-004']
    assert '1 keep, 109 review and 4 exclude' in local.claim
    assert '109 approved, 1 review and 4 excluded' in cloud.claim
    assert 'not 114 completed Gemini classifications' in local.claim
    assert local.metric.value == cloud.metric.value == cloud.metric.total == 114


def test_leadflow_milestones_and_pending_artifacts(archive):
    assert next(p for p in archive.projects if p.id == 'leadflow').review_status == 'documented'
    assert {m.id for m in archive.milestones if m.project_id == 'leadflow'} == {'M-LF-001', 'M-LF-002'}
    assert next(e for e in archive.evidence if e.id == 'LF-001').status == 'pending'


def test_webtech_documented_schema_and_limits(archive):
    records = {e.id: e for e in public_evidence(archive)}
    assert records['WTD-005'].metric.value == 24
    assert 'Individual fields may be absent' in records['WTD-005'].claim
    assert 'not calibrated probabilities' in records['WTD-002'].claim
    assert 'do not establish purchasing intent' in records['WTD-004'].claim
    assert next(e for e in archive.evidence if e.id == 'WTD-001').status == 'pending'


def test_webtech_milestone_and_retrieval(archive):
    assert next(p for p in archive.projects if p.id == 'techdetector').review_status == 'documented'
    m = next(m for m in archive.milestones if m.id == 'M-WTD-001')
    assert set(m.evidence_ids) == {f'WTD-00{i}' for i in range(2,7)}
    assert 'WTD-005' in {e.id for e in retrieve('Website Technology Detector 24 output schema fields', archive.evidence)}
