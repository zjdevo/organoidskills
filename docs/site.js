const project = 'https://github.com/zjdevo/organoidskills';
const sourceRoot = `${project}/blob/0.0.01`;
const skillRoot = `${sourceRoot}/.agents/skills`;

const dictionary = {
  zh: {
    title: 'OrganoidSkills · 类器官研究技能库', lang: 'zh-Hans', languageLabel: 'Switch to English',
    skip: '跳到主内容', navLabel: '主导航', navSkills: '技能目录', navStart: '快速开始', navValidation: '验证结果',
    release: '首个版本 0.0.01', heroTitle: ['类器官分析', '从图像到证据'],
    heroText: '用七个 Codex 技能梳理样本、图像和功能读数。用本地图像工具分析二维明场和三维荧光数据，保留每项结论的依据。',
    heroAlt: '深色背景中呈紫色荧光的类器官截面插图', heroCaption: '类器官截面示意 · AI 生成插图',
    browse: '浏览技能', install: '查看安装', catalogTitle: '技能目录', catalogText: '按器官或分析任务查找适合你的工作流。',
    searchLabel: '搜索技能', searchPlaceholder: '搜索器官、任务或标志物', filterLabel: '筛选技能',
    filterAll: '全部', filterGeneral: '通用分析', filterOrgan: '器官专属', cardOpen: '查看详情',
    count: n => `${n} 个技能`, empty: '没有匹配的技能。试试器官名称或标志物。', reset: '清除筛选',
    startTitle: '在本地开始', startText: '克隆仓库后，在 Codex 中打开项目并调用技能。使用 Python 3.12 和 uv 运行本地图像分析。',
    fullGuide: '打开完整指南', installDocs: 'README.md#安装与运行', tabLabel: '命令示例', tabInstall: '安装', tab2d: '二维明场',
    tab3d: '三维荧光', tabMask: '导入掩膜', copy: '复制命令', copied: '已复制', selectText: '已选中文本，可手动复制。',
    validationTitle: '公开数据验证', validationText: '二维明场实例分割 · 一对一匹配阈值 IoU ≥ 0.5', validationReport: '查看验收记录',
    tableDataset: '数据与参数', tableFields: '视野', tableF1: '实例 F1', tableCount: '计数 MAE', rowGut: '人肠道 · 默认',
    rowGutMin: '人肠道 · 最小尺寸设为 1', rowBrainA: '人脑 · Lab A', rowBrainB: '人脑 · Lab B',
    validationNoteTitle: '如何使用这些结果',
    validation2d: '密集肠道视野有明显漏检，两组脑类器官图像的自动计数表现较差。对相近条件，优先使用人工复核或本地验证过的掩膜。',
    validation3d: '公开结肠和胰腺堆栈验证了原生三维流程。体积精度仍需配准的独立三维标注。',
    footerText: '类器官研究技能与本地图像分析', docsLanguages: 'README 语言', close: '关闭', detailFocus: '适合回答的问题',
    detailEvidence: '所需证据', detailPrompt: '在 Codex 中使用', copyPrompt: '复制调用示例', source: '阅读 SKILL.md', matrix: '证据判读'
  },
  en: {
    title: 'OrganoidSkills · Research skill library', lang: 'en', languageLabel: '切换到简体中文',
    skip: 'Skip to content', navLabel: 'Main navigation', navSkills: 'Skill library', navStart: 'Quick start', navValidation: 'Validation',
    release: 'First release 0.0.01', heroTitle: ['Organoid analysis', 'with evidence'],
    heroText: 'Use seven Codex skills to interpret samples, microscopy, and functional readouts. Analyze 2D brightfield and 3D fluorescence locally and keep the evidence behind each conclusion.',
    heroAlt: 'Illustrative organoid cross-section in violet fluorescence against a dark background', heroCaption: 'Illustrative organoid cross-section · AI-generated',
    browse: 'Browse skills', install: 'View installation', catalogTitle: 'Skill library', catalogText: 'Find a workflow by organ or research question.',
    searchLabel: 'Search skills', searchPlaceholder: 'Search organs, tasks, or markers', filterLabel: 'Filter skills',
    filterAll: 'All', filterGeneral: 'General analysis', filterOrgan: 'Organ-specific', cardOpen: 'View details',
    count: n => `${n} ${n === 1 ? 'skill' : 'skills'}`, empty: 'No matching skills. Try an organ name or marker.', reset: 'Clear filters',
    startTitle: 'Get started locally', startText: 'Clone the repository and open it in Codex to invoke a skill. Run the image tools with Python 3.12 and uv.',
    fullGuide: 'Open the full guide', installDocs: 'README_EN.md#installation-and-image-analysis', tabLabel: 'Command examples', tabInstall: 'Install', tab2d: '2D brightfield',
    tab3d: '3D fluorescence', tabMask: 'Import a mask', copy: 'Copy commands', copied: 'Copied', selectText: 'Text selected. You can copy it manually.',
    validationTitle: 'Public dataset validation', validationText: '2D brightfield instance segmentation · One-to-one matching at IoU ≥ 0.5', validationReport: 'View validation record',
    tableDataset: 'Dataset and settings', tableFields: 'Fields', tableF1: 'Object F1', tableCount: 'Count MAE', rowGut: 'Human intestine · default',
    rowGutMin: 'Human intestine · minimum size 1', rowBrainA: 'Human brain · Lab A', rowBrainB: 'Human brain · Lab B',
    validationNoteTitle: 'What the results support',
    validation2d: 'Dense intestinal fields had many missed objects. Both brain data groups performed poorly for automatic counts. Use manually reviewed or locally validated masks for similar images.',
    validation3d: 'Public colon and pancreatic stacks exercised the native 3D workflow. Volume accuracy still needs independent, registered 3D annotations.',
    footerText: 'Research skills and local organoid image analysis', docsLanguages: 'README languages', close: 'Close', detailFocus: 'Questions it can help answer',
    detailEvidence: 'Evidence to bring', detailPrompt: 'Use in Codex', copyPrompt: 'Copy example prompt', source: 'Read SKILL.md', matrix: 'Evidence guide'
  }
};

const skills = [
  {
    organ: 'analysis', keywords: 'image segmentation counting 2d 3d mask microscopy organoid general 明场 荧光 掩膜 分割 计数 体积',
    zh: ['通用类器官分析', '整理跨器官或来源未知的样本，核对图像量化、样本身份和功能证据。',
      ['按样本关联图像、检测孔、对象和时间点。', '检查分割、计数和二维或三维测量的复核状态。', '区分已有证据、可解释的不一致和未解决的冲突。'],
      '样本清单、原始图像或掩膜、已有的量化结果。身份或功能判断还需可关联的分子、组织或功能读数。',
      '关联这些图像和样本表，报告可复核的形态结论，并指出哪些样本的身份仍待确认。'],
    en: ['General organoid analysis', 'Connect images and sample evidence across organs or when tissue origin is unknown.',
      ['Link images, wells, objects, and time points by sample.', 'Review segmentation, counts, and 2D or 3D measurements.', 'Distinguish supported findings from unresolved conflicts.'],
      'Sample records, raw images or masks, and available measurements. Link molecular, tissue, or functional evidence to the same sample when assessing identity or function.',
      'Link these images to the sample sheet, report reviewable morphology findings, and flag the samples whose identity needs confirmation.']
  },
  {
    organ: 'intestine', keywords: 'enteroid colonoid small intestine colon CDX2 EPCAM MUC2 OLFM4 intestinal gut polarity 肠道 回肠 结肠 极性',
    zh: ['肠道类器官', '判读肠上皮、肠段和细胞组成，区分极性、成熟度和屏障读数。',
      ['核对取材肠段与图谱匹配的区域和阶段。', '比较出芽、腔样形态与细胞群的空间定位。', '按极性、作用侧和对照解释屏障或转运结果。'],
      '肠段与物种记录、染色或表达、匹配的图谱，以及示踪物的添加侧、位置和功能对照。',
      '判断这批样本的肠上皮身份和肠段证据，核查极性及屏障读数的解释范围。'],
    en: ['Intestinal organoids', 'Assess epithelial identity, intestinal region, cell composition, polarity, and barrier readouts.',
      ['Compare the recorded segment with atlas region and stage.', 'Link budding and luminal morphology to the localization of cell populations.', 'Interpret barrier or transport readouts in the context of polarity and controls.'],
      'Intestinal region and species, staining or expression, a matched reference, and the side of tracer addition and relevant controls.',
      'Assess intestinal epithelial and regional identity, then review polarity and the interpretation of the barrier readouts.']
  },
  {
    organ: 'liver', keywords: 'hepatic hepatocyte cholangiocyte biliary ALB HNF4A KRT19 SOX9 EPCAM 肝胆 肝细胞 胆管 白蛋白',
    zh: ['肝脏类器官', '区分肝细胞样和胆管样成分，核查混合模型、成熟度与分泌证据。',
      ['追溯肝胆取材部位和起始细胞。', '区分同细胞表达、区室共存和混池信号。', '逐项检查白蛋白、代谢或转运读数的空白与参照。'],
      '样本来源、细胞或区室定位、肝原位参考，以及带空白和归一化的代谢或分泌读数。',
      '根据样本来源和定位区分肝细胞样与胆管样成分，并评估白蛋白读数可支持的结论。'],
    en: ['Liver organoids', 'Resolve hepatocyte-like and cholangiocyte-like findings and assess mixed models and functional readouts.',
      ['Trace anatomical origin and starting cells.', 'Distinguish single-cell expression from separate compartments or pooled measurements.', 'Review the blank, normalization, and reference for secretion, metabolism, or transport.'],
      'Sample provenance, spatial or cell-level localization, a liver reference, and functional measurements with blanks and normalization.',
      'Distinguish hepatocyte-like and cholangiocyte-like components and assess what the albumin readout supports.']
  },
  {
    organ: 'brain', keywords: 'neural cortical cortex forebrain HNOCA FOXG1 EMX1 PAX6 MAP2 calcium 脑区 前脑 皮层 神经 钙活动',
    zh: ['脑类器官', '评估前脑与皮层身份、神经组成、空间结构及活动信号。',
      ['对照区域和发育阶段，区分声明来源与当前表型。', '区分图谱相似性和可定位的层样组织。', '按记录粒度解释钙活动和区室间功能读数。'],
      '模型来源、脑区与阶段、区室可定位的切片或堆栈、图谱匹配及可核查的活动记录。',
      '核对脑区身份、层样组织和钙活动证据，保留缺失空间定位的结论边界。'],
    en: ['Brain organoids', 'Assess forebrain and cortical identity, neural composition, organization, and activity.',
      ['Match the reference to region and developmental stage.', 'Distinguish atlas similarity from spatially resolved layering.', 'Interpret calcium activity and connections at the level actually recorded.'],
      'Model origin, region and stage, spatially traceable sections or stacks, atlas mapping, and reviewable activity records.',
      'Assess the evidence for regional identity, tissue layering, and calcium activity, taking spatial coverage into account.']
  },
  {
    organ: 'kidney', keywords: 'renal nephron GATA3 AQP2 LRP2 LTL SLC12A1 collecting duct filtration 肾单位 集合管 滤过 吸收',
    zh: ['肾类器官', '判读肾单位节段与集合系统，核查结构连接和功能信号。',
      ['比较近端、远端及集合系统的阶段相关标志。', '用连续切片或堆栈核对结构相邻与腔道连通。', '将摄取、定向转运和滤过结论对应到具体读数。'],
      '组织或分化记录、节段标志定位、发育参照、配准的连续影像及区室明确的示踪读数。',
      '根据这些切片和读数判断肾单位节段，说明证据是否支持集合系统连接和滤过。'],
    en: ['Kidney organoids', 'Review nephron segments, collecting-system identity, structural connections, and readouts.',
      ['Compare proximal, distal, and collecting-system markers at matched stages.', 'Check adjacency and lumen continuity in serial sections or stacks.', 'Tie uptake, directional transport, and filtration claims to specific readouts.'],
      'Model records, localized segment markers, developmental references, aligned serial images, and compartment-specific tracer results.',
      'Identify supported nephron segments and assess the evidence for collecting-system connections and filtration.']
  },
  {
    organ: 'lung', keywords: 'pulmonary airway alveolar AT1 AT2 SFTPC ABCA3 AGER FOXJ1 surfactant 肺泡 气道 纤毛 分泌',
    zh: ['肺类器官', '区分气道和肺泡成分，评估 AT1、AT2 及过渡候选的证据。',
      ['对照近端／远端来源及发育阶段。', '区分邻近阳性区域与同细胞双阳性。', '解释纤毛活动、胞内蛋白和实际分泌读数。'],
      '近端或远端来源、同细胞或可空间定位的标志物、区域与阶段参照及功能对照。',
      '评估 AT1、AT2 和过渡群的证据，检查相邻染色和分泌读数的解释范围。'],
    en: ['Lung organoids', 'Distinguish airway and alveolar populations and evaluate AT1, AT2, and transitional candidates.',
      ['Check proximal or distal origin and developmental stage.', 'Distinguish neighboring positive regions from double-positive cells.', 'Interpret ciliary activity, intracellular protein, and secretion measurements.'],
      'Proximal or distal origin, localized or cell-level marker measurements, matched references, and functional controls.',
      'Evaluate AT1, AT2, and transitional identity, and interpret nearby staining and secretion measurements.']
  },
  {
    organ: 'pancreas', keywords: 'pancreatic ductal acinar endocrine beta cell PDAC C-peptide INS GCG KRT19 SOX9 胰腺 胰岛 导管 腺房 肿瘤',
    zh: ['胰腺类器官', '区分导管、腺房和内分泌成分，核查分泌读数和肿瘤来源。',
      ['用区域和细胞定位核查外分泌与内分泌身份。', '依据配对的基线、刺激和单位评估分泌结果。', '核对取材病理与当前培养物的配对证据。'],
      '样本来源、胰腺细胞标志、配对的基线和刺激读数。肿瘤判断另需病理及当前培养物的配对资料。',
      '区分这批样本的导管样表型、肿瘤来源和胰岛样功能证据，并标出需要配对核查的数据。'],
    en: ['Pancreatic organoids', 'Distinguish ductal, acinar, and endocrine findings and assess secretion and tumor provenance.',
      ['Check the localization of exocrine and endocrine markers.', 'Review paired baseline and stimulus readouts and measurement units.', 'Compare the pathology record with evidence from the current culture.'],
      'Sample provenance, pancreatic markers, and paired baseline and stimulus measurements. Tumor origin needs records linking pathology to the current culture.',
      'Distinguish ductal phenotype, tumor origin, and islet-like function, and flag the measurements that require matching.']
  }
];

const commands = {
  install: ['git clone https://github.com/zjdevo/organoidskills.git\ncd organoidskills\nuv sync --locked --python 3.12',
    '从项目根目录运行后续命令。', 'Run the remaining commands from the project directory.'],
  '2d': ['uv run --locked organoids setup-model\nuv run --locked organoids analyze --mode brightfield-2d --input data/field01.tif --out runs/field01',
    'setup-model 下载并校验二维自动分割模型。示例路径请替换为你的本地文件。', 'setup-model downloads and verifies the 2D segmentation model. Replace the example input path with your own file.'],
  '3d': ['uv run --locked organoids analyze --mode fluorescence-3d --input data/stack.ome.tif --channel 1 --out runs/stack',
    '选用覆盖整类器官的通道并核对 X、Y、Z 标定。通道下标从 0 开始。', 'Choose a channel that covers the whole organoid and check X, Y, and Z calibration. Channel indices start at 0.'],
  mask: ['uv run --locked organoids analyze --mode brightfield-2d --input data/field01.tif --mask data/field01-labels.tif --out runs/measured',
    '掩膜需与输入图像逐像素对齐。正整数标签标识独立对象，0 表示背景。', 'The mask must align pixel-for-pixel with the image. Positive labels identify instances, and 0 is background.']
};

const byId = id => document.getElementById(id);
const search = byId('skill-search');
const grid = byId('skill-grid');
const dialog = byId('skill-dialog');
const modeTabs = Array.from(document.querySelectorAll('[data-mode]'));
const initialParams = new URLSearchParams(location.search);
let language = initialParams.has('lang') ? (initialParams.get('lang') === 'en' ? 'en' : 'zh') : 'zh';
if (!initialParams.has('lang')) {
  try { if (localStorage.getItem('organoidskills-language') === 'en') language = 'en'; } catch { /* use the default */ }
}
let filter = 'all';
let mode = 'install';
let opener = null;
const feedbackTimers = new WeakMap();
const copy = () => dictionary[language];

function showLanguage() {
  const labels = copy();
  document.documentElement.lang = labels.lang;
  document.title = labels.title;
  document.querySelectorAll('[data-copy]').forEach(node => {
    const value = labels[node.dataset.copy];
    if (Array.isArray(value)) {
      const emphasis = document.createElement('em');
      emphasis.textContent = value[1];
      node.replaceChildren(value[0], document.createElement('br'), emphasis);
    } else {
      node.textContent = value;
    }
  });
  document.querySelectorAll('[data-placeholder]').forEach(node => { node.placeholder = labels[node.dataset.placeholder]; });
  document.querySelectorAll('[data-label]').forEach(node => { node.setAttribute('aria-label', labels[node.dataset.label]); });
  document.querySelectorAll('[data-alt]').forEach(node => { node.alt = labels[node.dataset.alt]; });
  document.querySelectorAll('[data-local-href]').forEach(node => { node.href = `${sourceRoot}/${labels[node.dataset.localHref]}`; });
  byId('language').textContent = language === 'zh' ? 'EN' : '中文';
  byId('language').setAttribute('aria-label', labels.languageLabel);
  renderSkills();
  renderCommand();
  if (dialog.open) syncDialog();
}

function skillUrl(organ) {
  const url = new URL(location.href);
  url.searchParams.set('skill', organ);
  url.searchParams.set('lang', language);
  url.hash = 'skills';
  return url;
}

function renderSkills() {
  const tokens = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const results = skills.filter(skill => {
    const general = skill.organ === 'analysis';
    if (filter === 'general' && !general || filter === 'organ' && general) return false;
    const haystack = [skill.organ, `organoid-${skill.organ}`, skill.keywords, skill.zh[0], skill.en[0], skill[language][1]].join(' ').toLowerCase();
    return tokens.every(token => haystack.includes(token));
  });
  byId('skill-count').textContent = copy().count(results.length);
  if (!results.length) {
    const box = document.createElement('div');
    box.className = 'empty-state';
    const message = document.createElement('p');
    message.textContent = copy().empty;
    const reset = document.createElement('button');
    reset.type = 'button';
    reset.className = 'button secondary';
    reset.textContent = copy().reset;
    reset.addEventListener('click', () => { search.value = ''; applyFilter('all'); search.focus(); });
    box.append(message, reset);
    grid.replaceChildren(box);
    return;
  }
  grid.replaceChildren(...results.map(renderCard));
}

function renderCard(skill) {
  const [title, summary] = skill[language];
  const card = document.createElement('article');
  card.className = skill.organ === 'analysis' ? 'skill-card general' : 'skill-card';
  card.dataset.organ = skill.organ;
  const mark = document.createElement('span');
  mark.className = 'skill-mark';
  mark.setAttribute('aria-hidden', 'true');
  const body = document.createElement('div');
  body.className = 'card-body';
  const id = document.createElement('p');
  id.className = 'skill-id';
  id.textContent = `organoid-${skill.organ}`;
  const heading = document.createElement('h3');
  heading.textContent = title;
  const description = document.createElement('p');
  description.className = 'card-description';
  description.textContent = summary;
  body.append(id, heading, description);
  const link = document.createElement('a');
  link.href = skillUrl(skill.organ);
  link.dataset.skill = skill.organ;
  link.className = 'card-open';
  link.textContent = copy().cardOpen;
  link.setAttribute('aria-label', `${copy().cardOpen} · ${title}`);
  card.append(mark, body, link);
  return card;
}

function applyFilter(next) {
  filter = next;
  document.querySelectorAll('[data-filter]').forEach(button => {
    button.setAttribute('aria-pressed', String(button.dataset.filter === filter));
  });
  renderSkills();
}

function syncDialog() {
  const selected = new URLSearchParams(location.search).get('skill');
  const skill = skills.find(item => item.organ === selected);
  if (!skill) {
    if (dialog.open) dialog.close();
    return;
  }
  const [title, summary, focus, evidence, example] = skill[language];
  byId('dialog-id').textContent = `organoid-${skill.organ}`;
  byId('dialog-title').textContent = title;
  byId('dialog-summary').textContent = summary;
  byId('dialog-focus').replaceChildren(...focus.map(line => {
    const item = document.createElement('li');
    item.textContent = line;
    return item;
  }));
  byId('dialog-evidence').textContent = evidence;
  byId('dialog-prompt').textContent = `$organoid-${skill.organ} ${example}`;
  byId('skill-source').href = `${skillRoot}/organoid-${skill.organ}/SKILL.md`;
  const matrixPath = skill.organ === 'analysis' ? 'organoid-analysis/static/core/evidence.md' : `organoid-${skill.organ}/references/evidence-matrix.md`;
  byId('skill-matrix').href = `${skillRoot}/${matrixPath}`;
  byId('dialog-feedback').hidden = true;
  if (!dialog.open) dialog.showModal();
}

function renderCommand() {
  const [code, zhHelp, enHelp] = commands[mode];
  byId('command-code').textContent = code;
  byId('command-help').textContent = language === 'zh' ? zhHelp : enHelp;
  byId('command-panel').setAttribute('aria-labelledby', `tab-${mode}`);
  modeTabs.forEach(button => {
    const active = button.dataset.mode === mode;
    button.setAttribute('aria-selected', String(active));
    button.tabIndex = active ? 0 : -1;
  });
}

async function copyText(element, status) {
  clearTimeout(feedbackTimers.get(status));
  try {
    await navigator.clipboard.writeText(element.textContent);
    status.textContent = copy().copied;
  } catch {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(element);
    selection.removeAllRanges();
    selection.addRange(range);
    status.textContent = copy().selectText;
  }
  status.hidden = false;
  feedbackTimers.set(status, setTimeout(() => { status.hidden = true; }, 3200));
}

search.addEventListener('input', renderSkills);
byId('filters').addEventListener('click', event => {
  const button = event.target.closest('[data-filter]');
  if (button) applyFilter(button.dataset.filter);
});

grid.addEventListener('click', event => {
  const link = event.target.closest('[data-skill]');
  if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  opener = link;
  history.pushState({ fromCatalog: true }, '', link.href);
  syncDialog();
});

dialog.addEventListener('close', () => {
  const url = new URL(location.href);
  if (url.searchParams.has('skill')) {
    if (history.state?.fromCatalog) {
      history.back();
    } else {
      url.searchParams.delete('skill');
      history.replaceState({}, '', url);
    }
  }
  if (opener?.isConnected) opener.focus({ preventScroll: true });
});

dialog.addEventListener('click', event => {
  if (event.target === dialog) {
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
  }
});

window.addEventListener('popstate', syncDialog);
byId('language').addEventListener('click', () => {
  language = language === 'zh' ? 'en' : 'zh';
  try { localStorage.setItem('organoidskills-language', language); } catch { /* private storage may be disabled */ }
  const url = new URL(location.href);
  url.searchParams.set('lang', language);
  history.replaceState(history.state, '', url);
  showLanguage();
});

modeTabs.forEach(button => {
  button.addEventListener('click', () => { mode = button.dataset.mode; renderCommand(); });
  button.addEventListener('keydown', event => {
    const index = modeTabs.indexOf(button);
    const next = { ArrowLeft: (index + modeTabs.length - 1) % modeTabs.length,
      ArrowRight: (index + 1) % modeTabs.length, Home: 0, End: modeTabs.length - 1 }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    mode = modeTabs[next].dataset.mode;
    renderCommand();
    modeTabs[next].focus();
  });
});

byId('copy-command').addEventListener('click', () => copyText(byId('command-code'), byId('feedback')));
byId('copy-prompt').addEventListener('click', () => copyText(byId('dialog-prompt'), byId('dialog-feedback')));
showLanguage();
syncDialog();
