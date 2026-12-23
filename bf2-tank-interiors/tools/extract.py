"""Extract entries matching a regex from a BF2 archive (read only on the archive)."""
import os
import re
import sys
import zipfile

src, pattern, dst = sys.argv[1:4]
n = 0
with zipfile.ZipFile(src) as z:
    for i in z.infolist():
        if i.is_dir() or not re.search(pattern, i.filename, re.I):
            continue
        out = os.path.normpath(os.path.join(dst, i.filename.lower()))
        assert out.startswith(os.path.normpath(dst))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'wb') as f:
            f.write(z.read(i))
        n += 1
print(n, 'files')
