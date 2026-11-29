# -*- coding: utf-8 -*-
"""Robust parser: keeps every visible string, including naked text inside
div.box / div.card, so nothing is silently dropped."""
import glob, re, json
from bs4 import BeautifulSoup, NavigableString, Tag, Comment

SRC = glob.glob('/home/user/.doubao/agent_mode/workspace/.sessions/38456486183324418/attachments/<!DOCTYPE*')[0]
OUT = '/home/user/Doubao/chats/38456486183324418/chq-fdu-pod-site/_build/slides.json'

INLINE = {'strong', 'em', 'b', 'i', 'u', 'code', 'a', 'small', 'sup', 'sub', 'br', 'span', 'mark'}
VOID = {'br'}


def cls(el):
    return ' '.join(el.get('class', [])) if el.get('class') else ''


def norm(s):
    s = s.replace('\u00a0', ' ')
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n{2,}', '\n', s)
    return s.strip()


def txt(el):
    """Inline-aware text: no artificial line breaks between <strong>/<span>,
    only real <br> become newlines."""
    parts = []
    for node in el.descendants:
        if isinstance(node, Comment):
            continue
        if isinstance(node, NavigableString):
            parts.append(str(node))
        elif isinstance(node, Tag) and node.name == 'br':
            parts.append('\n')
    return norm(''.join(parts))


def walk(container, out):
    buf = []

    def flush():
        if buf:
            t = norm(''.join(buf))
            if t:
                out.append({'t': 'p', 'text': t})
        buf.clear()

    for ch in container.children:
        if isinstance(ch, Comment):
            continue
        if isinstance(ch, NavigableString):
            s = str(ch)
            if s.strip() == '':
                if buf:
                    buf.append(' ')
                continue
            buf.append(s)
            continue
        if not isinstance(ch, Tag):
            continue
        c = cls(ch)
        name = ch.name
        if 'slide-num' in c.split():
            continue
        if name in INLINE:
            if name == 'br':
                buf.append('\n')
            else:
                buf.append(ch.get_text())
            continue

        flush()
        if name in ('h1', 'h2', 'h3', 'h4'):
            out.append({'t': 'h', 'lvl': int(name[1]), 'text': txt(ch)})
        elif name == 'p':
            out.append({'t': 'p', 'text': txt(ch)})
        elif name in ('ul', 'ol'):
            out.append({'t': name, 'items': [txt(li) for li in ch.find_all('li')]})
        elif name == 'table':
            ths = ch.find_all('th')
            head = [txt(x) for x in ths] if ths else []
            rows = []
            for tr in ch.find_all('tr'):
                cells = [txt(td) for td in tr.find_all('td')]
                if cells:
                    rows.append(cells)
            out.append({'t': 'table', 'head': head, 'rows': rows})
        elif name == 'pre' or ('mono' in c.split() and name != 'span'):
            out.append({'t': 'code', 'text': ch.get_text('', strip=False).strip('\n')})
        elif 'box' in c.split() or any(x in c for x in ('box-warn', 'box-danger', 'box-success')):
            variant = 'info'
            if 'box-warn' in c:
                variant = 'warn'
            if 'box-danger' in c:
                variant = 'danger'
            if 'box-success' in c:
                variant = 'success'
            inner = []
            walk(ch, inner)
            if not inner:
                inner = [{'t': 'p', 'text': txt(ch)}]
            out.append({'t': 'box', 'v': variant, 'blocks': inner})
        elif 'card' in c.split():
            inner = []
            walk(ch, inner)
            out.append({'t': 'card', 'blocks': inner})
        elif 'grid-2' in c or 'grid-3' in c:
            cells = []
            for sub in ch.find_all('div', recursive=False):
                b = []
                walk(sub, b)
                cells.append({'blocks': b})
            if not cells:
                b = []
                walk(ch, b)
                cells = [{'blocks': b}]
            out.append({'t': 'grid', 'n': 2 if 'grid-2' in c else 3, 'cells': cells})
        elif 'divider' in c:
            out.append({'t': 'divider'})
        else:
            inner = []
            walk(ch, inner)
            if inner:
                out.extend(inner)
    flush()


def main():
    html = open(SRC, encoding='utf-8', errors='replace').read()
    soup = BeautifulSoup(html, 'lxml')
    slides = soup.select('div.slide')
    data = []
    for i, sl in enumerate(slides, 1):
        blocks = []
        walk(sl, blocks)
        data.append({'idx': i, 'class': cls(sl), 'blocks': blocks})
    json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print('slides', len(data), 'blocks', sum(len(s['blocks']) for s in data))
    # 空块检查
    empties = [(s['idx'], j, b) for s in data for j, b in enumerate(s['blocks'])
               if b['t'] in ('p', 'h') and not b.get('text')]
    print('empty blocks', len(empties))


main()
