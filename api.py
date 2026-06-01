import os
from pathlib import Path

try:
    from flask import Flask, Response, abort
except ImportError:
    print("Flask n'est pas installe. Installe-le avec : pip install flask")
    exit(1)

BASE_DIR = Path(__file__).parent
app = Flask(__name__)

HTML_STYLES = """
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: 'Segoe UI', 'SF Mono', 'Consolas', monospace;
    background: #2b2b2b;
    color: #d4d4d4;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }
  .title-bar {
    background: #1e1e1e;
    padding: 10px 20px;
    display: flex;
    align-items: center;
    gap: 12px;
    border-bottom: 1px solid #3c3c3c;
    user-select: none;
  }
  .title-bar .dots { display: flex; gap: 8px; }
  .title-bar .dot {
    width: 12px; height: 12px;
    border-radius: 50%;
  }
  .title-bar .dot.r { background: #ff5f56; }
  .title-bar .dot.y { background: #ffbd2e; }
  .title-bar .dot.g { background: #27c93f; }
  .title-bar .filename {
    color: #999;
    font-size: 13px;
    font-family: 'Segoe UI', sans-serif;
  }
  .editor {
    flex: 1;
    padding: 24px 28px;
    font-size: 14px;
    line-height: 1.7;
    white-space: pre-wrap;
    word-wrap: break-word;
    outline: none;
    background: #1e1e1e;
    margin: 16px;
    border-radius: 8px;
    border: 1px solid #3c3c3c;
    box-shadow: 0 8px 32px rgba(0,0,0,0.3);
  }
  .editor .line-num {
    display: inline-block;
    width: 40px;
    color: #555;
    text-align: right;
    margin-right: 20px;
    user-select: none;
  }
  .empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    flex: 1;
    color: #666;
    gap: 12px;
  }
  .empty-state .icon { font-size: 48px; opacity: 0.4; }
  .empty-state p { font-size: 15px; }
  nav.breadcrumb {
    background: #1e1e1e;
    padding: 8px 20px;
    border-bottom: 1px solid #3c3c3c;
    font-size: 13px;
    font-family: 'Segoe UI', sans-serif;
  }
  nav.breadcrumb a { color: #569cd6; text-decoration: none; }
  nav.breadcrumb a:hover { text-decoration: underline; }
  nav.breadcrumb span { color: #888; }
</style>
"""

def render_notepad(filename, content, letter):
    lines = content.split('\n') if content else ['']
    line_html = ''
    for i, line_content in enumerate(lines, 1):
        escaped = line_content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        line_html += f'<div><span class="line-num">{i}</span>{escaped}</div>'

    page = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{filename} - dx-api</title>
  {HTML_STYLES}
</head>
<body>
  <div class="title-bar">
    <div class="dots">
      <span class="dot r"></span>
      <span class="dot y"></span>
      <span class="dot g"></span>
    </div>
    <span class="filename">{filename} &mdash; {letter}/</span>
  </div>
  <nav class="breadcrumb">
    <a href="/">~/dx-api</a> <span>/</span> <a href="/{letter}/">{letter}/</a> <span>/</span> {filename}
  </nav>
  <div class="editor">{line_html}</div>
</body>
</html>"""
    return page

def render_dir_listing(path, title, parent_link="/", filter_func=None, strip_ext=None):
    items = sorted(os.listdir(path))
    if filter_func:
        items = [i for i in items if filter_func(path / i)]
    rows = ''
    for item in items:
        full = Path(path) / item
        is_dir = full.is_dir()
        icon = '&#128193;' if is_dir else '&#128196;'
        display = item
        link = item
        if not is_dir and strip_ext:
            base, ext = os.path.splitext(item)
            if ext == strip_ext:
                display = base
                link = base
        link += '/' if is_dir else ''
        rows += f'<tr><td style="width:30px">{icon}</td><td><a href="{link}">{display}</a></td></tr>'

    if not rows:
        rows = '<tr><td colspan="2" style="color:#666;text-align:center;padding:2rem;">Dossier vide</td></tr>'

    page = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} - dx-api</title>
  {HTML_STYLES}
  <style>
    table {{ width:100%; border-collapse: collapse; font-family:'Segoe UI',sans-serif; }}
    td {{ padding: 8px 12px; border-bottom: 1px solid #2d2d2d; }}
    tr:hover td {{ background: #2a2d2e; }}
    a {{ color: #569cd6; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .editor {{ padding: 8px 16px; }}
  </style>
</head>
<body>
  <div class="title-bar">
    <div class="dots">
      <span class="dot r"></span>
      <span class="dot y"></span>
      <span class="dot g"></span>
    </div>
    <span class="filename">{title}</span>
  </div>
  <nav class="breadcrumb">
    <a href="/">~/dx-api</a> <span>/</span> {title.split('/')[-1] if '/' in title else ''}
  </nav>
  <div class="editor"><table>{rows}</table></div>
</body>
</html>"""
    return page

@app.route('/')
def root():
    rows = ''
    for letter in 'abcdefghijklmnopqrstuvwxyz':
        if (BASE_DIR / letter).is_dir():
            rows += f'<tr><td style="width:30px">&#128193;</td><td><a href="/{letter}/">{letter}</a></td></tr>'
    page = f"""<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>dx-api</title>{HTML_STYLES}
<style>table{{width:100%;border-collapse:collapse;font-family:'Segoe UI',sans-serif}}td{{padding:8px 12px;border-bottom:1px solid #2d2d2d}}tr:hover td{{background:#2a2d2e}}a{{color:#569cd6;text-decoration:none}}a:hover{{text-decoration:underline}}.editor{{padding:8px 16px}}</style>
</head><body>
<div class="title-bar"><div class="dots"><span class="dot r"></span><span class="dot y"></span><span class="dot g"></span></div><span class="filename">dx-api</span></div>
<div class="editor"><table>{rows}</table></div>
</body></html>"""
    return page

@app.route('/<letter>/')
def letter_folder(letter):
    letter_path = BASE_DIR / letter
    if not letter_path.is_dir():
        abort(404)
    return render_dir_listing(letter_path, f'dx-api/{letter}/', parent_link='/', strip_ext='.txt')

@app.route('/<letter>/<name>')
def show_file(letter, name):
    letter_path = BASE_DIR / letter
    if not letter_path.is_dir():
        abort(404)
    safe_name = Path(name).name
    filepath = letter_path / f'{safe_name}.txt'
    if not filepath.is_file():
        abort(404)
    content = filepath.read_text(encoding='utf-8')
    return render_notepad(f'{safe_name}.txt', content, letter)

if __name__ == '__main__':
    print("""
  +----------------------------+
  |    dx-api  ready           |
  +----------------------------+
    """)
    print(f"  Local   : http://127.0.0.1:5050")
    print(f"  Reseau  : http://<votre-ip>:5050")
    print(f"\n  Ex: http://127.0.0.1:5050/a/armony")
    print()
    app.run(host='0.0.0.0', port=5050, debug=False)
