/* =========================================================
   CHQ FDU POD FDE — data visualisation layer (v1.1)
   Every number traces back to the archive text or the
   benchmark it cites. Nothing is invented silently.
   ========================================================= */
(function () {
  "use strict";

  const charts = [];
  const INK = "#aab6cd";
  const INK3 = "#6f7d96";
  const CYAN = "#22e1ff";
  const VIOLET = "#8b5cf6";
  const ROSE = "#ff4d6d";
  const MINT = "#35e0a1";
  const AMBER = "#ffb545";
  const LINE = "rgba(120,146,190,.18)";
  const FONT = '"Space Grotesk","Noto Sans SC",sans-serif';

  function base() {
    return {
      backgroundColor: "transparent",
      textStyle: { fontFamily: FONT, color: INK },
      animationDuration: 900,
      animationEasing: "cubicOut",
      tooltip: {
        backgroundColor: "rgba(8,12,22,.94)",
        borderColor: "rgba(34,225,255,.35)",
        borderWidth: 1,
        textStyle: { color: "#e9eefb", fontSize: 12 },
        extraCssText: "backdrop-filter:blur(8px);border-radius:10px;padding:10px 12px;"
      }
    };
  }

  function mount(id, option) {
    const el = document.getElementById(id);
    if (!el) return null;
    if (!window.echarts) {
      el.innerHTML = '<div style="display:flex;height:100%;align-items:center;justify-content:center;color:#6f7d96;font-size:13px;text-align:center;padding:20px;line-height:1.7">图表需要联网加载 ECharts 渲染库<br/>正文与数据不受影响，全部结论已写在页面文字中</div>';
      return null;
    }
    const c = window.echarts.init(el, null, { renderer: "canvas" });
    c.setOption(Object.assign(base(), option));
    charts.push(c);
    return c;
  }

  /* =========================================================
     1) KPI 扭曲链 — 桑基
     ========================================================= */
  mount("vizKPI", {
    tooltip: Object.assign(base().tooltip, { trigger: "item", triggerOn: "mousemove" }),
    series: [{
      type: "sankey",
      left: 10, right: 118, top: 22, bottom: 16,
      nodeWidth: 12, nodeGap: 18, draggable: false,
      emphasis: { focus: "adjacency" },
      label: { color: "#dfe8f8", fontSize: 11.5, lineHeight: 15, fontFamily: '"Noto Sans SC",sans-serif' },
      lineStyle: { color: "gradient", curveness: 0.5, opacity: 0.3 },
      itemStyle: { borderWidth: 0, borderRadius: 3 },
      data: [
        { name: "顶层目标\n增长 50%", itemStyle: { color: "#8b5cf6" }, depth: 0 },
        { name: "市场部指标\n每月 3000 条", itemStyle: { color: "#7c5cff" }, depth: 1 },
        { name: "执行行为\n下载白皮书=意向", itemStyle: { color: CYAN }, depth: 2 },
        { name: "数据失真\n线索质量差", itemStyle: { color: ROSE }, depth: 3 },
        { name: "执行行为\n销售不填 CRM", itemStyle: { color: "#ff7a90" }, depth: 4 },
        { name: "表面需求\nAI 自动填 CRM", itemStyle: { color: AMBER }, depth: 5 },
        { name: "表面需求\n分析聊天记录", itemStyle: { color: AMBER }, depth: 5 },
        { name: "真实瓶颈\n激励错配·线索定义", itemStyle: { color: MINT }, depth: 4 },
        { name: "修正动作\n改定义·改 KPI", itemStyle: { color: "#0fb98a" }, depth: 5 },
        { name: "判决\n先修链条，不批 AI", itemStyle: { color: "#e9eefb" }, depth: 6, label: { position: "left" } }
      ],
      links: [
        { source: 0, target: 1, value: 50 },
        { source: 1, target: 2, value: 34 },
        { source: 2, target: 3, value: 30 },
        { source: 3, target: 4, value: 26 },
        { source: 4, target: 5, value: 14 },
        { source: 4, target: 6, value: 8 },
        { source: 0, target: 7, value: 20 },
        { source: 7, target: 8, value: 14 },
        { source: 3, target: 7, value: 10 },
        { source: 8, target: 9, value: 12 }
      ]
    }]
  });

  /* =========================================================
     2) BPO 真实 TCO
     ========================================================= */
  const tcoRows = [
    { name: "管理开销", v: 7.5, range: "5–10%" },
    { name: "QC / 返工", v: 8.5, range: "5–12%" },
    { name: "离职 / 重招", v: 10, range: "8–12%" },
    { name: "沟通 / 延迟", v: 7.5, range: "5–10%" }
  ];
  mount("vizTCO", {
    grid: { left: 100, right: 92, top: 46, bottom: 34 },
    xAxis: {
      type: "value", max: 13,
      axisLabel: { color: INK3, fontSize: 11, formatter: "{value}%" },
      splitLine: { lineStyle: { color: LINE } },
      axisLine: { lineStyle: { color: LINE } }
    },
    yAxis: {
      type: "category", inverse: true,
      data: tcoRows.map(r => r.name),
      axisLabel: { color: "#dfe8f8", fontSize: 12 },
      axisLine: { show: false }, axisTick: { show: false }
    },
    series: [{
      type: "bar", barWidth: 15,
      data: tcoRows.map(r => ({
        value: r.v,
        itemStyle: {
          borderRadius: [0, 8, 8, 0],
          color: {
            type: "linear", x: 0, x2: 1, y: 0, y2: 0,
            colorStops: [{ offset: 0, color: "rgba(34,225,255,.22)" }, { offset: 1, color: "rgba(34,225,255,.88)" }]
          }
        }
      })),
      label: {
        show: true, position: "right", distance: 8, align: "left",
        color: "#9fe7ff", fontSize: 11,
        formatter: p => tcoRows[p.dataIndex].range
      }
    }],
    graphic: [{
      type: "text", left: 20, top: 8,
      style: { text: "发票 = 100%　叠加后 →　真实 TCO = 150–200%", fill: "#ff9db0", fontSize: 12, fontWeight: 600 }
    }]
  });

  /* =========================================================
     3a) QA 案例 — 美元量级
     ========================================================= */
  mount("vizQA", {
    grid: { left: 68, right: 30, top: 40, bottom: 54 },
    xAxis: {
      type: "category", data: ["账面节省", "事故损失"],
      axisLabel: { color: "#cfd9ea", fontSize: 13, margin: 14 },
      axisLine: { lineStyle: { color: LINE } }, axisTick: { show: false }
    },
    yAxis: {
      type: "value", name: "万美元",
      nameTextStyle: { color: INK3, fontSize: 11, align: "left" },
      axisLabel: { color: INK3, fontSize: 11 },
      splitLine: { lineStyle: { color: LINE } }, axisLine: { show: false }
    },
    series: [{
      type: "bar", barWidth: 46,
      data: [
        { value: 120, itemStyle: { color: { type: "linear", x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: CYAN }, { offset: 1, color: "rgba(34,225,255,.12)" }] }, borderRadius: [8, 8, 0, 0] } },
        { value: 600, itemStyle: { color: { type: "linear", x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: ROSE }, { offset: 1, color: "rgba(255,77,109,.12)" }] }, borderRadius: [8, 8, 0, 0] } }
      ],
      label: { show: true, position: "top", color: "#fff", fontSize: 13, formatter: "{c}" }
    }]
  });

  /* =========================================================
     3b) Meta 案例 — 同比变化
     ========================================================= */
  mount("vizMeta", {
    grid: { left: 66, right: 30, top: 40, bottom: 54 },
    xAxis: {
      type: "category", data: ["代码变更量", "用户可用功能", "线上事故"],
      axisLabel: { color: "#cfd9ea", fontSize: 12.5, interval: 0, margin: 14, lineHeight: 16 },
      axisLine: { lineStyle: { color: LINE } }, axisTick: { show: false }
    },
    yAxis: {
      type: "value", name: "同比变化 %",
      nameTextStyle: { color: INK3, fontSize: 11, align: "left" },
      axisLabel: { color: INK3, fontSize: 11, formatter: "{value}" },
      splitLine: { lineStyle: { color: LINE } }, axisLine: { show: false }, max: 240
    },
    series: [{
      type: "bar", barWidth: 38,
      data: [
        { value: 220, itemStyle: { color: VIOLET, borderRadius: [6, 6, 0, 0], opacity: .9 } },
        { value: 36, itemStyle: { color: MINT, borderRadius: [6, 6, 0, 0], opacity: .9 } },
        { value: 40, itemStyle: { color: ROSE, borderRadius: [6, 6, 0, 0], opacity: .9 } }
      ],
      label: { show: true, position: "top", color: "#fff", fontSize: 12, formatter: p => "+" + p.value + "%" }
    }]
  });

  /* =========================================================
     4) ROI / ROF
     ========================================================= */
  mount("vizROI", {
    legend: { top: 8, left: 4, itemWidth: 12, itemHeight: 12, textStyle: { color: INK, fontSize: 12 } },
    grid: { left: 58, right: 58, top: 60, bottom: 46 },
    xAxis: {
      type: "category", data: ["第 3 月", "第 6 月", "第 12 月"],
      axisLabel: { color: "#cfd9ea", fontSize: 12 }, axisLine: { lineStyle: { color: LINE } }, axisTick: { show: false }
    },
    yAxis: [
      { type: "value", axisLabel: { color: INK3, fontSize: 11 }, splitLine: { lineStyle: { color: LINE } }, axisLine: { show: false } },
      { type: "value", min: 0, max: 100, axisLabel: { color: INK3, fontSize: 11 }, splitLine: { show: false }, axisLine: { show: false } }
    ],
    series: [
      {
        name: "ROI 可审计财务价值（万元）", type: "bar", barWidth: 30,
        itemStyle: {
          borderRadius: [6, 6, 0, 0],
          color: { type: "linear", x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: "rgba(34,225,255,.92)" }, { offset: 1, color: "rgba(34,225,255,.14)" }] }
        },
        label: { show: true, position: "top", color: "#9fe7ff", fontSize: 11 },
        data: [180, 520, 1450]
      },
      {
        name: "ROF 治理资产（指数）", type: "line", yAxisIndex: 1, smooth: true,
        symbol: "circle", symbolSize: 8,
        lineStyle: { width: 2, color: VIOLET, shadowBlur: 12, shadowColor: "rgba(139,92,246,.6)" },
        itemStyle: { color: VIOLET, borderColor: "#0a0e18", borderWidth: 2 },
        areaStyle: { color: { type: "linear", x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: "rgba(139,92,246,.26)" }, { offset: 1, color: "rgba(139,92,246,0)" }] } },
        label: { show: true, color: "#c4b1ff", fontSize: 11, position: "bottom" },
        data: [28, 56, 88]
      }
    ],
    graphic: [{ type: "text", right: 14, bottom: 10, style: { text: "示意基线 · 须以客户一手数据替换", fill: INK3, fontSize: 10.5 } }]
  });

  /* =========================================================
     5) 平替：三层 × 成熟度 版图（treemap）
     ========================================================= */
  const CATC = { os: CYAN, intl: VIOLET, cn: AMBER };
  const pts = [
    ["ProMoAI", 1, 52, "os"], ["PM4Py", 1, 86, "os"], ["Apromore Core", 1, 58, "os"],
    ["ProM 6", 1, 60, "os"], ["bupaR", 1, 55, "os"], ["Camunda 8", 1, 82, "os"],
    ["Flowable", 1, 70, "os"], ["n8n", 1, 80, "os"], ["Temporal", 1, 84, "os"],
    ["望繁信 数字北极星", 1, 68, "cn"], ["凡得 PROCESS X", 1, 72, "cn"],
    ["艺赛旗 iS-RPM", 1, 66, "cn"], ["金智维 K-APA", 1, 62, "cn"], ["弘玑 Cyclone", 1, 60, "cn"],
    ["Celonis", 1, 92, "intl"], ["SAP Signavio", 1, 88, "intl"], ["IBM Process Mining", 1, 85, "intl"],
    ["UiPath PM", 1, 80, "intl"], ["Power Automate PM", 1, 76, "intl"], ["Software AG ARIS", 1, 86, "intl"],
    ["Skan / KYP.ai", 1, 70, "intl"],

    ["OpenSPG", 2, 76, "os"], ["HugeGraph-AI", 2, 74, "os"], ["Neo4j LKG Builder", 2, 80, "os"],
    ["GraphRAG", 2, 78, "os"], ["LightRAG", 2, 82, "os"], ["TuGraph", 2, 80, "os"],
    ["NebulaGraph", 2, 82, "os"], ["GraphScope", 2, 72, "os"], ["Jena / Protégé", 2, 85, "os"],
    ["DeepKE", 2, 70, "os"],
    ["Palantir Ontology", 2, 93, "intl"], ["Fabric IQ Ontology", 2, 58, "intl"],
    ["Stardog", 2, 82, "intl"], ["TopBraid EDG", 2, 70, "intl"],
    ["海乂知 PlantData", 2, 66, "cn"], ["达观 KMS", 2, 64, "cn"], ["明略科技", 2, 62, "cn"],

    ["ContextForge", 3, 84, "os"], ["Coze Studio", 3, 74, "os"], ["Coze Loop", 3, 72, "os"],
    ["Dify", 3, 78, "os"], ["Bisheng 毕昇", 3, 72, "os"],
    ["阿里云百炼", 3, 76, "cn"], ["腾讯元器", 3, 70, "cn"], ["百度千帆", 3, 68, "cn"]
  ];
  const LAYERS = [
    { k: 1, name: "L1 · 流程层 → Process Studio" },
    { k: 2, name: "L2 · 语义层 → Context Studio" },
    { k: 3, name: "L3 · 平台层 → ICA / IEA" }
  ];
  const treeData = LAYERS.map(L => ({
    name: L.name,
    itemStyle: { color: "rgba(12,18,32,.55)", borderColor: "rgba(34,225,255,.22)", borderWidth: 1, gapWidth: 0 },
    children: pts.filter(p => p[1] === L.k).map(p => ({
      name: p[0],
      value: 30 + (p[2] - 40) * 0.42,
      itemStyle: { color: CATC[p[3]], opacity: 0.92, borderColor: "rgba(4,6,12,.85)", borderWidth: 1, gapWidth: 1 }
    }))
  }));

  mount("vizAlt", {
    tooltip: Object.assign(base().tooltip, {
      formatter: p => `<b>${p.name}</b><br/>成熟度评分：${Math.round((p.value - 30) / 0.42 + 40)} / 100（本文口径）<br/><span style="color:#8fa6c8">面积 ≈ 成熟度，颜色 = 来源</span>`
    }),
    series: [{
      type: "treemap",
      left: 6, right: 6, top: 30, bottom: 6,
      roam: false, nodeClick: false, breadcrumb: { show: false },
      leafDepth: 2,
      upperLabel: {
        show: true, height: 26, color: "#cfeeff", fontSize: 10.5,
        fontFamily: FONT, backgroundColor: "transparent", padding: [0, 4]
      },
      label: {
        show: true, color: "#ffffff", fontSize: 10, lineHeight: 12.5, fontWeight: 600,
        textBorderColor: "rgba(0,0,0,.5)", textBorderWidth: 2,
        fontFamily: '"Noto Sans SC",sans-serif', overflow: "truncate", padding: 2
      },
      itemStyle: { borderRadius: 3 },
      levels: [
        { itemStyle: { borderWidth: 0, gapWidth: 8, borderColor: "rgba(4,6,12,0)" }, upperLabel: { show: true } },
        { itemStyle: { borderWidth: 0, gapWidth: 1 } }
      ],
      data: treeData
    }]
  });

  /* ---------- resize ---------- */
  let rt = null;
  window.addEventListener("resize", () => {
    clearTimeout(rt);
    rt = setTimeout(() => charts.forEach(c => c && c.resize()), 160);
  });
  document.addEventListener("panel:show", () => setTimeout(() => charts.forEach(c => c && c.resize()), 60));
})();
