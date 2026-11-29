"""Package the site into CETS-site.zip for GitHub web upload (excludes build artifacts)."""
import os
import zipfile

ROOT = r"E:\大肥鱼\CETS"
OUT = r"E:\大肥鱼\CETS-site.zip"
SKIP_DIRS = {"build_tools", "_build", "_shots", "_shots_file", "node_modules", ".git"}
SKIP_PATHS = {os.path.join("android-src", "assets")}
SKIP_EXT = {".zip"}

count = 0
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns
                  if d not in SKIP_DIRS
                  and os.path.relpath(os.path.join(dp, d), ROOT) not in SKIP_PATHS]
        for fn in fns:
            if os.path.splitext(fn)[1].lower() in SKIP_EXT:
                continue
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, ROOT)
            z.write(full, rel)
            count += 1

print("files:", count, "| size:", round(os.path.getsize(OUT) / 1024 / 1024, 2), "MB")