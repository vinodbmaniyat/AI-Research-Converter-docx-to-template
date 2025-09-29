from jinja2 import Environment, FileSystemLoader, StrictUndefined
from pathlib import Path
from templating.filters import latex_escape, latex_path

def render_latex(paper: dict, journal: str, out_tex: str):
    base = Path(__file__).resolve().parents[1] / "templates" / journal
    env = Environment(
        loader=FileSystemLoader(str(base)),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True
    )
    env.filters["latex_escape"] = latex_escape
    env.filters["latex_path"] = latex_path

    tpl = env.get_template("main.tex.j2")
    tex = tpl.render(paper=paper)  # pass dict

    out_path = Path(out_tex)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(tex, encoding="utf-8")

    # copy preamble
    preamble_src = base / "preamble.tex"
    if preamble_src.exists():
        (out_path.parent / "preamble.tex").write_text(preamble_src.read_text(encoding="utf-8"), encoding="utf-8")
