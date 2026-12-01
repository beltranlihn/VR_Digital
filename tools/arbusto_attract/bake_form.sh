#!/bin/bash
# bake_form.sh <name> : near (ratio 0.2, 1024) + far (ratio 0.035, 512) baked versions + PNG conversion
cd "$(dirname "$0")/../.."
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
for spec in "baked 0.2 1024" "mid 0.05 512" "far 0.013 256"; do set -- $spec
  "$B" -b --factory-startup --python tools/arbusto_attract/blender/bake_low.py -- web/arbusto-lab/data "$NAME" tag=$1 ratio=$2 res=$3 uv=grid nr=${NR:-18} nt=${NT:-64} 2>&1 | grep -E "UV grid|DONE|Traceback|Error"
done
python - "$NAME" baked mid far <<'PYEOF'
import sys, numpy as np
from PIL import Image
n = sys.argv[1]; D = 'web/arbusto-lab/data/'
for tag in sys.argv[2:]:
    for k in ('nrm', 'maps'):
        a = np.load(D + f'{n}_{tag}_{k}.npy')[::-1]
        Image.fromarray((np.clip(a[..., :3], 0, 1) * 255 + 0.5).astype(np.uint8)).save(D + f'{n}_{tag}_{k}.png')
print('png ok', n)
PYEOF
