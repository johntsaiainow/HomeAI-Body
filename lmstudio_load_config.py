"""Optional per-model LM Studio load arguments."""
import json
from pathlib import Path

CONFIG = Path(__file__).resolve().parent / 'config/lmstudio-load.json'


def load_args(model):
    try:
        data = json.loads(CONFIG.read_text(encoding='utf-8'))
    except FileNotFoundError:
        return []

    models = data.get('models') if isinstance(data, dict) else None
    settings = models.get(model) if isinstance(models, dict) else None
    if not isinstance(settings, dict):
        raise ValueError(f'No LM Studio load settings for {model}')

    context = settings.get('context_length')
    parallel = settings.get('parallel')
    if type(context) is not int or not 1024 <= context <= 131072:
        raise ValueError('Invalid LM Studio context length')
    if type(parallel) is not int or not 1 <= parallel <= 16:
        raise ValueError('Invalid LM Studio parallel count')
    return ['--context-length', str(context), '--parallel', str(parallel)]
