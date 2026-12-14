"""Callback stub files compile and link (design doc 15 rev 4, section 5).

- The created stub file compiles with the generated header as C and C++,
  and the generated screens link with it against LVGL: nothing missing, no
  duplicate.
- A callback found only as static in main.c (which doesn't include the
  header), plus the created stub: links. With the header included, the
  static definition is itself a compile error.
- A callback pasted into main.c while still in the stub file: the link
  fails (the report's "found in two files" warning is right).
- Names only (3.3): a definition with the wrong signature in a file that
  includes the header is rejected by the compiler (conflicting types).
- C++ (3.3): a .cpp definition after including the header links; one
  without the header, outside extern "C", fails to link.

The last ones check the compiler and linker behaviour doc 15 relies on;
they passed on 0.9.0 too.
"""

import subprocess

import pytest

from tests.callback_support import button, frame, generate, slider, write_design
from tests.runtime.harness import DEFINES, LV_CONF_DIR
from tests.runtime.lvgl_lib import SAN_FLAGS, build_library

OK = "ui_home_on_btn_ok_clicked"
DEF = "void {}(lv_event_t *e)\n{{\n    (void)e;\n}}\n"
INCLUDE = '#include "ui_home.h"\n'
MAIN = ('#include "lvgl.h"\n#include "ui_home.h"\n'
        "int main(void) { lv_init(); ui_home_init(); ui_home_load(); return 0; }\n")



@pytest.fixture
def project(lvgl, tmp_path):
    """Generate the design; return (ui_src, callbacks folder, link)."""
    xml = write_design(tmp_path / "d.xml", frame("home", button("btn_ok"),
                                                 button("btn_go_press", x=50),
                                                 slider("level_slider")))
    cb = tmp_path / "main"
    cb.mkdir()
    lib = build_library(lvgl)

    def link(files, extra_c=()):
        """Compile host main, the generated code and `files`; link."""
        ui = tmp_path / "out" / "ui_src"
        (tmp_path / "host.c").write_text(MAIN, encoding="utf-8")
        inc = [f"-I{p}" for p in (LV_CONF_DIR, lvgl, ui / "include", ui / "priv_include")]
        objs = []
        sources = [tmp_path / "host.c", *sorted((ui / "src").glob("*.c")),
                   *sorted((ui / "priv_src").glob("*.c")), *files]
        for i, src in enumerate(sources):
            obj = tmp_path / f"o{i}.o"
            cc = "g++" if src.suffix in (".cpp", ".cc") else "gcc"
            r = subprocess.run([cc, "-c", *SAN_FLAGS, *DEFINES, *inc, str(src), "-o", str(obj)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                return r
            objs.append(str(obj))
        return subprocess.run(["g++", *SAN_FLAGS, *objs, str(lib), "-lm", "-o", str(tmp_path / "app")],
                              capture_output=True, text=True)

    return xml, tmp_path / "out", cb, link


def _with_definitions_of_all_but_ok(cb):
    others = ["ui_home_on_btn_go_clicked", "ui_home_on_btn_go_pressed", "ui_home_on_level_slider"]
    (cb / "others.c").write_text(INCLUDE + "".join(DEF.format(n) for n in others),
                                 encoding="utf-8")


@pytest.mark.parametrize("lang", ["c", "cpp"])
def test_created_stub_file_links(project, lang):
    xml, dest, cb, link = project
    assert generate(xml, dest, cb) == 0
    stub = cb / "ui_home_callbacks.c"
    files = [stub]
    if lang == "cpp":
        files = [cb / "ui_home_callbacks.cpp"]
        files[0].write_text(stub.read_text(encoding="utf-8"), encoding="utf-8")
    r = link(files)
    assert r.returncode == 0, r.stderr[-3000:]


def test_static_in_main_plus_stub_links(project):
    """main.c doesn't include ui_home.h: with it, the static definition is
    itself a compile error (static declaration follows non-static), see
    test_static_with_the_header_is_rejected."""
    xml, dest, cb, link = project
    (cb / "main.c").write_text('#include "lvgl.h"\n' + "static " + DEF.format(OK),
                               encoding="utf-8")
    assert generate(xml, dest, cb) == 0
    assert OK in (cb / "ui_home_callbacks.c").read_text(encoding="utf-8")
    r = link([cb / "main.c", cb / "ui_home_callbacks.c"])
    assert r.returncode == 0, r.stderr[-3000:]


def test_pasted_twice_fails_to_link(project):
    xml, dest, cb, link = project
    assert generate(xml, dest, cb) == 0
    (cb / "main.c").write_text(INCLUDE + DEF.format(OK), encoding="utf-8")
    r = link([cb / "main.c", cb / "ui_home_callbacks.c"])
    assert r.returncode != 0 and "multiple definition" in r.stderr


def test_static_with_the_header_is_rejected(project):
    xml, dest, cb, link = project
    assert generate(xml, dest) == 0
    (cb / "main.c").write_text(INCLUDE + "static " + DEF.format(OK), encoding="utf-8")
    r = link([cb / "main.c"])
    assert r.returncode != 0 and "static declaration" in r.stderr


def test_wrong_signature_with_the_header_is_rejected(project):
    xml, dest, cb, link = project
    assert generate(xml, dest) == 0
    (cb / "main.c").write_text(INCLUDE + f"void {OK}(void) {{ }}\n", encoding="utf-8")
    r = link([cb / "main.c"])
    assert r.returncode != 0 and "conflicting types" in r.stderr


def test_cpp_definition_links_through_the_header(project):
    xml, dest, cb, link = project
    assert generate(xml, dest) == 0
    _with_definitions_of_all_but_ok(cb)
    (cb / "ok.cpp").write_text(INCLUDE + DEF.format(OK), encoding="utf-8")
    r = link([cb / "others.c", cb / "ok.cpp"])
    assert r.returncode == 0, r.stderr[-3000:]


def test_cpp_definition_without_the_header_fails_to_link(project):
    xml, dest, cb, link = project
    assert generate(xml, dest) == 0
    _with_definitions_of_all_but_ok(cb)
    (cb / "ok.cpp").write_text('#include "lvgl.h"\n' + DEF.format(OK), encoding="utf-8")
    r = link([cb / "others.c", cb / "ok.cpp"])
    assert r.returncode != 0 and f"undefined reference to `{OK}'" in r.stderr
