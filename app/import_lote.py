import os, sys
from app.validators import validate_docx  # <- import absoluto dentro del paquete

BASE = os.path.join(os.path.dirname(__file__), "static", "formatos")
os.makedirs(BASE, exist_ok=True)

IN = sys.argv[1] if len(sys.argv) > 1 else "."
CAT = sys.argv[2] if len(sys.argv) > 2 else "otros"
DEST = os.path.join(BASE, CAT)
os.makedirs(DEST, exist_ok=True)

ok = bad = 0
for n in os.listdir(IN):
    if not n.lower().endswith(".docx"):
        continue
    p = os.path.join(IN, n)
    with open(p, "rb") as fh:
        b = fh.read()
    errs, warns = validate_docx(b, doc_type=CAT)
    if errs:
        bad += 1
        print(f"❌ {n}: {' | '.join(errs)}")
        if warns:
            print(f"   ⚠️ {' | '.join(warns)}")
        continue
    with open(os.path.join(DEST, n), "wb") as out:
        out.write(b)
    ok += 1
    print(f"✅ {n} → {CAT}")
    if warns:
        print(f"   ⚠️ {' | '.join(warns)}")
print(f"\nResumen: OK={ok}  FAIL={bad}  CAT={CAT}")
