#!/usr/bin/env python3
"""패치 하나를 원본(src/)에 베이크한다 — 결과 index.html 이 바이트 단위로 같을 때만 반영.

사용: python3 tools/bake.py patch_이름 [--write]
  --write 없으면 시험만 한다(임시 복사본에서 빌드·비교).

동작:
  1) build/build.py 에서 그 패치를 불러오고 적용하는 줄(로더 + for 루프)을 찾는다.
  2) 임시 복사본에서 그 패치의 PAIRS 를 같은 순서로 원본 파일(src/교육훈련_원본.html 또는
     src/화기작업_원본.html)에 직접 적용하고, build.py 에서 해당 줄을 지운다.
  3) 임시 복사본으로 빌드한 결과가 현재 index.html 과 바이트 동일하면 성공.
  4) --write 이면 원본·build.py 를 바꾸고 패치 파일을 지운다.
"""
import importlib.util, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = {"s": "교육훈련_원본.html", "B": "화기작업_원본.html"}


def rep(t, old, new):
    n = t.count(old)
    if n != 1:
        raise ValueError(f"원본에서 {n}번 찾음(1번이어야 함): {old[:70]!r}")
    return t.replace(old, new)


def plan(build_src, name):
    lines = build_src.split("\n")
    load = [i for i, l in enumerate(lines) if f'"{name}"' in l and "spec_from_file_location" in l]
    if len(load) != 1:
        raise SystemExit(f"{name}: 로더 줄을 못 찾음({len(load)})")
    var = re.search(r"(_m\w*) = _u\w*\.module_from_spec", lines[load[0]]).group(1)
    loops = []
    for i, l in enumerate(lines):
        m = re.match(rf"\s*for _o, _n in {re.escape(var)}\.(\w+): (s|B) = rep\(\2, _o, _n\)\s*$", l)
        if m:
            loops.append((i, m.group(1), m.group(2)))
        elif f"{var}." in l and i not in load:
            raise SystemExit(f"{name}: 예상 밖 사용 줄 {i+1}: {l}")
    if not loops:
        raise SystemExit(f"{name}: 적용 줄 없음")
    return load[0], var, loops


def main():
    name = sys.argv[1].removesuffix(".py")
    write = "--write" in sys.argv
    build_py = ROOT / "build" / "build.py"
    build_src = build_py.read_text("utf-8")
    load_i, var, loops = plan(build_src, name)

    spec = importlib.util.spec_from_file_location(name, ROOT / "build" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

    texts = {k: (ROOT / "src" / f).read_text("utf-8") for k, f in SRC.items()}
    try:
        for _, attr, tgt in loops:
            for o, n in getattr(mod, attr):
                texts[tgt] = rep(texts[tgt], o, n)
    except ValueError as e:
        print(f"❌ {name}: 원본에 직접 적용 불가 — {e}")
        return 1

    drop = {load_i} | {i for i, _, _ in loops}
    new_build = "\n".join(l for i, l in enumerate(build_src.split("\n")) if i not in drop)

    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        shutil.copytree(ROOT / "build", td / "build")
        shutil.copytree(ROOT / "src", td / "src")
        (td / "build" / f"{name}.py").unlink()
        (td / "build" / "build.py").write_text(new_build, "utf-8")
        for k, f in SRC.items():
            (td / "src" / f).write_text(texts[k], "utf-8")
        out = td / "index.html"
        r = subprocess.run([sys.executable, str(td / "build" / "build.py"), str(out)], capture_output=True, text=True)
        if r.returncode != 0:
            print(f"❌ {name}: 빌드 실패 — {(r.stdout + r.stderr).strip().splitlines()[-1]}")
            return 1
        if out.read_bytes() != (ROOT / "index.html").read_bytes():
            print(f"❌ {name}: 결과가 달라짐(바이트 불일치)")
            return 1

    print(f"✅ {name}: 바이트 동일 ({', '.join(f'{a}->{t}' for _, a, t in loops)})")
    if write:
        build_py.write_text(new_build, "utf-8")
        for k, f in SRC.items():
            (ROOT / "src" / f).write_text(texts[k], "utf-8")
        (ROOT / "build" / f"{name}.py").unlink()
        print(f"   반영함: src 수정, build.py 정리, build/{name}.py 삭제")
    return 0


if __name__ == "__main__":
    sys.exit(main())
