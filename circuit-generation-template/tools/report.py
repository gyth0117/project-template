"""电路仿真 + 优化报告生成器（单文件 HTML，浏览器双击打开即可看）。

完全不改现有工具链：读 existing files（opt_log.csv / opt_result.json / 已跑仿真）
出一份报告，包含：
  ① 顶部：指标卡（R1/Rd/Vgs/Vds/增益/带宽/饱和区 ✓✗）
  ② 左侧：schemdraw 带标注原理图 SVG（元件值 + 节点电压 + MOS 工作区直接画在旁边）
  ③ 右上：AC Bode 图（ECharts，对数坐标 + -3dB 水平线 + @1kHz 标记）
  ④ 右下：优化收敛曲线（ECharts，双 Y 轴：增益 dB + R1/Rd 随迭代变化）
  ⑤ 底部：迭代日志表格（前 50 行，可搜索）

用法：
  1) 单步（给定 R1/Rd → 仿真 + 出报告）：见 tools/run_iteration_report.py
  2) 优化结束后（读 simulations/opt_result.json + simulations/opt_log.csv → 出报告）
     ：调用 generate_report_from_opt_results(...)

运行：uv run python tools\report.py  (自测，用优化后的 BSS138W 结果)
"""
import csv
import json
import os
import sys
import numpy as np
import base64
from datetime import datetime

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJ_ROOT)

# ⚠ 环境初始化必须在 import skidl 之前（通过 example_amp_skidl 间接引入 skidl 时也会触发）
from tools._envinit import setup_env  # noqa: E402
setup_env()

from circuits.spice_utils import (
    export_spice, run_ngspice, split_simulations, parse_rawfile,
)
from circuits.example_amp_skidl import build_example_amp_skidl, simulate
from tools.schemdraw_annotated import draw_cs_amp_annotated

# ECharts 通过 CDN 加载（开网络），也可以 offline 模式下把 echarts.min.js 下载下来内联 base64
ECHARTS_CDN = "https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"


# ======================================================================
# 1. 指标：运行一次仿真得到 DC 节点 + AC 频响（不用优化）
# ======================================================================
def evaluate_once(r1: float, rd: float) -> tuple[dict, str, str]:
    """返回 (simulate_result_dict, bode_data_json_strings, svg_path)。"""
    import tempfile
    work_dir = tempfile.mkdtemp(prefix="report_sim_")

    # 仿真（返回指标）
    result = simulate(r1=r1, rd=rd, iter_id=1, log=True, work_dir=work_dir)

    # 重新从 work_dir 取 ac raw 做 Bode 数据（因为 simulate 的 raw 没返回）
    circ = build_example_amp_skidl(r1=r1, rd=rd)
    spice_path = os.path.join(work_dir, "sim.sp")
    export_spice(circ, spice_path)
    op_path, ac_path = split_simulations(spice_path)
    run_ngspice(op_path); run_ngspice(ac_path)

    # AC raw 数据 → (freq array, mag array)
    ac_raw = os.path.splitext(ac_path)[0] + ".raw"
    ac_data, _ = parse_rawfile(ac_raw)
    freq = None; mag = None
    if ac_data:
        bl = {k.lower(): ac_data[k] for k in ac_data}
        if "frequency" in bl and "v(out)" in bl:
            freq = np.asarray(bl["frequency"]).ravel().real.tolist()
            mag = (20 * np.log10(np.abs(np.asarray(bl["v(out)"]).ravel()))).tolist()

    # 原理图 SVG
    svg_path, _png = draw_cs_amp_annotated(
        r1=r1, rd=rd,
        v_gate=result["v_gate"], v_drain=result["v_drain"],
        v_src=result["v_src"],
        vgs=result["vgs"], vds=result["vds"], sat_ok=result["sat_ok"],
        gain_1k=result["gain_1k"],
        title=f"BSS138W CS Amp  R1={r1/1e3:.2f}kΩ  Rd={rd/1e3:.2f}kΩ",
    )
    return result, json.dumps(freq or []), json.dumps(mag or []), svg_path


# ======================================================================
# 2. 收敛曲线数据：读 opt_log.csv
# ======================================================================
def load_convergence_csv(log_csv: str) -> dict:
    """读 opt_log.csv 返回画收敛图用的数组。"""
    if not os.path.exists(log_csv):
        return {"iters": [], "r1s": [], "rds": [], "gains_db": [],
                "gains_vv": [], "sat_ok": [], "rows": []}

    with open(log_csv, newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        iters, r1s, rds, gains_db, gains_vv, sat_ok, rows = [], [], [], [], [], [], []
        for row in reader:
            if not row: continue
            try:
                # 表头（CSV_HEADER）：iter,r1,rd,v_vdd,v_gate,v_drain,v_src,v_out,vgs,vds,sat_ok,gain_1k,gain_db,f_minus3db,ret_op,ret_ac
                it = int(row[0]); r1 = float(row[1]); rd = float(row[2])
                g_db = float(row[12]) if row[12] else 0.0
                g_vv = float(row[11]) if row[11] else 0.0
                sat = int(row[10]) if row[10] else 0
                iters.append(it); r1s.append(r1 / 1e3); rds.append(rd / 1e3)
                gains_db.append(g_db); gains_vv.append(g_vv); sat_ok.append(sat)
                rows.append([it, f"{r1/1e3:.2f}k", f"{rd/1e3:.2f}k",
                             f"{g_vv:.2f}", f"{g_db:.2f} dB",
                             "✓" if sat else "✗"])
            except (ValueError, IndexError):
                continue
    return {"iters": iters, "r1s": r1s, "rds": rds,
            "gains_db": gains_db, "gains_vv": gains_vv,
            "sat_ok": sat_ok, "rows": rows}


# ======================================================================
# 3. 主函数：组装 HTML
# ======================================================================
def generate_report(
    r1: float, rd: float,
    title: str = "电路仿真与优化报告",
    out_html: str | None = None,
    sim_result: dict | None = None,
    opt_log_csv: str | None = None,
    opt_result_json: str | None = None,
) -> str:
    """生成 self-contained HTML 报告并返回文件路径。

    参数：
        r1, rd           : 当前/最优参数
        title            : 报告标题
        out_html         : 输出路径；None = simulations/report.html
        sim_result       : 若已跑过仿真，直接传 simulate() 的结果；None 会自动跑一遍
        opt_log_csv      : 优化迭代日志 CSV 路径；None 则收敛图显示"无优化历史"
        opt_result_json  : opt_result.json 路径；None 则顶部对比卡片不显示
    """
    if out_html is None:
        out_html = os.path.join(PROJ_ROOT, "simulations", "report.html")
    os.makedirs(os.path.dirname(out_html), exist_ok=True)

    # 1. 跑仿真（如果没传结果）
    if sim_result is None:
        result, bode_freq_json, bode_mag_json, svg_path = evaluate_once(r1, rd)
    else:
        result = sim_result
        # 也要取 Bode 数据
        _, bode_freq_json, bode_mag_json, svg_path = evaluate_once(r1, rd)

    # 2. 读优化对比
    initial_params = {"r1": None, "rd": None, "gain_1k": None, "gain_db": None}
    optimal_params = {"r1": r1, "rd": rd,
                      "gain_1k": result["gain_1k"], "gain_db": result["gain_db"]}
    improvement_db = None
    if opt_result_json and os.path.exists(opt_result_json):
        with open(opt_result_json) as f:
            d = json.load(f)
        if "initial" in d:
            initial_params = d["initial"]
        if "optimal" in d:
            optimal_params = d["optimal"]
        improvement_db = d.get("improvement_db")

    # 3. 收敛数据
    conv = load_convergence_csv(opt_log_csv) if opt_log_csv else (
        {"iters": [], "r1s": [], "rds": [], "gains_db": [],
         "gains_vv": [], "sat_ok": [], "rows": []})

    # 4. 内嵌 SVG（读取 SVG 文件内容 inline 进 HTML，不依赖外部文件）
    svg_content = ""
    if svg_path and os.path.exists(svg_path):
        with open(svg_path, encoding="utf-8") as f:
            svg_content = f.read()
        # schemdraw 有时生成 SVG 带独立 XML 声明，去掉以免 HTML5 里出问题
        svg_content = svg_content.replace('<?xml version="1.0" encoding="utf-8"?>', "")

    # 5. 组装 HTML
    r1_label = f"{optimal_params['r1']/1e3:.3f}kΩ" if optimal_params.get('r1') else "–"
    rd_label = f"{optimal_params['rd']/1e3:.3f}kΩ" if optimal_params.get('rd') else "–"
    g_db = optimal_params.get('gain_db')
    g_db_label = f"{g_db:.2f} dB" if g_db is not None else "–"
    g_vv_label = f"{optimal_params.get('gain_1k', 0):.2f} V/V"
    vgs_label = f"{result['vgs']:.3f} V" if result.get('vgs') is not None else "–"
    vds_label = f"{result['vds']:.3f} V" if result.get('vds') is not None else "–"
    sat_label = ("✓ 饱和区" if result.get('sat_ok') else "✗ 非饱和区")
    sat_color = "#2ca02c" if result.get('sat_ok') else "#d62728"
    bw = result.get('f_minus3db')
    bw_label = f"{bw:.0f} Hz" if bw is not None else "–"
    time_label = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 初始 vs 最优（如果有优化历史）
    if initial_params.get('r1') and improvement_db is not None:
        init_r1 = f"{initial_params['r1']/1e3:.2f}kΩ"
        init_rd = f"{initial_params['rd']/1e3:.2f}kΩ"
        init_g  = f"{initial_params.get('gain_db', 0):.2f} dB"
        opt_r1  = f"{optimal_params['r1']/1e3:.2f}kΩ"
        opt_rd  = f"{optimal_params['rd']/1e3:.2f}kΩ"
        opt_g   = f"{optimal_params.get('gain_db', 0):.2f} dB"
        delta_g = f"{improvement_db:+.2f} dB"
        cmp_card = f"""
        <div class="cmp-card">
          <div class="cmp-title">优化前后对比</div>
          <table class="cmp-table">
            <tr><th></th><th>初始</th><th>最优</th><th>变化</th></tr>
            <tr><td>R1</td><td>{init_r1}</td><td>{opt_r1}</td>
              <td>{(optimal_params['r1']-initial_params['r1'])/initial_params['r1']*100:+.1f}%</td></tr>
            <tr><td>Rd</td><td>{init_rd}</td><td>{opt_rd}</td>
              <td>{(optimal_params['rd']-initial_params['rd'])/initial_params['rd']*100:+.1f}%</td></tr>
            <tr><td>增益</td><td>{init_g}</td><td>{opt_g}</td>
              <td style="font-weight:bold;color:#2ca02c;">{delta_g}</td></tr>
          </table>
        </div>
        """
    else:
        cmp_card = ""

    # 表头
    rows_html = ""
    if conv["rows"]:
        rows_html = "\n".join(
            "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
            for r in conv["rows"][:100]
        )

    # 收敛标记：最后一次增益是否比第一次高
    if len(conv["gains_db"]) >= 2:
        max_db = max(conv["gains_db"])
    else:
        max_db = None

    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
<script src="{ECHARTS_CDN}"></script>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 20px 32px; font-family: -apple-system, BlinkMacSystemFont,
    "Segoe UI", "PingFang SC", "Microsoft YaHei", Arial, sans-serif;
    background: #f5f7fa; color: #222; }}
  h1 {{ margin: 0 0 4px; font-size: 22px; }}
  .meta {{ color: #666; font-size: 13px; margin-bottom: 18px; }}
  .grid {{ display: grid; gap: 16px; }}
  .cards {{ grid-template-columns: repeat(6, 1fr); }}
  .card {{ background: #fff; border-radius: 10px; padding: 14px 16px;
    box-shadow: 0 2px 6px rgba(0,0,0,.05); }}
  .card .label {{ font-size: 12px; color: #666; margin-bottom: 6px; }}
  .card .value {{ font-size: 20px; font-weight: 600; }}
  .main-layout {{ grid-template-columns: 1.15fr 1fr; margin-top: 4px; }}
  .panel {{ background: #fff; border-radius: 10px; padding: 14px 16px;
    box-shadow: 0 2px 6px rgba(0,0,0,.05); }}
  .panel h2 {{ margin: 0 0 10px; font-size: 16px; border-left: 3px solid #1f77b4;
    padding-left: 8px; }}
  .svg-wrap {{ width: 100%; overflow: auto; background: #fafcff;
    border: 1px solid #e2e8f0; border-radius: 6px; padding: 12px; }}
  .svg-wrap svg {{ width: 100%; height: auto; max-height: 520px; }}
  .chart {{ width: 100%; height: 320px; }}
  .cmp-card {{ background: #fff; border-radius: 10px; padding: 14px 16px;
    box-shadow: 0 2px 6px rgba(0,0,0,.05); margin-bottom: 16px; }}
  .cmp-title {{ font-weight: 600; margin-bottom: 10px; font-size: 15px;
    border-left: 3px solid #ff7f0e; padding-left: 8px; }}
  .cmp-table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  .cmp-table th, .cmp-table td {{ padding: 6px 10px; border: 1px solid #e2e8f0; text-align: center; }}
  .cmp-table th {{ background: #f1f5f9; }}
  table.log {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  table.log th, table.log td {{ padding: 6px 10px; border-bottom: 1px solid #e2e8f0; text-align: center; }}
  table.log thead th {{ background: #f1f5f9; position: sticky; top: 0; }}
  .scroll-box {{ max-height: 280px; overflow: auto; }}
  .note {{ font-size: 12px; color: #888; margin-top: 6px; }}
</style>
</head>
<body>

<h1>{title}</h1>
<div class="meta">生成时间 {time_label} &nbsp;·&nbsp; 工具链 SKiDL + PySPICE + ngspice + scipy</div>

<!-- ===== 指标卡 ===== -->
<div class="grid cards">
  <div class="card"><div class="label">R1</div><div class="value">{r1_label}</div></div>
  <div class="card"><div class="label">Rd</div><div class="value">{rd_label}</div></div>
  <div class="card"><div class="label">中频增益 @1kHz</div>
    <div class="value">{g_db_label}<div style="font-size:12px;color:#666;font-weight:400;">{g_vv_label}</div></div></div>
  <div class="card"><div class="label">-3dB 带宽</div><div class="value">{bw_label}</div></div>
  <div class="card"><div class="label">Vgs / Vds</div>
    <div class="value">{vgs_label}<div style="font-size:12px;color:#666;font-weight:400;">{vds_label}</div></div></div>
  <div class="card"><div class="label">MOS 工作区</div>
    <div class="value" style="color:{sat_color};">{sat_label}</div></div>
</div>

<div style="margin-top:12px;">{cmp_card}</div>

<!-- ===== 主体：左 原理图 + 右 两张图 ===== -->
<div class="grid main-layout">
  <!-- 左：带标注原理图 -->
  <div class="panel">
    <h2>原理图（直接在图上标出元件值 + 节点电压 + MOS 工作点）</h2>
    <div class="svg-wrap">
      {svg_content if svg_content else '<p style="color:#999;">原理图生成失败，请检查 schemdraw。</p>'}
    </div>
    <div class="note">说明：元件值（R1/Rd/…）随参数实时更新；V(gate)/V(drain)/V(src)/MOS 工作区 Vgs/Vds 来自 DC 仿真。
      不需要打开 KiCad 或读日志，一张图就能看清"当前电路是什么样子"。</div>
  </div>

  <!-- 右：Bode + 收敛 -->
  <div class="grid" style="gap:16px; grid-template-rows: 1fr 1fr;">
    <div class="panel">
      <h2>AC 频响（Bode 图）</h2>
      <div id="chart_bode" class="chart"></div>
    </div>
    <div class="panel">
      <h2>优化收敛曲线（每一次评估）</h2>
      <div id="chart_conv" class="chart"></div>
      <div class="note">
        增益越高越好；R1/Rd 收敛到稳定值说明优化完成。
        {'最佳增益：<b>'+f'{max_db:.2f} dB'+'</b>' if max_db is not None else '无优化历史（只跑了单次仿真）'}
      </div>
    </div>
  </div>
</div>

<!-- ===== 迭代日志 ===== -->
<div class="panel" style="margin-top:16px;">
  <h2>迭代日志（前 100 行）</h2>
  <div class="scroll-box">
    <table class="log">
      <thead><tr>
        <th>迭代</th><th>R1</th><th>Rd</th>
        <th>增益 (V/V)</th><th>增益 (dB)</th><th>饱和区</th>
      </tr></thead>
      <tbody>
        {rows_html if rows_html else '<tr><td colspan="6" style="color:#888;">无迭代数据。（首次仿真或 --no-opt 模式）</td></tr>'}
      </tbody>
    </table>
  </div>
</div>

<script>
// ===== Bode 图 =====
const bodeFreq = {bode_freq_json};
const bodeMag  = {bode_mag_json};
(function() {{
  const ec = echarts.init(document.getElementById('chart_bode'));
  const maxDb = Math.max(...bodeMag, -1e9);
  const thr = maxDb - 3;
  // @1kHz 最近点
  let idx1k = 0; let best = 1e9;
  bodeFreq.forEach((f,i) => {{ if (Math.abs(f-1000) < best) {{ best = Math.abs(f-1000); idx1k = i; }} }});
  const option = {{
    tooltip: {{ trigger: 'axis' }},
    grid: {{ left: 50, right: 16, top: 30, bottom: 40 }},
    xAxis: {{ type: 'log', name: '频率 (Hz)', nameLocation: 'middle',
             nameGap: 24, min: 1, max: 10e6 }},
    yAxis: {{ type: 'value', name: '增益 (dB)' }},
    series: [
      {{ name: '|Vout/Vin|', type: 'line', showSymbol: false, data: bodeFreq.map((f,i) => [f, bodeMag[i]]),
         lineStyle: {{ color: '#1f77b4', width: 2 }} }},
      {{ name: '-3 dB 线', type: 'line', data: [[bodeFreq[0], thr], [bodeFreq.at(-1), thr]],
         lineStyle: {{ color: '#d62728', type: 'dashed' }}, showSymbol: false }},
      {{ name: '@1kHz', type: 'scatter', data: [[bodeFreq[idx1k], bodeMag[idx1k]]],
         itemStyle: {{ color: '#ff7f0e' }}, symbolSize: 12,
         label: {{ show: true, position: 'top',
                   formatter: p => p.value[1].toFixed(1)+' dB @ 1kHz' }} }}
    ],
    legend: {{ top: 0 }}
  }};
  ec.setOption(option);
  window.addEventListener('resize', () => ec.resize());
}})();

// ===== 收敛曲线 =====
const convIters   = {json.dumps(conv['iters'])};
const convGainsDb = {json.dumps(conv['gains_db'])};
const convR1k     = {json.dumps(conv['r1s'])};
const convRdk     = {json.dumps(conv['rds'])};
const convSat     = {json.dumps(conv['sat_ok'])};
(function() {{
  if (!convIters.length) {{
    document.getElementById('chart_conv').innerHTML =
      '<div style="color:#888;padding:80px;text-align:center;">无优化历史（只跑了单次仿真）。运行 optimize_template.py 后会出收敛曲线</div>';
    return;
  }}
  const ec = echarts.init(document.getElementById('chart_conv'));
  const satColors = convSat.map(s => s===1 ? 'rgba(44,160,44,.7)' : 'rgba(214,39,40,.8)');
  const option = {{
    tooltip: {{ trigger: 'axis' }},
    legend: {{ top: 0 }},
    grid: {{ left: 50, right: 60, top: 30, bottom: 40 }},
    xAxis: {{ type: 'category', name: '迭代 #', data: convIters }},
    yAxis: [
      {{ type: 'value', name: '增益 (dB)' }},
      {{ type: 'value', name: 'R1/Rd (kΩ)' }}
    ],
    series: [
      {{ name: '增益 dB', type: 'line', yAxisIndex: 0, data: convGainsDb,
         smooth: true, lineStyle: {{ color: '#1f77b4', width: 2 }},
         itemStyle: {{ color: function(p){{ return satColors[p.dataIndex] || '#1f77b4'; }} }} }},
      {{ name: 'R1 (kΩ)', type: 'line', yAxisIndex: 1, data: convR1k,
         smooth: true, lineStyle: {{ color: '#ff7f0e', type: 'dashed' }} }},
      {{ name: 'Rd (kΩ)', type: 'line', yAxisIndex: 1, data: convRdk,
         smooth: true, lineStyle: {{ color: '#2ca02c', type: 'dotted' }} }},
    ]
  }};
  ec.setOption(option);
  window.addEventListener('resize', () => ec.resize());
}})();
</script>
</body>
</html>
"""
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)
    return out_html


def generate_report_from_opt_files(
    opt_log_csv: str,
    opt_result_json: str,
    out_html: str | None = None,
    title: str = "电路优化报告（scipy Nelder-Mead）",
) -> str:
    """从 opt_log.csv + opt_result.json 生成报告（不用重跑仿真）。

    用于 optimize_template.py 跑完之后的一键出报告。
    """
    if not os.path.exists(opt_result_json):
        raise FileNotFoundError(opt_result_json)
    with open(opt_result_json) as f:
        d = json.load(f)
    r1_opt = float(d["optimal"]["r1"])
    rd_opt = float(d["optimal"]["rd"])
    return generate_report(
        r1=r1_opt, rd=rd_opt,
        title=title, out_html=out_html,
        opt_log_csv=opt_log_csv, opt_result_json=opt_result_json,
    )


if __name__ == "__main__":
    # 自测：用优化后参数出报告
    opt_csv = os.path.join(PROJ_ROOT, "simulations", "opt_log.csv")
    opt_json = os.path.join(PROJ_ROOT, "simulations", "opt_result.json")
    out = generate_report_from_opt_files(opt_csv, opt_json)
    print("报告已生成：", out)
