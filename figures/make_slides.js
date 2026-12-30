// PowerPoint with the group figures and what each of them shows (Chinese). Every panel is placed as a picture of its own.
//     python3 figures/make_slide_figures.py && node figures/make_slides.js          needs: npm install pptxgenjs jszip
const fs = require("fs"), path = require("path"), pptxgen = require("pptxgenjs"), JSZip = require("jszip");
const SL = path.join(__dirname, "slides"), L = JSON.parse(fs.readFileSync(path.join(SL, "layout.json"))), FILE = path.join(SL, "C60_figures_2026-12-30.pptx");
const THEME = { name: "C60", latin: "Arial", ea: "Microsoft YaHei", colors: { dk1: "1C2126", lt1: "FFFFFF", dk2: "12406F", lt2: "EEF3F8", accent1: "12406F", accent2: "A3336B", accent3: "D4691F", accent4: "2F78BD", accent5: "239B76", accent6: "5C656E", hlink: "12406F", folHlink: "5C656E" } };
const pres = new pptxgen(); pres.layout = "LAYOUT_WIDE"; pres.theme = { headFontFace: THEME.latin, bodyFontFace: THEME.latin }; pres.title = "C60 笼内填金属：现有的图和结论"; pres.lang = "zh-CN";
const C = pres.SchemeColor, X = 0.525, W = 12.28;

// "E_{1}" subscript, "cm^{-1}" superscript, "**bold**"
function rt(s, o = {}) {
  return s.split(/(_\{[^}]*\}|\^\{[^}]*\}|\*\*[^*]+\*\*)/).filter(Boolean).map(t => t.startsWith("_{") ? { text: t.slice(2, -1), options: { ...o, subscript: true } } : t.startsWith("^{") ? { text: t.slice(2, -1), options: { ...o, superscript: true } } : t.startsWith("**") ? { text: t.slice(2, -2), options: { ...o, bold: true } } : { text: t, options: { ...o } });
}
const paras = (list, o = {}) => list.flatMap((s, i) => { const r = rt(s, o); if (i < list.length - 1) r[r.length - 1].options.breakLine = true; return r; });

const ph = (name, type, x, y, w, h, o) => ({ placeholder: { options: { name, type, x, y, w, h, margin: 0, ...o }, text: "" } });
const title = ph("title", "title", X, 0.36, W, 0.62, { fontSize: 26, bold: true, color: C.text2, align: "left", valign: "middle" });
const foot = ph("source", "body", X, 7.06, 11.4, 0.24, { fontSize: 10, color: C.accent6, align: "left", valign: "middle" });
const num = { x: 12.3, y: 7.06, w: 0.505, h: 0.24, fontSize: 10, color: C.accent6, align: "right", margin: 0 };
pres.defineSlideMaster({ title: "Cover", background: { color: C.background1 }, objects: [ph("title", "title", 0.7, 2.0, 5.9, 1.5, { fontSize: 38, bold: true, color: C.text2, align: "left", valign: "bottom" }), ph("sub", "body", 0.7, 3.75, 5.9, 1.6, { fontSize: 18, color: C.text1, align: "left", valign: "top" })] });
pres.defineSlideMaster({ title: "Figure on top", background: { color: C.background1 }, slideNumber: num, objects: [title, foot] });
pres.defineSlideMaster({ title: "Figure left", background: { color: C.background1 }, slideNumber: { ...num }, objects: [title, foot, ph("text", "body", 9.2, 1.3, 3.6, 5.55, { fontSize: 15, color: C.text1, align: "left", valign: "top" })] });
pres.defineSlideMaster({ title: "Title only", background: { color: C.background1 }, slideNumber: { ...num }, objects: [title, foot] });

// ------------------------------------------------------------------ the figures: title = conclusion; points = [lead, text]
const F = [
  { id: "fig01_networks", s: "结构和稳定性", n: "图 1", what: "两种网络的结构", short: "qHP 每个晶胞 2 个笼，qTP2 每个晶胞 1 个笼", state: "完成", paper: "论文图 1a、b",
    t: "金属放在笼内，笼连成两种二维网络：qHP 和 qTP2", p: [["qHP", "每个晶胞 2 个笼，每个笼有 6 个相邻的笼：2 个 [2+2] 连接，4 个单键"], ["qTP2", "每个晶胞 1 个笼，每个笼有 4 个相邻的笼：4 个都是 [2+2] 连接"], ["研究范围", "30 种金属，只考虑金属在笼内，只做二维网络"]],
    note: "结构图由 VESTA 根据弛豫后的结构画出（Ba@qHP 和 Sr@qTP2）。源文件：figures/paper/vesta/。" },
  { id: "fig02_filling_patterns", s: "结构和稳定性", n: "图 2", what: "填 25%–100% 时金属怎么排", short: "填几个笼、怎么排，是不同的材料，不是掺杂", state: "部分填充 18 个，完成 2 个", paper: "论文结构图（新组合）",
    t: "填充率是结构变量：25%、50%、75%、100% 是四种不同的材料", p: [["怎么比较", "每种填充率单独弛豫，各自取最佳载流子浓度再比较"], ["已经算完", "全部填满的主要结构；部分填充只有 Ca、Ba@qHP 50%"], ["还不能说", "“哪个填充率最好”：18 个部分填充的结构还差 16 个"]],
    note: "图中橙色球是 Ca。标 starting structure, pending 的是任务包里的起始结构，还没有计算结果。qHP 50% 是隔行填，qTP2 50% 是棋盘式。" },
  { id: "fig03_which_metals_stay", s: "结构和稳定性", n: "图 3", what: "30 种金属的结合能", short: "10 种留在笼里，20 种不留，全部判定完", state: "完成", paper: "论文图 1c、d（重画）",
    t: "30 种金属里 10 种能留在笼里，20 种不能，全部判定完", p: [["结合能为负就留下", "Ba 最稳（−1.60 eV），其次 Sr、Ca；Li 只有 −0.02 eV，在边界上；Sc、Y 只在 qHP 里留下"], ["代价和收益", "进笼要先拆开金属块体（内聚能）。块体键弱、又肯给电子的金属才划算"], ["Sc 和 Y", "仅有的两种留得住的过渡金属：Sc 在 qHP 中 −0.38 eV、qTP2 中 +1.14 eV；Y 在 qHP 中 −0.70 eV、qTP2 中 +0.82 eV"]],
    note: "结合能以金属块体和空的宿主为参考，PBE+D3(BJ)，取孤立笼、qHP、qTP2 中最低的一个。b 图虚线：金属从笼里得不到任何能量时的位置；离虚线越远，进笼得到的能量越多。数据：data/01_binding_energies.csv。" },
  { id: "fig04_hosts_and_position", s: "结构和稳定性", n: "图 4", what: "三种宿主中的结合能和金属位置", short: "碱土金属在 qHP 里最稳，并且偏离笼心", state: "完成（已算的宿主）", paper: "图 S1、报告图 R1",
    t: "Ca、Sr、Ba 在 qHP 里结合最强，而且偏离笼心 0.7–1.1 Å", p: [["宿主有影响", "Ca、Sr、Ba 在 qHP 里比在孤立笼、qTP2 里更稳；Y 要靠 qHP 才留得住"], ["偏心的金属", "Ca 1.1 Å，Sr 1.0 Å，Ba 0.7 Å；K、Rb 约 0.5 Å；Na、Cs、Be、Mg 在笼心附近"], ["计算要注意", "从笼心开始弛豫会停在笼心（红叉），得到假的收敛"]],
    note: "空缺的符号表示该宿主没有算。a：data/01_binding_energies.csv；b：data/02_structures.csv。红叉是早期从笼心开始的弛豫，已作废。" },
  { id: "fig05_who_gives_electrons", s: "结构和稳定性", n: "图 5", what: "为什么这些金属留下", short: "电离代价小的金属留下；Be、Mg 不给电子", state: "完成", paper: "图 S2a–d",
    t: "金属留不留得住，主要看它把电子交给笼要花多少能量", p: [["a、b", "电离能加内聚能越小，结合越强。去掉色散校正 D3，趋势不变"], ["c", "Ca、Sr、Ba 的电子让 qHP 的连接更稳（−0.54 到 −0.69 eV/笼），对 qTP2 略不利（+0.07 到 +0.09 eV/笼）"], ["d", "Be、Mg 的 s 能级低于网络的空带，电子留在金属上，所以不留在笼里"]],
    note: "a、b 是孤立笼的结合能；实心点含 D3，空心点不含。c 是填金属后每个笼的连接能变化，负值表示连接更稳。d 为 PBE；灰色是网络的最低空带，数字是带宽。数据：figures/slides/data/fig05_*.csv。" },
  { id: "fig06_electrons_enter_empty_bands", s: "电子结构", n: "图 6", what: "填金属前后的能带", short: "金属的电子填进网络原有的空带，带形基本不变", state: "完成", paper: "论文图 2a–d",
    t: "金属的电子填进网络原有的空带，能带形状基本不变", p: [["偏差很小", "接收电子的带，填充前后只差 9–53 meV（均方根）"], ["qTP2 可以定量", "偏差只有带宽的 2–3%，空网络的能带直接能用"], ["qHP 只能半定量", "qHP 的带很窄，偏差占带宽的 17–50%"]],
    note: "灰色粗线：同一结构去掉金属后的空网络；深灰是接收电子的带；彩色细线：填金属后的能带。PBE，对齐后的均方根偏差写在图内。其余 5 个结构见附图 1。" },
  { id: "fig07_what_the_empty_network_predicts", s: "电子结构", n: "图 7", what: "空网络能预测什么", short: "能预测选哪种网络和大致的 E_{1}，不能预测带隙大小", state: "完成", paper: "论文图 2e–g、图 S2e",
    t: "只算空网络，就能预测电子偏好哪种网络；带隙大小预测不了", p: [["网络的选择（a）", "每笼 2 个电子时，空带预测 qHP 低 0.50 eV，直接计算为 0.61–0.78 eV，方向一致"], ["形变势 E_{1}（b、c）", "把加入的电子算进去，误差降到 qTP2 0.18 eV、qHP 0.56 eV；不算时约 1.2–1.3 eV"], ["带隙（d）", "预测值（灰线）和实际值差别大，尤其是 50% 填充。带隙必须直接计算"]],
    note: "b、c：横轴为从空网络读出的 E1，纵轴为填金属后算出的 E1；彩色点已计入加入的电子，浅灰点没有计入。括号里是没有计入时的均方根误差。qHP 的空穴没有因为计入电子而变准。d 为 PBE；负值表示能带重叠。" },
  { id: "fig08_filling_is_not_doping", s: "电子结构", n: "图 8", what: "电子数相同、排法不同", short: "每个笼都填 Na 没有带隙，隔行填 Ca 有带隙", state: "完成", paper: "论文图 3a–f",
    t: "电子数相同，排法不同，结果相反：Na 100% 是金属，Ca 50% 有带隙", p: [["同样是每个晶胞 2 个电子", "Na 每个笼给 1 个；Ca 只填一半的笼，每个给 2 个"], ["两个笼一样（a–c）", "两条带相接，电子只填一半，没有带隙"], ["两个笼不一样（d–f）", "填 Ca 的笼能级低 0.30 eV，两条带分开，PBE 带隙 0.20 eV，HSE06 为 0.51 eV"], ["结论", "填充率决定的是结构，不能当作掺杂量处理"]],
    note: "Na@qHP 只做了 PBE；自旋极化的结果见项目报告。0.30 eV 是两格点模型拟合出的能级差 D。数据：data/04_band_gaps.csv。" },
  { id: "fig09_gap_and_filling", s: "电子结构", n: "图 9", what: "带隙随填充率的变化", short: "填金属后带隙从 1.5 eV 降到 0.14–0.51 eV", state: "部分填充只有 qHP 50%", paper: "论文图 3g、h，图 S4c、S9a、b",
    t: "填金属后带隙从 1.5 eV 降到 0.14–0.51 eV，隔行填时带隙更大", p: [["全部填满", "qHP：Ca 0.33、Sr 0.25、Ba 0.20 eV；qTP2：Ca 0.46、Sr 0.34、Ba 0.14 eV"], ["隔行填的 qHP", "Ca 0.51、Ba 0.38 eV，比全部填满时大。带隙来自两个笼的能级差 D（c）"], ["带边在哪个笼（d）", "Ca、Ba 50%：87–94% 在填了金属的笼上，金属原子只占 0–3%"]],
    note: "a、b、正文数字为 HSE06；c 为 PBE；d 为 PBE 投影。斜线区域还没有计算。qTP2 棋盘式的线是模型上限，不是计算结果。Na@qHP 没有带隙（PBE）。" },
  { id: "fig10_density_of_states", s: "电子结构", n: "图 10", what: "15 个网络的态密度", short: "碱土填充和 Ba@qHP 50% 有带隙；Na、Cs、Sc@qHP、Y@qHP、Na@qTP2 是金属", state: "完成（已算的结构）", paper: "报告图 R2",
    t: "Ca、Sr、Ba 填充的网络有带隙，Na、Cs、Sc@qHP、Y@qHP、Na@qTP2 没有", p: [["Ca、Sr、Ba", "原来的空带有一部分被填满，和下一条空带之间有带隙（HSE06 数值标在图内）；Ba@qHP 50% 也有带隙"], ["Na、Cs、Sc@qHP、Y@qHP、Na@qTP2", "费米能级穿过能带，是金属，Seebeck 系数小，不是热电的首选"], ["qTP2 的带更宽", "填满的带约 0.5 eV 宽，qHP 只有约 0.2 eV"]],
    note: "曲线为 PBE 态密度，25 meV 展宽，能量零点是最高填满能级或费米能级；标注的带隙为 HSE06。PBE 带隙偏小，所以曲线上有的结构看起来几乎没有带隙。" },
  { id: "fig11_qHP_acoustic_phonons", s: "电子输运（L1）", n: "图 11", what: "qHP 的功率因子（DPT）", short: "填 Ca、Ba 后电子的功率因子提高 10–39 倍", state: "缺 Sr 和部分填充", paper: "论文图 4a–c",
    t: "qHP：填 Ca、Ba 后电子的功率因子提高 10–39 倍，空穴反而下降", p: [["电子（a）", "Ca ×10–15，Ba ×26–39。300 K 时 Ba 为 1207–1653 μW cm^{−1} K^{−2}"], ["原因（b）", "形变势 E_{1} 变小，可以散射进去的末态也变少；带形影响很小"], ["空穴（c）", "空 qHP 的空穴仍是全部结构里最高的（2308–2449），填金属后降低"]],
    note: "弛豫时间由形变势理论（DPT）得到，只含声学声子，所以是上限。a 为 300 K、x 方向的一组能带；倍数范围来自两种 HSE06 能带处理（rigid 和 hsek）。不能写成“填金属总是更好”。数据：data/07_transport.csv。" },
  { id: "fig12_qTP2_acoustic_phonons", s: "电子输运（L1）", n: "图 12", what: "qTP2 的功率因子（DPT）", short: "填 Ca、Sr 后空穴提高 2.2–2.7 倍，电子降到约 1/3", state: "Ba 只有估计；缺部分填充", paper: "论文图 4d–f",
    t: "qTP2：填 Ca、Sr 后空穴的功率因子提高 2.2–2.7 倍，电子反而下降", p: [["空穴（a）", "Ca ×2.5–2.7，Sr ×2.2–2.4。300 K 时 Ca 为 459–515 μW cm^{−1} K^{−2}"], ["原因（b）", "空穴的 E_{1} 从 2.92 降到 1.89（Ca）、2.04 eV（Sr）；电子的 E_{1} 变大，功率因子降到约 1/3"], ["载流子类型反转（c）", "空 qTP2 电子更好，填 Ca、Sr 后空穴更好；qHP 正好相反"]],
    note: "弛豫时间来自 DPT，是上限。Ba@qTP2 的空穴（633–1303）只是估计，带隙太小，不参加排序。数据：data/07_transport.csv。" },
  { id: "fig13_fixed_relaxation_time", s: "电子输运（L1）", n: "图 13", what: "固定弛豫时间 10 fs 的功率因子", short: "只看能带，各结构相差不大", state: "部分填充只有 qHP 50%", paper: "图 S5a–d",
    t: "弛豫时间固定为 10 fs 时，填金属带来的差别很小", p: [["qHP 的电子（a）", "Ba 最高，15.0–17.1，空网络 10.6–12.5"], ["qTP2 的空穴（b）", "Ca、Sr、Ba 为 23–30，空网络 20–28"], ["隔行填的 qHP（c）", "电子和全部填满时相近，空穴几乎为零"], ["含义", "能带形状不是主要因素，差别来自散射（图 11、12）"]],
    note: "单位都是 μW cm⁻¹ K⁻²，300 K。10 fs 是统一假设的数值，只用来比较能带，不代表真实的弛豫时间。c、d 的竖线是两种 HSE06 能带处理和两个方向的范围；斜线表示还没有计算。" },
  { id: "fig14_two_relaxation_times", s: "电子输运（L1）", n: "图 14", what: "两种弛豫时间的比较", short: "排序取决于弛豫时间，10 fs 不能用来选材料", state: "完成（已算的结构）", paper: "图 S6",
    t: "两种弛豫时间给出的排序不同，选材料不能只用固定的 10 fs", p: [["E_{1} 差别大（a）", "0.73–3.68 eV；DPT 的弛豫时间与 E_{1} 的平方成反比"], ["10 fs（b，空心）", "各结构为 7–27，差别不到 4 倍，看不出谁更好"], ["DPT（b，实心）", "44 到约 2400，相差 50 多倍；是上限，可看趋势，不当绝对值用"]],
    note: "单位 μW cm⁻¹ K⁻²，300 K，取各自的最佳载流子浓度。图中的点是两种 HSE06 能带处理的几何平均。Ba@qHP 50% 的 DPT 值（171–354）只能当上限。" },
  { id: "fig15_vibrations_and_heat", s: "振动和热", n: "图 15", what: "金属振动、ZT 和晶格热导", short: "位置稳定；热导还没有算，ZT 不能下结论", state: "晶格热导未算", paper: "论文图 5（已补 Y 和 Ba 50%）",
    t: "金属的位置稳定；ZT 有多高，取决于还没有算的晶格热导", p: [["振动（a）", "没有虚频。Ba、Na、Cs 软，低于或接近 2 THz，有机会散射传热的声子；Ca、Y 硬"], ["ZT（b）", "按 DPT，ZT = 1 要求晶格热导低于约 30（Ba@qHP 电子）或 10 W m^{−1} K^{−1}（Ca@qTP2 空穴）"], ["晶格热导（c）", "文献中空 qHP 从 3 到 137 不等；填金属的网络没有数据"]],
    note: "a：笼固定、只让金属移动得到的频率，data/09_metal_vibrations.csv，已含第 10 轮的 Y@qHP 和 Ba@qHP 50%。频率接近不等于热导一定降低，要算过才知道。b：横轴是假设的晶格热导，不是计算值；实线 DPT，虚线 10 fs；10 fs 时即使热导为 1，ZT 也只有 0.4–0.6。c：文献值，data/08_lattice_heat_conduction.csv。" },
];
const A = [
  { id: "figA1_more_bands", s: "附图", n: "附图 1", paper: "图 S3", t: "附图 1：其余 5 个结构的能带，同样保持原有形状", p: [["qHP", "Na 14、Cs 19、Sr 40、Ba 50% 22 meV"], ["qTP2", "Sr 13 meV"], ["说明", "数字是接收电子的带在填充前后的均方根偏差"]], note: "画法同图 6。PBE。" },
  { id: "figA2_strain_series", s: "附图", n: "附图 2", paper: "报告图 R3", t: "附图 2：应变拟合大多很好，只有空 qHP 的电子沿 y 误差较大", p: [["能量（a）", "五个应变点落在抛物线上，由此得到二维弹性模量"], ["带边（b、c）", "带边随应变近似线性，斜率就是 E_{1}"], ["例外", "空 qHP 的电子沿 y：点偏离直线，这一项 E_{1} 只作参考"]], note: "应变 ±0.5%、±1%。带边以真空能级为参考。数据：data/06_deformation_potentials.csv。" },
  { id: "figA3_model_and_cage_shares", s: "附图", n: "附图 3", paper: "图 S4a、b，图 S9c、d", t: "附图 3：两格点模型能解释隔行填充的带隙", p: [["模型（a、b）", "只加一个能级差 D（Ca 0.30、Ba 0.20 eV），就接近算出的带隙；能带误差 35–46 meV"], ["笼的权重（c）", "带隙两侧的带集中在填了金属的笼上（蓝色区域）"], ["金属的权重（d）", "带边上不到 3%；Na 在更高的空带才有 13%"]], note: "D 是拟合参数。PBE。数据：data/14_cage_weights.csv。" },
  { id: "figA4_ZT", s: "附图", n: "附图 4", paper: "图 S8", t: "附图 4：不同假设下的 ZT，横轴的晶格热导是假设值", p: [["10 fs", "300 K 时晶格热导降到 1，ZT 也只有 0.4–0.6；700 K 时约 0.7–1.8"], ["DPT，700 K", "空 qHP 的空穴最高；ZT 是上限"], ["注意", "这里没有任何一个 ZT 是完整的计算结果"]], note: "数据：calculations/transport_screening_2026-12-25/data/zt_vs_kappaL.csv 和 DPT 汇总表。" },
];

// ------------------------------------------------------------------ slides
function figure(s, id, y0, alt) {
  const f = L[id], x0 = X + (f.w < 9 ? 0 : (W - f.w) / 2);
  for (const p of f.panels) {
    s.addImage({ path: path.join(SL, id, `${p.tag || "z"}_${p.name}.png`), x: x0 + p.x, y: y0 + p.y, w: p.w, h: p.h, altText: `${alt} ${p.tag ? `(${p.tag})` : ""} ${p.name.replace(/_/g, " ")}`, objectName: `Panel ${p.tag || "key"}` });
    if (p.tag) s.addText(`(${p.tag})`, { x: x0 + p.x, y: y0 + p.y - 0.02, w: 0.42, h: 0.28, margin: 0, fontSize: 15, bold: true, color: C.text1, align: "left", valign: "top", isTextBox: true, objectName: `Tag ${p.tag}` });
  }
  return y0 + f.h;
}
function figureSlide(q) {
  const f = L[q.id], left = f.w < 9, s = pres.addSlide({ masterName: left ? "Figure left" : "Figure on top", sectionTitle: q.s });
  s.addText(rt(q.t), { placeholder: "title" }); s.addText(`${q.n}　对应${q.paper}　小图：figures/slides/${q.id}/　${/^fig0[12]/.test(q.id) ? "结构：figures/paper/vesta/" : "数据：figures/slides/data/"}`, { placeholder: "source" }); s.addNotes(`${q.n}　${q.t.replace(/[_^]\{([^}]*)\}/g, "$1")}\n${q.note}`);
  const end = figure(s, q.id, 1.16, q.n);
  if (left) s.addText(q.p.flatMap(([a, b], i) => [...rt(a, { bold: true, color: C.text2, fontSize: 16 }).map((r, j, l) => { if (j === l.length - 1) r.options.breakLine = true; return r; }), ...rt(b).map((r, j, l) => { r.options.paraSpaceAfter = 14; if (j === l.length - 1 && i < q.p.length - 1) r.options.breakLine = true; return r; })]), { placeholder: "text" });
  else { const y = Math.max(end + 0.14, 5.56), w = (W - 0.4) / 3; q.p.forEach(([a, b], i) => s.addText([...rt(a, { bold: true, color: C.text2, fontSize: 15 }).map((r, j, l) => { if (j === l.length - 1) r.options.breakLine = true; return r; }), ...rt(b, { fontSize: 14, color: C.text1 })], { x: X + i * (w + 0.2), y, w, h: 6.98 - y, margin: 9, fill: { color: C.background2 }, valign: "top", align: "left", isTextBox: true, objectName: `Conclusion ${i + 1}` })); }
}

for (const t of ["概览", "结构和稳定性", "电子结构", "电子输运（L1）", "振动和热", "小结", "附图"]) pres.addSection({ title: t });
let s = pres.addSlide({ masterName: "Cover", sectionTitle: "概览" }); s.addText(paras(["C_{60} 笼内填金属", "现有的图和结论"]), { placeholder: "title" }); s.addText(paras(["30 种金属，两种二维网络（qHP、qTP2）", "15 张组图，另有 4 张附图", "数据截至 2026-12-30"]), { placeholder: "sub" });
{ const p = L.fig01_networks.panels[0], im = path.join(__dirname, "paper", "vesta", "qHP_Ba100.png"), b = fs.readFileSync(im), w = b.readUInt32BE(16), h = b.readUInt32BE(20), W1 = 5.9, H1 = W1 * h / w; s.addImage({ path: im, x: 6.95, y: (7.5 - H1) / 2, w: W1, h: H1, altText: "Ba@qHP 的结构（VESTA）", objectName: "Structure" }); s.addNotes("每个小图都是单独的图片，可以单独移动或替换。矢量 PDF 在 figures/slides/ 里。"); }

const cell = (t, o = {}) => ({ text: rt(t, { fontSize: 13, color: C.text1, ...o }), options: { valign: "middle", align: "left", margin: [0, 0.08, 0, 0.08], fill: { color: o.fill || C.background1 }, border: [{ type: "none" }, { type: "none" }, { type: "solid", pt: 0.75, color: C.background2 }, { type: "none" }] } });
[["现有的图（一）：结构、稳定性和电子结构", F.slice(0, 10)], ["现有的图（二）：电子输运、振动和热", F.slice(10)]].forEach(([t, Q], k) => {
  s = pres.addSlide({ masterName: "Title only", sectionTitle: "概览" }); s.addText(t, { placeholder: "title" }); s.addText("论文图、SI 图和报告图在 figures/paper/、figures/report/；这里的小图全部单独重画，在 figures/slides/", { placeholder: "source" });
  const head = ["图", "内容", "结论", "数据情况"].map(x => cell(x, { bold: true, color: C.background1, fill: C.text2 }));
  const rows = Q.map(q => [cell(q.n, { bold: true, color: C.text2 }), cell(q.what), cell(q.short), cell(q.state, { color: /^完成/.test(q.state) ? C.accent5 : C.accent2 })]);
  if (k) rows.push(...A.map(q => [cell(q.n, { bold: true, color: C.accent6 }), cell({ "附图 1": "其余 5 个结构的能带", "附图 2": "应变拟合", "附图 3": "两格点模型和笼的权重", "附图 4": "不同假设下的 ZT" }[q.n]), cell({ "附图 1": "带形同样基本不变", "附图 2": "拟合大多很好，空 qHP 的电子沿 y 误差较大", "附图 3": "能级差 D 能解释隔行填充的带隙", "附图 4": "ZT 取决于假设的晶格热导" }[q.n]), cell("完成", { color: C.accent5 })]));
  s.addTable([head, ...rows], { x: X, y: 1.25, w: W, colW: [0.95, 3.35, 5.35, 2.63], rowH: 0.5, objectName: "Overview" }); s.addNotes("绿色：图里需要的计算已经完成。紫红色：还有结构没有算，图里用斜线或文字标明。");
});
F.forEach(figureSlide);

s = pres.addSlide({ masterName: "Title only", sectionTitle: "小结" }); s.addText("小结：趋势已经清楚，最佳结构要等剩下的 26 个结构算完", { placeholder: "title" }); s.addText("结论和数字的出处：report/project_report.pdf；各结构的进度：materials/README.md", { placeholder: "source" });
[["可以下的结论", C.accent5, ["10 种金属能留在笼里，Ca、Sr、Ba 在 qHP 里最稳；Sc、Y 只在 qHP 里留下", "金属的电子填进网络原有的空带，带形基本不变", "填充率是结构变量：隔行填和全部填满，带隙不同", "已算过振动的结构都没有虚频"]], ["有条件的结论", C.accent3, ["填金属后，按 DPT，qHP 适合做电子型（Ba、Ca），qTP2 适合做空穴型（Ca、Sr）", "DPT 只含声学声子，数值是上限，只用来看相对趋势", "空 qHP 的空穴仍然最高，不能写“填金属总是更好”"]], ["还不能说", C.accent2, ["哪个填充率最好：18 个部分填充的结构只算完 2 个", "17 和 11 个大晶胞已停（2026-12-30）", "整个网络的声子和晶格热导、ZT", "最终选哪几个结构做 L2"]]].forEach(([h, c, li], i) => {
  const w = (W - 0.6) / 3, x = X + i * (w + 0.3); s.addShape(pres.ShapeType.roundRect, { x, y: 1.3, w, h: 4.35, rectRadius: 0.08, fill: { color: C.background2 }, line: { type: "none" }, objectName: `Card ${i + 1}` });
  s.addShape(pres.ShapeType.ellipse, { x: x + 0.25, y: 1.58, w: 0.3, h: 0.3, fill: { color: c }, objectName: `Dot ${i + 1}` }); s.addText(h, { x: x + 0.68, y: 1.5, w: w - 0.9, h: 0.46, margin: 0, fontSize: 20, bold: true, color: C.text1, valign: "middle", isTextBox: true, objectName: `Head ${i + 1}` });
  s.addText(li.flatMap((t, j) => rt(t).map((r, k, l) => { r.options = { ...r.options, bullet: k === 0 ? { indent: 14 } : undefined, paraSpaceAfter: 9, breakLine: k === l.length - 1 && j < li.length - 1 }; return r; })), { x: x + 0.25, y: 2.15, w: w - 0.45, h: 3.35, margin: 0, fontSize: 16, color: C.text1, valign: "top", isTextBox: true, objectName: `List ${i + 1}` });
});
s.addText([{ text: "下一步：", options: { bold: true, color: C.text2 } }, { text: "集群算完 26 个结构（稳定性和 L1）→ 补上图 2、3、9、11–13 的空缺 → 比较趋势，每种网络选一两个 → 再做 L2 和晶格热导" }], { x: X, y: 5.9, w: W, h: 0.85, margin: 0, fontSize: 17, color: C.text1, valign: "middle", isTextBox: true, objectName: "Next steps" }); s.addNotes("37 个要比较的结构：11 个全部算完，9 个算完一部分，17 个还没有算；其中 26 个在任务包里。");
A.forEach(figureSlide);

// pptxgenjs cannot write theme colors or the East Asian font: set them in the finished file
(async () => {
  await pres.writeFile({ fileName: FILE }); const z = await JSZip.loadAsync(fs.readFileSync(FILE));
  for (const n of Object.keys(z.files).filter(n => /^ppt\/theme\/theme\d+\.xml$/.test(n))) {
    let x = await z.file(n).async("string"); x = x.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, `<a:clrScheme name="${THEME.name}">${["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"].map(k => `<a:${k}><a:srgbClr val="${THEME.colors[k]}"/></a:${k}>`).join("")}</a:clrScheme>`).replace(/<a:ea typeface="[^"]*"\/>/g, `<a:ea typeface="${THEME.ea}"/>`).replace(/<a:font script="Hans" typeface="[^"]*"\/>/g, `<a:font script="Hans" typeface="${THEME.ea}"/>`); z.file(n, x);
  }
  for (const n of Object.keys(z.files)) if (z.files[n].dir) delete z.files[n];
  fs.writeFileSync(FILE, await z.generateAsync({ type: "nodebuffer", compression: "DEFLATE" })); console.log(FILE, (fs.statSync(FILE).size / 1e6).toFixed(1), "MB");
})();
