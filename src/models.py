from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

class Metric(StrictModel):
    label: str
    value: int = Field(ge=0)
    total: int | None = Field(default=None, ge=1)
    unit: str

    @model_validator(mode='after')
    def check_total(self):
        if self.total is not None and self.value > self.total:
            raise ValueError('metric exceeds total')
        return self

class Project(StrictModel):
    id: str
    name: str
    description: str
    stack: list[str]
    review_status: Literal['documented', 'pending']

class Evidence(StrictModel):
    id: str
    project_id: str
    title: str
    claim: str
    source: str
    source_type: str
    status: Literal['documented', 'pending']
    tags: list[str]
    source_url: str | None = None
    metric: Metric | None = None

    @model_validator(mode='after')
    def check_source(self):
        if not all([self.id, self.title, self.claim, self.source]):
            raise ValueError('evidence fields cannot be empty')
        if self.source_url and not self.source_url.startswith('https://'):
            raise ValueError('source URL must use HTTPS')
        if self.status == 'pending' and self.metric is not None:
            raise ValueError('pending evidence cannot contain display metrics')
        return self

class Milestone(StrictModel):
    id: str
    project_id: str
    period: str = Field(pattern=r'^2026(?:-(?:0[1-9]|1[0-2])(?:-(?:0[1-9]|[12][0-9]|3[01]))?)?$')
    title: str
    detail: str
    evidence_ids: list[str] = Field(min_length=1)

class Goal(StrictModel):
    title: str
    detail: str
    status: Literal['proposed', 'confirmed']

class Archive(StrictModel):
    projects: list[Project]
    evidence: list[Evidence]
    milestones: list[Milestone]
    goals: list[Goal]

    @model_validator(mode='after')
    def validate_references(self):
        for seq in (self.projects, self.evidence, self.milestones):
            ids = [x.id for x in seq]
            if len(ids) != len(set(ids)):
                raise ValueError('duplicate IDs')
        projects = {p.id: p for p in self.projects}
        evidence = {e.id: e for e in self.evidence}
        for e in self.evidence:
            if e.project_id not in projects:
                raise ValueError('unknown project in evidence')
        for p in self.projects:
            if p.review_status == 'documented' and not any(e.project_id == p.id and e.status == 'documented' for e in self.evidence):
                raise ValueError('documented project lacks documented evidence')
        for m in self.milestones:
            if m.project_id not in projects or any(i not in evidence or evidence[i].project_id != m.project_id or evidence[i].status != 'documented' for i in m.evidence_ids):
                raise ValueError('invalid milestone evidence')
        return self

class AISelection(StrictModel):
    status: Literal['supported','insufficient']
    evidence_ids: list[str] = Field(max_length=5)
