# Engangs-uttrekk av menydata fra gamle Enfold-sider -> JSON
import re, json, sys, html
def clean(s):
    s = re.sub(r'<br\s*/?>', '\n', s); s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s); s = re.sub(r'[ \t ]+', ' ', s)
    return '\n'.join(l.strip() for l in s.split('\n') if l.strip())
def run(path):
    t = open(path, encoding='utf-8').read()
    t = t[t.find('<main'):t.find('</main>')] if '<main' in t else t
    toks = re.finditer(r"<h([1-4])[^>]*>(.*?)</h\1>|<div class='av-catalogue-item[^']*'>(.*?)</li>", t, re.S)
    out = []; cur = None; group = None
    for m in toks:
        if m.group(1):
            txt = clean(m.group(2))
            if not txt: continue
            if m.group(1) == '1': group = txt; cur = None; continue
            cur = {'group': group, 'title': txt, 'items': []}; out.append(cur)
        else:
            b = m.group(3)
            ti = clean(re.search(r"av-catalogue-title'>(.*?)</div>", b, re.S).group(1))
            pr = re.search(r"av-catalogue-price'>(.*?)</div>", b, re.S); pr = clean(pr.group(1)) if pr else ''
            co = re.search(r'av-catalogue-content">(.*)', b, re.S); co = clean(co.group(1)) if co else ''
            if cur is None: cur = {'group': group, 'title': group, 'items': []}; out.append(cur)
            cur['items'].append({'name': ti, 'price': pr, 'desc': co})
    return out
json.dump([x for x in run(sys.argv[1]) if x['items']], open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
