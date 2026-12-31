from pathlib import Path
from .models import Archive

ROOT = Path(__file__).resolve().parents[1]

def load_archive(path: Path | None = None) -> Archive:
    return Archive.model_validate_json((path or ROOT / 'data' / 'archive.json').read_text(encoding='utf-8'))

def public_evidence(archive: Archive):
    return [e for e in archive.evidence if e.status == 'documented']
