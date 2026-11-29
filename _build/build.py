# -*- coding: utf-8 -*-
import json, re, html, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import CHAPTERS, ALT, LAYER_META, COMBOS, GAPS, EPILOGUE_SLIDE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "_build", "slides.json"), encoding="utf-8"))
SMAP = {s["idx"]: s["blocks"] for s in D}

BRAND = "CHQ FDU POD FDE"
TAGLINE = "企业AI价值审计与治理"
SUB = "Enterprise AI Value Audit &amp; Governance"


def esc(t):
    return html.escape(str(t), quote=False)


def inline(t):
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`([^`]+)`", r'<span class="mono-i">\1</span>', t)
    t = re.sub(r"[ \t]*\n[ \t]*([。，、；：！？])", r"\1", t)
    t = t.replace("\n", "<br/>")
    return t


def cell(t):
    t = str(t)
    c = inline(t)
    if t.strip() in ("杀", "砍", "停", "处决", "不批"):
        return '<span class="kill">%s</span>' % inline(t)
    if t.strip() in ("保留", "转岗", "通过", "批", "做"):
        return '<span class="pass">%s</span>' % inline(t)
    return c


# ------------------------------------------------------------ blocks
def render_table(b):
    head = [h for h in b.get("head", []) if h.strip()]
    rows = b.get("rows", [])
    compact = bool(rows) and all(len((r[0] if r else "").strip()) <= 4 for r in rows)
    out = ['<div class="table-wrap"><table%s>' % (' class="tf"' if compact else "")]
    if head:
        out.append("<thead><tr>" + "".join("<th>%s</th>" % inline(h) for h in head) + "</tr></thead>")
    out.append("<tbody>")
    for r in rows:
        out.append("<tr>" + "".join("<td>%s</td>" % cell(x) for x in r) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def render_code(b, slide_idx, n):
    lines = []
    for ln in b["text"].split("\n"):
        st = ln.strip()
        e = esc(ln)
        if st.endswith("/"):
            lines.append('<span class="dir">%s</span>' % e)
        elif re.search(r"\.(md|xlsx|yaml|yml|json|csv|py|bat|ps1|spec|txt)$", st):
            lines.append('<span class="md">%s</span>' % e)
        else:
            lines.append(e)
    return ('<div class="code"><div class="bar"><i></i><i></i><i></i>'
            '<span>spec / file</span></div><pre>%s</pre></div>' % "\n".join(lines))


def render_box(b, slide_idx):
    v = b.get("v", "info")
    label = {"info": "结论", "warn": "边界", "danger": "风险", "success": "落地建议"}.get(v, "结论")
    inner = "".join(render_plain(x, slide_idx) for x in b.get("blocks", []))
    return '<div class="callout %s"><div class="ct">%s</div>%s</div>' % (v, label, inner)


def render_plain(b, slide_idx):
    t = b["t"]
    if t == "p":
        return "<p>%s</p>" % inline(b["text"])
    if t == "h":
        lv = b.get("lvl", 3)
        if lv >= 3:
            return '<p><strong>%s</strong></p>' % inline(b["text"])
        return "<p><strong>%s</strong></p>" % inline(b["text"])
    if t in ("ul", "ol"):
        cls = "list ordered" if t == "ol" else "list"
        return '<ul class="%s">%s</ul>' % (cls, "".join("<li>%s</li>" % inline(i) for i in b["items"]))
    if t == "box":
        return '<div class="callout %s">%s</div>' % (b.get("v", "info"), "".join(render_plain(x, slide_idx) for x in b.get("blocks", [])))
    if t == "table":
        return render_table(b)
    if t == "code":
        return render_code(b, slide_idx, 0)
    if t == "card":
        return '<div class="card">%s</div>' % "".join(render_plain(x, slide_idx) for x in b.get("blocks", []))
    if t == "grid":
        return '<div class="cards">%s</div>' % "".join(
            '<div class="card">%s</div>' % "".join(render_plain(y, slide_idx) for y in c.get("blocks", []))
            for c in b.get("cells", []))
    if t == "divider":
        return '<div style="height:1px;background:rgba(120,146,190,.16);margin:34px 0"></div>'
    return ""


# ------------------------------------------------------------ dialogue
SPEAK_RE = re.compile(r"^([^：:]{1,8})[：:]\s*(.+)$", re.S)
KEY_WORDS = ("我要说", "说白了", "本质", "真相", "根本不", "不该做", "宗教", "判决", "不算数", "没有意义")


def render_dialogue(slide_idx):
    box = None
    for b in SMAP[slide_idx]:
        if b["t"] == "box":
            box = b
            break
    if not box:
        return ""
    lines = [x.get("text", "") for x in box.get("blocks", []) if x.get("t") == "p"]
    out = ['<div class="h2" data-rv>原始视频文案（完整保留）</div>', '<div class="dialogue">']
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        m = SPEAK_RE.match(ln)
        is_key = any(k in ln for k in KEY_WORDS) and len(ln) < 90
        if m:
            who, say = m.group(1), m.group(2)
            cls = "line" + (" key" if is_key else "")
            out.append('<div class="%s"><div class="who">%s</div><div class="say">%s</div></div>'
                       % (cls, esc(who) + "：", inline(say)))
        else:
            cls = "line" + (" key" if is_key else "")
            out.append('<div class="%s"><div class="who">旁白</div><div class="say" style="background:transparent;border-style:dashed;color:#8f9cb3;font-weight:400">%s</div></div>'
                       % (cls.replace(" line", " line") if False else cls, inline(ln)))
    out.append("</div>")
    return "".join(out)


# ------------------------------------------------------------ insights
NUM_RE = re.compile(r"^\s*\d+\s*[\.、]\s*")


def render_insights(slide_idx):
    blocks = SMAP[slide_idx]
    out, pairs, boxes, pending = [], [], [], None
    for b in blocks:
        if b["t"] == "h":
            if b.get("lvl", 2) <= 2:
                out.append('<div class="h2" data-rv>%s</div>' % inline(b["text"]))
            else:
                pending = b["text"]
        elif b["t"] == "p":
            if pending:
                pairs.append((pending, b["text"]))
                pending = None
            else:
                out.append('<div class="prose" data-rv><p>%s</p></div>' % inline(b["text"]))
        elif b["t"] == "box":
            boxes.append(b)
        elif b["t"] == "divider":
            continue
        else:
            s2 = render_plain(b, slide_idx)
            if s2:
                out.append(s2)
    out.append('<div class="insights">')
    for i, (h, pp) in enumerate(pairs, 1):
        m = NUM_RE.match(h)
        prefix = m.group(0).strip() if m else ("%02d" % i)
        head = NUM_RE.sub("", h)
        out.append('<div class="insight" data-rv data-rv-d="%d"><div class="no">%s</div>'
                   '<h4>%s</h4><p>%s</p></div>' % (min(i, 4), esc(prefix), inline(head), inline(pp)))
    out.append("</div>")
    for b in boxes:
        out.append(render_box(b, slide_idx))
    return "".join(out)


# ------------------------------------------------------------ five layers
LAYER_NUM = {"第一层": "01", "第二层": "02", "第三层": "03", "第四层": "04", "第五层": "05"}


def render_layers(slide_idx):
    blocks = SMAP[slide_idx]
    tbl = None
    for b in blocks:
        if b["t"] == "table" and any("层级" in h for h in b.get("head", [])):
            tbl = b
            break
    if not tbl:
        return ""
    LEN = ["PRE-AUDIT", "FDE REDEFINED", "GOVERNANCE", "ROI / ROF", "ACCOUNTABILITY"]
    out = ['<div class="layers">']
    for i, r in enumerate(tbl["rows"]):
        num = LAYER_NUM.get(r[0].strip(), r[0].strip()[:2])
        dots = "".join('<i class="%s"></i>' % ("on" if j == i else "") for j in range(len(tbl["rows"])))
        out.append('<div class="layer"><div class="ln">%s</div><div><h4>%s</h4><p>%s</p></div>'
                   '<div class="len">%s</div><div class="steps">%s</div></div>'
                   % (esc(num), inline(r[1]), inline(r[2]), LEN[i] if i < len(LEN) else "", dots))
    out.append("</div>")
    return "".join(out)


# ------------------------------------------------------------ viz
def viz(id_, title, cap, tall=False):
    return ('<div class="viz" data-rv><div class="viz-head"><h4>%s</h4><span>interactive</span></div>'
            '<div class="viz-body%s"><div id="%s" class="echarts"></div></div>'
            '<div class="viz-cap">%s</div></div>') % (title, " tall" if tall else "", id_, cap)


VIZ = {
    "VIZ_KPI": viz("vizKPI", "KPI 扭曲链 · 从「增长 50%」到「AI 自动填 CRM」",
                   "每一个箭头都是一次真实的动作偏移。AI 被要求解决的，往往是这条链最末端那个假需求。", True),
    "VIZ_TCO": viz("vizTCO", "BPO 真实 TCO · 发票之外的四层成本",
                   "原文基准：发票 100%，叠加管理 5–10%、QC / 返工 5–12%、离职重招 8–12%、沟通延迟 5–10%，真实 TCO 落在 150–200%。柱高取区间中值，仅作结构示意。"),
    "VIZ_CASES": '<div class="viz-pair">%s%s</div>' % (
        viz("vizQA",
            "案例二 · QA 团队裁员：省 120 万，赔 600 万",
            "同一件事的两个数字，单位是万美元。左侧是账面省下的年度人力，右侧是一次数据事故的赔付与客户流失。",
            ),
        viz("vizMeta",
            "案例三 · Meta 项目：代码 +220%，功能只 +36%",
            "同期三项指标的同比变化（百分比）。代码变更量涨了 2.2 倍，用户可用功能只多三成，事故反而增加四成。",
            )),
    "VIZ_ROI": viz("vizROI", "ROI / ROF 双轨 · 财务科目与治理资产必须分开记",
                   "ROI 记在财务科目上，可审计、可对账；ROF 记在治理资产上，是本体、Spec、审计证据与复用单元。曲线为示意基线，必须用客户一手数据替换后才可对外。"),
}

VIZ["LEGEND"] = ('<div class="legend" data-rv><b>脱敏口径</b>'
                 '<span>A 集团 ＝ 某国际美妆集团</span><span>B 集团 ＝ 某大型车企（集团 + 中国区）</span>'
                 '<span>C 集团 ＝ 某大型饮用水企业</span>'
                 '<span>三家均为公开信息样本，以代号呈现；技术栈与系统名保留原样。</span></div>')



# ------------------------------------------------------------ alt chapter
def score_bar(v):
    return ('<div style="height:3px;background:rgba(120,146,190,.16);border-radius:2px;overflow:hidden;margin-top:12px">'
            '<i style="display:block;height:100%%;width:%d%%;background:linear-gradient(90deg,#22e1ff,#8b5cf6)"></i></div>' % v)


def render_alt_chapter():
    out = []
    # overview chart first
    out.append(viz("vizAlt", "三层覆盖 × 成熟度 · 46 个候选项目的版图",
                   "面积 ≈ 本文口径下的成熟度评分，颜色 = 来源（青＝开源、紫＝国际商业、橙＝国内厂商）。三层分区对应 Process Studio / Context Studio / ICA·IEA；能同时覆盖三层的只有 Palantir、Coze Studio、Bisheng 等少数，而覆盖单层的工具最成熟，却都不能单独成事。", tall=True))
    # layer tabs
    out.append('<div data-tabs class="alt">')
    out.append('<div class="tabs">')
    for i in (1, 2, 3):
        m = LAYER_META[i]
        on = " on" if i == 1 else ""
        out.append('<button class="tab%s" type="button">%s · %s</button>' % (on, m["name"], m["target"].split(" ")[0]))
    out.append('<button class="tab" type="button">组合方案</button>')
    out.append("</div>")

    for i in (1, 2, 3):
        m = LAYER_META[i]
        items = [a for a in ALT if a["layer"] == i]
        out.append('<div class="panel%s">' % (" on" if i == 1 else ""))
        out.append('<div class="callout"><div class="ct">这一层到底在要什么</div><p>%s</p>'
                   '<p style="color:#8f9cb3;font-size:.86rem">%s</p></div>' % (esc(m["ask"]), inline(m["verdict"])))
        out.append('<div class="cards">')
        for a in items:
            color = {"os": "#22e1ff", "intl": "#8b5cf6", "cn": "#ffb545"}[a["cat"]]
            out.append(
                '<div class="card">'
                '<div class="k" style="color:%s">%s</div>'
                '<span class="lic">%s</span>'
                '<h4><a href="%s" target="_blank" rel="noopener">%s</a></h4>'
                '<p>%s</p>'
                '<div class="foot">%s</div>%s</div>'
                % (color,
                   {"os": "OPEN SOURCE", "intl": "GLOBAL / COMMERCIAL", "cn": "CHINA / COMMERCIAL"}[a["cat"]],
                   esc(a["lic"]),
                   esc(a["url"]), esc(a["name"]), inline(a["note"]),
                   esc(a["url"].replace("https://", "")),
                   score_bar(a["score"])))
        out.append("</div></div>")

    # combos
    out.append('<div class="panel">')
    out.append('<div class="h2">三套可落地组合</div>')
    out.append('<div class="cards">')
    for c in COMBOS:
        parts = "".join('<li>%s</li>' % inline(p) for p in c["parts"])
        out.append(
            '<div class="card"><div class="k">COMBO %s</div><h4>%s</h4>'
            '<p style="margin-bottom:10px">%s</p><ul class="list" style="font-size:.84rem">%s</ul>'
            '<div class="foot">风险：%s</div></div>'
            % (c["tag"], esc(c["name"]), esc(c["who"]), parts, inline(c["risk"])))
    out.append("</div>")

    out.append('<div class="h2">替不掉的是什么</div>')
    out.append(render_table(dict(head=["维度", "IBM 有什么", "平替最好也只能做到", "结论"],
                                rows=[list(g) for g in GAPS])))
    out.append(
        '<div class="quote"><div class="qm">“</div>'
        '<p>开源给的是零件，我们需要的是三层共用一套事实的装配线，再加一套可复用资产。零件自己攒，十八个月内一定回到两张皮。</p>'
        '<cite>对「为什么不用便宜方案」的唯一诚实回答</cite></div>')
    out.append("</div>")

    # matrix + chart
    out.append('<div class="panel">')
    out.append('<div class="callout success"><div class="ct">选型口径</div>'
               '<p>不要按「三个产品找三个平替」去谈。三项能力是三层：流程抽取层、语义层、平台层。没有任何单一项目同时覆盖三层，替代必然是组合。</p></div>')

    out.append("</div>")
    out.append("</div>")  # /tabs
    return "".join(out)


# ------------------------------------------------------------ chapter render
def render_chapter(ch):
    out = []
    out.append('<section class="chapter" id="%s">' % ch["id"])
    out.append('<div class="wrap">')
    out.append('<div class="chapter-head" data-rv>')
    out.append('<div class="chapter-num">%s</div>' % ch["num"])
    out.append('<div><span class="chapter-cn">%s</span><h2 class="chapter-title">%s</h2>'
               '<p class="chapter-sub">%s</p></div>' % (esc(ch["cn"]), esc(ch["title"]), esc(ch["sub"])))
    out.append("</div>")

    for idx in ch["slides"]:
        blocks = SMAP[idx]

        # special: dialogue page
        if idx == 2:
            out.append(render_dialogue(2))
            continue

        if idx == 3:
            out.append(render_insights(3))
            continue

        # special: five layers page -> visual layers + rest
        if idx == 4:
            out.append(render_layers(4))
            for b in blocks:
                if b["t"] == "table":
                    continue
                if b["t"] == "h":
                    out.append('<div class="h2" data-rv>%s</div>' % inline(b["text"]))
                elif b["t"] == "box":
                    out.append(render_box(b, idx))
                elif b["t"] == "p":
                    out.append('<div class="prose" data-rv><p class="lead-p">%s</p></div>' % inline(b["text"]))
                else:
                    s = render_plain(b, idx)
                    if s:
                        out.append(s)
            continue

        for b in blocks:
            t = b["t"]
            if t == "h":
                lv = b.get("lvl", 2)
                if lv == 1:
                    out.append('<h2 class="h2" data-rv>%s</h2>' % inline(b["text"]))
                elif lv == 2:
                    out.append('<h2 class="h2" data-rv>%s</h2>' % inline(b["text"]))
                else:
                    out.append('<div class="h3" data-rv>%s</div>' % inline(b["text"]))
            elif t == "p":
                lead = " lead-p" if len(b["text"]) < 120 and idx in (3,) else ""
                out.append('<div class="prose" data-rv><p class="%s">%s</p></div>' % (lead.strip(), inline(b["text"])))
            elif t in ("ul", "ol"):
                cls = "list ordered" if t == "ol" else "list"
                out.append('<ul class="%s" data-rv>%s</ul>' % (cls, "".join("<li>%s</li>" % inline(i) for i in b["items"])))
            elif t == "table":
                out.append('<div data-rv>%s</div>' % render_table(b))
            elif t == "box":
                out.append(render_box(b, idx))
            elif t == "code":
                out.append(render_code(b, idx, 0))
            elif t == "divider":
                out.append('<div style="height:1px;background:rgba(120,146,190,.16);margin:34px 0"></div>')
            else:
                s = render_plain(b, idx)
                if s:
                    out.append(s)

        # after hooks
        key = ch["after"].get(idx)
        if key:
            if key == "VIZ_ALT":
                pass
            else:
                out.append(VIZ[key])

    if ch["id"] == "alt":
        out.append(render_alt_chapter())

    out.append("</div></section>")
    return "".join(out)


# ------------------------------------------------------------ hero
def hero():
    s1 = SMAP[1]
    title = next((b["text"] for b in s1 if b["t"] == "h"), TAGLINE)
    meta = [b["text"].strip() for b in s1 if b["t"] == "p" and b["text"].strip()][:4]
    metas = "".join('<span>%s</span>' % esc(m.replace("\n", " ")) for m in meta)

    logo = '''<svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <path d="M20 2.5 34.5 10.5v19L20 37.5 5.5 29.5v-19z" stroke="#22e1ff" stroke-width="1.2" opacity=".55"/>
      <path d="M20 8 29 13v10l-9 5.5-9-5.5V13z" stroke="#8b5cf6" stroke-width="1.2" opacity=".7"/>
      <path d="M20 13v14M14 17l6 3.5 6-3.5" stroke="#22e1ff" stroke-width="1"/>
      <circle cx="20" cy="20" r="2" fill="#22e1ff"/>
    </svg>'''

    return '''
<header class="hero" id="hero">
  <canvas id="heroCanvas"></canvas>
  <div class="wrap">
    <div class="kicker" data-rv><i></i>CHQ · FDU · POD · FDE</div>
    <div>
      <h1 class="display" data-rv>%(title)s<div class="sub">不是「AI 能做什么」，<br/>而是「哪些事根本不该做」。</div></h1>
    </div>
    <p class="lede" data-rv data-rv-d="1">一份完整的价值审计档案：从一段真实售前对话里的荒诞现场，到五层重构、八个启动模块、三个反面案例、三份可交付 Case、九个资产包，再到一项三层能力的平替调研。所有正文逐字保留，所有判断标明出处。</p>
    <div class="hero-stats" data-rv data-rv-d="2">
      <div class="st"><div class="n"><span data-count="600" data-dec="0">600</span><small>万美元</small></div><div class="k">裁掉 12 人 QA 团队后的一次事故损失</div></div>
      <div class="st"><div class="n"><span data-count="400" data-dec="0">400</span><small>+</small></div><div class="k">亚太 BPO 替代清单上的人数</div></div>
      <div class="st"><div class="n"><span data-count="12" data-dec="0">12</span><small>位</small></div><div class="k">采购域 FDE Pod 的能力单元</div></div>
      <div class="st"><div class="n"><span data-count="5" data-dec="0">5</span><small>层</small></div><div class="k">从杀工作到立责任的重构框架</div></div>
    </div>
    <div class="hero-meta" data-rv data-rv-d="3">%(metas)s</div>
    <div class="scrollhint" data-rv data-rv-d="3"><span class="bar"></span>SCROLL TO AUDIT</div>
  </div>
</header>''' % dict(title=esc(title).replace("审计与治理", '<br class="m"/>审计与治理'), lede="", metas=metas)


# ------------------------------------------------------------ epilogue
def epilogue():
    blocks = SMAP[EPILOGUE_SLIDE]
    body = "".join(render_plain(b, EPILOGUE_SLIDE) for b in blocks if b["t"] != "h")
    return '''
<section class="chapter" id="end">
  <div class="wrap">
    <div class="chapter-head" data-rv>
      <div class="chapter-num">11</div>
      <div><span class="chapter-cn">VERDICT · 全文完</span><h2 class="chapter-title">全部正文，一句不少</h2>
      <p class="chapter-sub">以下为归档原文结尾</p></div>
    </div>
    <div class="prose" data-rv>%s</div>
    <div class="quote" data-rv><div class="qm">“</div>
      <p>FDE 不缺商机，缺的是替买方审计「该做什么、不该做什么、做完算不算数」的那个人。</p>
      <cite>CHQ · FDU POD FDE</cite></div>
    <div style="margin-top:46px" data-rv>
      <a class="nav-cta" href="#hero" style="display:inline-block">回到顶部 ↑</a>
      <a class="nav-cta" href="#alt" style="display:inline-block;margin-left:10px">看平替调研</a>
    </div>
  </div>
</section>''' % body


# ------------------------------------------------------------ page
NAV = [("scene", "现场"), ("frame", "五层"), ("kit", "启动包"), ("proof", "三案"),
       ("cases", "Case"), ("assets", "资产包"), ("alt", "平替")]


def page():
    nav = "".join('<a href="#%s">%s</a>' % (i, n) for i, n in NAV)
    chapters = "".join(render_chapter(c) for c in CHAPTERS)
    doc = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"/>
<title>%(brand)s · %(tagline)s</title>
<meta name="description" content="企业 AI 价值审计与治理：从一段真实售前对话，到五层重构、启动包 v0.1、三个反面案例、三份 Case、九个资产包，以及 IBM 三大能力的三层平替调研。"/>
<meta name="author" content="CHQ"/>
<meta property="og:title" content="%(brand)s · %(tagline)s"/>
<meta property="og:description" content="不是 AI 能做什么，而是哪些事根本不该做。逐字保留的价值审计档案。"/>
<meta property="og:type" content="website"/>
<meta name="theme-color" content="#04060c"/>
<link rel="icon" href="data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%%3E%%3Cpath d='M20 3 34 10.5v19L20 37 6 29.5v-19z' stroke='%%2322e1ff' stroke-width='1.4' fill='none'/%%3E%%3Ccircle cx='20' cy='20' r='3' fill='%%2322e1ff'/%%3E%%3C/svg%%3E"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Noto+Sans+SC:wght@300;400;500;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="assets/css/main.css"/>
</head>
<body>
<div class="progress" id="progress"></div>
<div class="cursor-glow" id="cursorGlow"></div>
<div class="rail l"></div><div class="rail r"></div>

<div class="topbar" id="topbar">
  <div class="wrap">
    <a class="mark" href="#hero">%(logo)s<b>CHQ</b><span>FDU · POD · FDE</span></a>
    <nav class="navlinks">%(nav)s</nav>
    <a class="nav-cta" href="#alt">平替调研 →</a>
    <button class="burger" id="navToggle" aria-label="展开章节导航"><i></i><i></i><i></i></button>
  </div>
</div>

%(hero)s

<section class="section" id="manifesto">
  <div class="wrap">
    <div class="h2" data-rv>这份材料在回答一个问题</div>
    <div class="prose" data-rv>
      <p class="lead-p">当所有人都在证明「AI 能做这件事」的时候，买方企业真正需要有人告诉他：<span class="hl">这件事到底该不该做，做完算不算数。</span></p>
      <p>FDE 本身已经不算稀缺商机。AWS 砸 10 亿美元建 FDE 团队，OpenAI 投入 40 亿美元成立专项部署公司，火山引擎 2026 年专门成立 FDE 团队并与安永结盟。但 FDE 的繁荣恰恰暴露了一个更大的缺口：没有人替买方企业审计「FDE 进来之后该做什么、不该做什么、做完之后算不算数」。</p>
      <p>下面这一整套，就是那个缺口的一份完整施工图。</p>
    </div>
    <div class="stat-grid" data-rv>
      <div class="stat"><div class="v">10<small style="color:#22e1ff">亿美元</small></div><div class="l">AWS 投入 FDE 团队</div><div class="note">说明 FDE 已是巨头的标配动作</div></div>
      <div class="stat"><div class="v">40<small style="color:#22e1ff">亿美元</small></div><div class="l">OpenAI 专项部署公司</div><div class="note">部署能力被产品化前的军备竞赛</div></div>
      <div class="stat"><div class="v">0</div><div class="l">替买方做审计的人</div><div class="note">整份材料真正要填的那个位置</div></div>
    </div>
  </div>
</section>

%(chapters)s
%(epilogue)s

<footer class="footer">
  <div class="wrap">
    <div class="mark" style="margin-bottom:26px">%(logo)s<b style="font-size:1rem">CHQ</b><span>FDU · POD · FDE</span></div>
    <p class="big">零件可以买，<br/>装配线必须自己懂。</p>
    <div class="prose"><p style="color:#8f9cb3">本页为单文件静态站点，可直接托管于 GitHub Pages。正文逐字取自归档材料，图表与调研结论均标注口径与不确定性。为对外发布，第三方厂商与合作机构名称已按商务口径脱敏；案例主体名称源自公开信息，对外引用前请再按合同口径复核。</p></div>
    <div class="row">
      <span>© <span id="year">2026</span> CHQ · FDU POD FDE</span>
      <span>Enterprise AI Value Audit &amp; Governance</span>
      <span><a href="#hero">Back to top</a></span>
    </div>
  </div>
</footer>

<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js"></script>
<script src="assets/js/app.js"></script>
<script src="assets/js/viz.js"></script>
</body>
</html>''' % dict(brand=esc(BRAND), tagline=esc(TAGLINE), logo=logo_svg(), nav=nav,
                  hero=hero(), chapters=chapters, epilogue=epilogue())

    # hero() returns its own %-formatted string already
    return doc


def logo_svg():
    return '''<svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <path d="M20 2.5 34.5 10.5v19L20 37.5 5.5 29.5v-19z" stroke="#22e1ff" stroke-width="1.2" opacity=".55"/>
      <path d="M20 8 29 13v10l-9 5.5-9-5.5V13z" stroke="#8b5cf6" stroke-width="1.2" opacity=".7"/>
      <path d="M20 13v14M14 17l6 3.5 6-3.5" stroke="#22e1ff" stroke-width="1"/>
      <circle cx="20" cy="20" r="2" fill="#22e1ff"/>
    </svg>'''


if __name__ == "__main__":
    out = page()
    for a, b2 in (("火山引擎", "某国内云厂商"), ("安永", "某国际咨询机构"),
                  ("不是大众，不是大众中国范围", "不是德国总部，不是中国范围"),
                  ("一汽-大众", "B 集团"), ("沃尔夫斯堡", "集团德国总部"),
                  ("大众中国CHO Martin Hofmann", "B 集团中国区 CHO"), ("欧莱雅", "A 集团"),
                  ("农夫山泉", "C 集团"), ("联想", "某大型科技企业"),
                  ("大众", "B 集团"), ("B 集团集团", "B 集团"), ("LOREAL", "CLIENT_A"), ("VW_", "CLIENT_B_")):
        out = out.replace(a, b2)
    p = os.path.join(ROOT, "index.html")
    open(p, "w", encoding="utf-8").write(out)
    print("written", p, len(out), "bytes")
