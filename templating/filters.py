def latex_escape(s: str) -> str:
    if not s: return ""
    repl = {
      '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#', '_': r'\_',
      '{': r'\{', '}': r'\}', '~': r'\textasciitilde{}',
      '^': r'\textasciicircum{}', '\\': r'\textbackslash{}'
    }
    return ''.join(repl.get(c, c) for c in s)

def latex_path(s: str) -> str:
    return (s or "").replace('\\','/')
