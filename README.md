# AI-Research-Converter-docx-to-template
## Run

```bash
export HUGGING_FACE_HUB_TOKEN=hf_xxx
python -m cli.main sample.docx --hf-model-id deepseek-ai/DeepSeek-V3.2-Exp --out-json out/paper.json --out-tex out/main.tex --journal ieee
pdflatex -interaction=nonstopmode -output-directory out out/main.tex


---

# 10) Try it now

1) Put a real research **DOCX** as `sample.docx` in repo (or use your existing one).
2) Set token:
   ```bash
   export HUGGING_FACE_HUB_TOKEN=hf_************************
