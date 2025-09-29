import os, json, time, re
from typing import Optional
import requests
from pydantic import ValidationError
from core.schema import Paper

SYSTEM = "You are a scholarly document parser. Return ONLY valid JSON."
SCHEMA = r"""
JSON schema:

{
 "title": str,
 "authors": [{"name": str, "affiliation": str, "email": str}],
 "abstract": str,
 "keywords": [str],
 "sections": [{"heading": str, "level": int, "content": str}],
 "references": [{"id": str, "text": str}]
}

Rules:
- Do not invent data. Leave fields empty if missing.
- Provide heading 'level': 1 for top-level, 2 for subsection, etc.
- Put body text under the nearest section.
- References: if no id in text, set "id" = "" and keep the full citation in 'text'.
- Output must be a single JSON object. No code fences or commentary.
"""

class HFDeepSeekExtractor:
    def __init__(self, model_id: str = "deepseek-ai/DeepSeek-V3.2-Exp",
                 api_token_env: str = "HUGGING_FACE_HUB_TOKEN",
                 max_new_tokens: int = 2048, temperature: float = 0.2):
        self.model_id = model_id
        self.api_token = os.getenv(api_token_env)
        if not self.api_token:
            raise RuntimeError(f"Missing API token env var {api_token_env}")
        self.url = f"https://api-inference.huggingface.co/models/{model_id}"
        self.headers = {"Authorization": f"Bearer {self.api_token}"}
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature

    def _build_prompt(self, paper_text: str) -> str:
        return (
            f"{SYSTEM}\n{SCHEMA}\n"
            f"--- PAPER START ---\n{paper_text}\n--- PAPER END ---\n"
            "Return JSON now:"
        )

    @staticmethod
    def _extract_json_only(text: str) -> str:
        t = re.sub(r"^```json|```$", "", text.strip(), flags=re.MULTILINE)
        try:
            json.loads(t)
            return t
        except Exception:
            pass
        m = re.search(r"\{.*\}\s*$", t, flags=re.DOTALL)
        if not m:
            ms = re.findall(r"\{.*?\}", t, flags=re.DOTALL)
            if not ms:
                raise ValueError("No JSON object found in output")
            return ms[-1]
        return m.group(0)

    def _generate(self, prompt: str) -> str:
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": self.max_new_tokens,
                "temperature": self.temperature,
                "do_sample": self.temperature > 0,
                "return_full_text": False
            }
        }
        resp = requests.post(self.url, headers=self.headers, json=payload, timeout=180)
        if resp.status_code in (503, 524, 529):
            # model loading/queued – let caller retry
            raise RuntimeError(f"HF backend busy: {resp.status_code} {resp.text[:200]}")
        resp.raise_for_status()
        data = resp.json()
        if isinstance(data, list) and data and "generated_text" in data[0]:
            return data[0]["generated_text"]
        if isinstance(data, dict) and "generated_text" in data:
            return data["generated_text"]
        if isinstance(data, str):
            return data
        return json.dumps(data)

    def extract(self, paper_text: str, retries: int = 4, backoff: float = 1.5) -> Paper:
        prompt = self._build_prompt(paper_text[:120_000])  # safety truncate
        last_err: Optional[Exception] = None
        for attempt in range(retries):
            try:
                raw = self._generate(prompt)
                json_str = self._extract_json_only(raw)
                obj = json.loads(json_str)
                return Paper.model_validate(obj)
            except (json.JSONDecodeError, ValidationError, ValueError, RuntimeError) as e:
                last_err = e
                time.sleep(backoff * (attempt + 1))
                prompt += "\nYour last response was invalid. Return ONLY a valid JSON object per schema."
        raise last_err
