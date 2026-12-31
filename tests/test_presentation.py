from src.repository import load_archive
from src.visualization import archive_counts, featured_metrics, leadflow_splits, leadflow_comparison_chart, coverage_chart


def test_archive_counts():
    assert archive_counts(load_archive()) == {'projects':3,'documented':15,'pending':2,'milestones':4}


def test_featured_metrics_are_source_backed():
    records=featured_metrics(load_archive())
    assert [(e.id,e.metric.value) for e in records]==[('GBLR-001',121),('LF-004',114),('WTD-005',24)]


def test_leadflow_comparison_keeps_runs_separate():
    assert leadflow_splits(load_archive())==[('September CRM-AI',1,109,4),('Azure pipeline',109,1,4)]
    fig=leadflow_comparison_chart(load_archive())
    assert [list(trace.x) for trace in fig.data]==[[1,109],[109,1],[4,4]]


def test_missing_or_inconsistent_split_not_charted():
    a=load_archive()
    next(e for e in a.evidence if e.id=='LF-004').claim='No split established.'
    assert leadflow_comparison_chart(a) is None


def test_coverage_chart_matches_evidence():
    fig=coverage_chart(load_archive())
    traces={x.name:list(x.x) for x in fig.data}
    assert traces=={'Documented':[5,5,5],'Pending':[0,1,1]}
