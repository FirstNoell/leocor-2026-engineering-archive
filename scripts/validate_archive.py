from src.repository import load_archive,public_evidence

if __name__=='__main__':
    a=load_archive()
    print(f'ARCHIVE VALID | projects={len(a.projects)} | documented={len(public_evidence(a))} | pending={len(a.evidence)-len(public_evidence(a))} | milestones={len(a.milestones)}')
