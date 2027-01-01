#!/usr/bin/env python3
"""Build a local approximation of the Jekyll site with Python and Pandoc."""
from pathlib import Path
import re, shutil, subprocess
root = Path(__file__).resolve().parents[1]
out = root / 'preview' / 'put-the-eels-back-in-ely'
if out.exists(): shutil.rmtree(out)
out.mkdir(parents=True)
shutil.copytree(root / 'assets', out / 'assets')
shutil.copytree(root / 'data', out / 'data')
base = '/put-the-eels-back-in-ely'
def front(path):
    data = path.read_text()
    match = re.match(r'^---\n(.*?)\n---\n(.*)', data, re.S)
    if not match: return {}, data
    meta = dict(line.split(': ', 1) for line in match[1].splitlines() if ': ' in line)
    return meta, match[2]
def markdown(name):
    source = (root / 'content' / (name + '.md')).read_text()
    source = re.sub(r"{{ '([^']+)' \| relative_url }}", lambda m: base + m[1], source)
    return subprocess.check_output(['pandoc', '-f', 'markdown', '-t', 'html5'], input=source, text=True)
def render(text, meta):
    text = re.sub(r'{% if site.campaign_email.*?{% endif %}', '', text, flags=re.S)
    text = re.sub(r'{% capture (\w+) %}{% include_relative content/([\w-]+)\.md %}{% endcapture %}{{ \1 \| markdownify }}', lambda m: markdown(m[2]), text)
    text = re.sub(r"{{ '([^']+)' \| relative_url }}", lambda m: base + m[1], text)
    text = text.replace('{{ page.title }}', meta.get('title', '')).replace('{{ page.kicker }}', meta.get('kicker', ''))
    text = text.replace('{{ site.title }}', 'Put the eels back in Ely').replace('{{ page.description | default: site.description }}', 'A community campaign for a healthier River Great Ouse in Ely.')
    text = re.sub(r'{% if page.title %}(.*?){% endif %}', lambda m: m[1] if meta.get('title') else '', text)
    return text
layout = front(root / '_layouts/default.html')[1]
page_layout = front(root / '_layouts/page.html')[1]
for name in ['index', 'about', 'history', 'how-we-got-here', 'eels', 'help', 'news', 'evidence', 'progress', 'map']:
    meta, body = front(root / (name + '.html'))
    content = render(body, meta)
    if meta.get('layout') == 'page': content = render(page_layout.replace('{{ content }}', content), meta)
    html = render(layout.replace('{{ content }}', content), meta)
    target = out / ('index.html' if name == 'index' else name + '/index.html')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html)
print('Preview built at', out)
