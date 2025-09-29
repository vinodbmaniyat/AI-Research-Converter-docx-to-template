from ingestion.docx_to_text import docx_to_text
from agent.hf_api_llm import HFDeepSeekExtractor
from core.schema import Paper

def extract_from_docx_via_hf(docx_path: str, model_id: str) -> Paper:
    text = docx_to_text(docx_path)
    return HFDeepSeekExtractor(model_id=model_id).extract(text)
