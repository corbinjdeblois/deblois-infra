"""Exercise threshold and failure handling without filling a live pool."""
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

source = Path(__file__).with_name('check-storage-capacity')
loader = importlib.machinery.SourceFileLoader('capacity', str(source))
spec = importlib.util.spec_from_loader(loader.name, loader)
module = importlib.util.module_from_spec(spec)
loader.exec_module(module)


def rows(data=0, metadata=0, size=50):
    return [
        dict(lv_name='data', lv_size='100', pool_lv='',
             data_percent=str(data), metadata_percent=str(metadata)),
        dict(lv_name='test', lv_size=str(size), pool_lv='data',
             data_percent='', metadata_percent='')
    ]


for value, expected in [(0, 0), (69.99, 0), (70, 1), (79.99, 1),
                        (80, 2), (89.99, 2), (90, 3), (100, 3)]:
    assert module.evaluate(rows(data=value))['exit_code'] == expected
    assert module.evaluate(rows(metadata=value))['exit_code'] == expected
assert module.evaluate(rows(size=100))['oversubscribed'] is False
assert module.evaluate(rows(size=101))['exit_code'] == 3
for invalid in [-1, 101, float('nan'), float('inf')]:
    try:
        module.level(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid percentage accepted')
with tempfile.TemporaryDirectory() as directory:
    module.STATUS = Path(directory) / 'status.json'
    with patch.object(module.subprocess, 'run',
                      side_effect=subprocess.TimeoutExpired('lvs', 30)):
        assert module.main() == 4
        assert json.loads(module.STATUS.read_text())['status'] == 'UNKNOWN'
    with patch.object(module.subprocess, 'run') as run:
        run.return_value.stdout = json.dumps({'report': [{'lv': []}]})
        assert module.main() == 4
        run.return_value.stdout = json.dumps({'report': []})
        assert module.main() == 4
print('PASS: thresholds, allocation, invalid values, timeout and missing results')
