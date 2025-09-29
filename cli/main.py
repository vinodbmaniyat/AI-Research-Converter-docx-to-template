import argparse, json
from agent.orchestrator import extract_from_docx_via_hf
from templating.renderer import render_latex

def main():
    p = argparse.ArgumentParser(description="DOCX → DeepSeek (HF API) → JSON → LaTeX")
    p.add_argument("input", help=".docx path")
    p.add_argument("--hf-model-id", default="deepseek-ai/DeepSeek-V3.2-Exp")
    p.add_argument("--out-json", default="out/paper.json")
    p.add_argument("--out-tex", default="out/main.tex")
    p.add_argument("--journal", default="ieee")
    args = p.parse_args()

    paper = extract_from_docx_via_hf(args.input, model_id=args.hf_model_id)
    # Save JSON
    with open(args.out_json, "w", encoding="utf-8") as f:
        f.write(paper.model_dump_json(indent=2))
    # Render LaTeX
    render_latex(paper.model_dump(), args.journal, args.out_tex)

    print(f"✅ JSON: {args.out_json}")
    print(f"✅ LaTeX: {args.out_tex}")
    print(f"👉 Compile with: pdflatex -interaction=nonstopmode -output-directory out {args.out_tex}")

if __name__ == "__main__":
    main()
