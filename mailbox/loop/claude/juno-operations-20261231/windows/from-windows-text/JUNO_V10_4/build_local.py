"""Assemble the exact controller from reviewed source and a locally held owner payload.
No network calls. Never executes, copies onto, or modifies the previous controller.
"""
import argparse
import ast
import base64
import hashlib
import os
from pathlib import Path
import tempfile

CONTROLLER = "JUNO_V10_4.py"
TEMPLATE = CONTROLLER + ".template"
CONTROLLER_SHA = "0ba97e5cd1a2b322b95945e59b8e77104a05476460951987cc1dd71689227c6d"
TEMPLATE_SHA = "bc0d4d5aec022259e40fb095ba3393e514a40306e3381296e03805d922a7f9fa"
PAYLOAD_SHA = "85c63c19d092ae54c038ca28fc18846113199b3b3dc1b99ddae529d85e787f15"
PAYLOAD_LENGTH = 1904176
PLACEHOLDER = b"__LOCAL_OWNER_PAYLOAD__"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def safe_path(path):
    path = Path(path).absolute()
    for part in (path, *path.parents):
        if (part.is_symlink() or getattr(part, "is_junction", lambda: False)()
                or (os.name == "nt" and part.exists()
                    and getattr(part.lstat(), "st_file_attributes", 0) & 1024)):
            raise ValueError("Linked or redirected path refused")
    return path

def local_payload(path):
    path = safe_path(path)
    if not path.is_file() or path.stat().st_size > 8_000_000:
        raise ValueError("Previous controller missing or invalid size")
    tree = ast.parse(path.read_bytes(), filename=path.name)
    values = [node.value.value for node in tree.body if isinstance(node, ast.Assign)
              and isinstance(node.value, ast.Constant)
              and isinstance(node.value.value, str)
              and any(isinstance(target, ast.Name) and target.id == "DATA_B64"
                      for target in node.targets)]
    if len(values) != 1 or len(values[0]) != PAYLOAD_LENGTH:
        raise ValueError("Previous controller lacks the expected owner payload")
    payload = values[0].encode("ascii")
    if digest(base64.b64decode(payload, validate=True)) != PAYLOAD_SHA:
        raise ValueError("Previous owner payload hash mismatch")
    return payload

def candidates(root):
    for name, filename in (("JUNO_V10_3_1", "JUNO_V10_3_1.py"),
                           ("JUNO_V10_3", "JUNO_V10_3.py"),
                           ("JUNO_V10_2", "JUNO_V10_2.py"),
                           ("JUNO_V10_1", "JUNO_V10_1.py"),
                           ("JUNO_V10_Section9", "JUNO_V10.py")):
        yield root.parent / name / filename

def build(root, previous=None):
    root = safe_path(root)
    target = safe_path(root / CONTROLLER)
    if target.exists():
        if not target.is_file() or digest(target.read_bytes()) != CONTROLLER_SHA:
            raise ValueError("Existing controller differs; it was preserved. Use a fresh folder.")
        return target
    template = safe_path(root / TEMPLATE).read_bytes()
    if digest(template) != TEMPLATE_SHA or template.count(PLACEHOLDER) != 1:
        raise ValueError("Controller source template integrity check failed")
    payload = None
    for path in ([Path(previous)] if previous else candidates(root)):
        try:
            payload = local_payload(path)
            break
        except (OSError, ValueError, SyntaxError, UnicodeError):
            if previous is not None:
                raise
    if payload is None:
        raise ValueError("No matching local controller found. Extract the owner package or use --previous PATH.")
    data = template.replace(PLACEHOLDER, payload)
    if digest(data) != CONTROLLER_SHA:
        raise ValueError("Assembled controller integrity check failed")
    compile(data, CONTROLLER, "exec")
    fd, tmp_name = tempfile.mkstemp(prefix=CONTROLLER + ".new-", dir=root)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        if digest(tmp.read_bytes()) != CONTROLLER_SHA:
            raise IOError("Assembled temporary controller failed readback")
        # Windows rename refuses replacement; on POSIX link is atomic and no-clobber.
        if os.name == "nt":
            os.rename(tmp, target)
        else:
            os.link(tmp, target)
        if digest(target.read_bytes()) != CONTROLLER_SHA:
            raise IOError("Assembled controller failed readback")
    finally:
        tmp.unlink(missing_ok=True)
    return target

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, help="Existing locally held controller (optional)")
    args = parser.parse_args()
    try:
        result = build(Path(__file__).resolve().parent, args.previous)
        print("Controller verified:", result.name, CONTROLLER_SHA)
    except (OSError, ValueError, SyntaxError, UnicodeError) as exc:
        parser.exit(1, "JUNO_BUILD_BLOCKED: " + str(exc) + "\n")
