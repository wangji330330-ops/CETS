'use strict';
/* =========================================================================
   CET-4 冲刺 · 单页应用（无框架、无构建）
   数据来自 data/content.js（window.CET4_CONTENT）；若云端有更新版本，
   会缓存到 localStorage 并在下次启动时优先使用。
   ========================================================================= */

const SITE = 'https://wangji330330-ops.github.io/CETS/';
const LS_STATE = 'cet4.state.v1';
const LS_CONTENT = 'cet4.content.v1';
const LS_META = 'cet4.meta.v1';
const LOCAL_VERSION = 1;              // 与 data/version.json 的 versionCode 对应

const THEMES = {
  tech: '科技AI', edu: '教育学习', env: '环境能源', health: '健康医疗',
  work: '经济职场', culture: '社会文化', media: '媒体信息', emo: '情绪人际',
  gov: '政策城市', argue: '论证学术', data: '数据趋势', verb: '万能替换'
};

/* ---------------- 数据装载 ---------------- */
function loadContent() {
  const bundled = window.CET4_CONTENT || { v: 0, words: [], phrases: [], syn: [], scenes: [], topics: [], plan: [], tips: [], templates: [], lexicon: [], upgrade: [] };
  let remote = null;
  try { remote = JSON.parse(localStorage.getItem(LS_CONTENT) || 'null'); } catch (e) { remote = null; }
  if (remote && remote.v > (bundled.v || 0)) return remote;
  return bundled;
}
const DATA = loadContent();
DATA.words = DATA.words || [];
DATA.phrases = DATA.phrases || [];
DATA.syn = DATA.syn || [];
DATA.upgrade = DATA.upgrade || [];
DATA.scenes = DATA.scenes || [];
DATA.topics = DATA.topics || [];
DATA.plan = DATA.plan || [];
DATA.tips = DATA.tips || [];
DATA.templates = DATA.templates || [];
DATA.lexicon = DATA.lexicon || [];

const WORDS = DATA.words.map((w, i) => ({
  id: (w.w || '').toLowerCase().trim(),
  w: w.w, p: w.p || '', z: w.z || '', e: w.e || '',
  t: w.t || 'verb', l: w.l || 2, i
}));
const BY_ID = Object.fromEntries(WORDS.map(w => [w.id, w]));
const EXAM = new Date((DATA.meta && DATA.meta.exam) || '2026-12-12T09:00:00+08:00');

/* ---------------- 状态 ---------------- */
const DEFAULT_STATE = {
  theme: 'light', words: {}, stars: {}, wrong: {}, days: {}, plan: {},
  streak: 0, lastDay: '', quiz: { total: 0, right: 0 }
};
let state = loadState();

function loadState() {
  try {
    const raw = JSON.parse(localStorage.getItem(LS_STATE) || 'null');
    return Object.assign({}, DEFAULT_STATE, raw || {});
  } catch (e) { return Object.assign({}, DEFAULT_STATE); }
}
function save() { try { localStorage.setItem(LS_STATE, JSON.stringify(state)); } catch (e) {} }

/* ---------------- 小工具 ---------------- */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0;[a[i], a[j]] = [a[j], a[i]]; } return a; };
const short = z => {
  const s = String(z || '')
    .replace(/（[^）]*）/g, '').replace(/\([^)]*\)/g, '')
    .split(/[；;]/)[0].split('——')[0].trim();
  return s || String(z || '');
};
const clamp = (n, a, b) => Math.max(a, Math.min(b, n));
const todayKey = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const dayDiff = (a, b) => Math.round((new Date(b + 'T00:00:00') - new Date(a + 'T00:00:00')) / 86400000);

let toastTimer = null;
function toast(msg) {
  const t = $('#toast'); t.textContent = msg; t.classList.add('show');
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove('show'), 1800);
}
function speak(text) {
  if (!('speechSynthesis' in window)) return toast('当前环境不支持朗读');
  try {
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = 'en-US'; u.rate = 0.92;
    window.speechSynthesis.speak(u);
  } catch (e) { toast('朗读失败'); }
}
function openSheet(title, html) {
  $('#sheetTitle').textContent = title;
  $('#sheetBody').innerHTML = html;
  $('#sheet').hidden = false;
}
function closeSheet() { $('#sheet').hidden = true; }
$('#sheetClose').onclick = closeSheet;
$('#sheet').addEventListener('click', e => { if (e.target.id === 'sheet') closeSheet(); });

/* ---------------- 学习记录 ---------------- */
const INTERVALS = [0, 1, 2, 4, 7, 15]; // 天，按记忆盒递增

function box(w) { const s = state.words[w.id]; return s ? s.box : -1; }
function isDue(w) { const s = state.words[w.id]; return s && s.due <= Date.now(); }
function todayStat() {
  const k = todayKey();
  if (!state.days[k]) state.days[k] = { n: 0, tasks: {} };
  return state.days[k];
}
function markActive() {
  const k = todayKey();
  if (state.lastDay === k) return;
  const prev = state.lastDay;
  state.streak = prev && dayDiff(prev, k) === 1 ? (state.streak || 0) + 1 : 1;
  state.lastDay = k;
  save();
}
function rate(w, kind) {
  const s = state.words[w.id] || (state.words[w.id] = { box: 0, due: 0, seen: 0, right: 0 });
  s.seen = (s.seen || 0) + 1;
  if (kind === 'again') { s.box = 0; s.due = Date.now() + 10 * 60 * 1000; }
  else if (kind === 'hard') { s.box = clamp((s.box || 0) + 1, 0, 2); s.due = Date.now() + INTERVALS[s.box] * 864e5; }
  else { s.box = clamp((s.box || 0) + 2, 0, 5); s.right = (s.right || 0) + 1; s.due = Date.now() + INTERVALS[s.box] * 864e5; }
  markActive();
  todayStat().n++;
  save();
}

/* ---------------- 词表筛选 / 队列 ---------------- */
function buildQueue(limit = 20) {
  const due = WORDS.filter(isDue).sort((a, b) => state.words[a.id].due - state.words[b.id].due);
  const fresh = WORDS.filter(w => !state.words[w.id]).sort((a, b) => (a.l - b.l) || (a.i - b.i));
  const out = due.slice(0, limit);
  if (out.length < limit) out.push(...fresh.slice(0, limit - out.length));
  return out;
}
function masteredCount() { return WORDS.filter(w => (state.words[w.id] || {}).box >= 3).length; }
function studiedCount() { return Object.keys(state.words).length; }
function quizAcc() { const q = state.quiz; return q.total ? Math.round(q.right / q.total * 100) : 0; }

/* ---------------- 首页 ---------------- */
function daysLeft() { return Math.max(0, Math.ceil((EXAM - new Date()) / 864e5)); }
function planIndex() {
  // 计划第一天 = 2026-11-30；超出范围时夹在 1..13
  const start = '2026-11-30';
  const d = dayDiff(start, todayKey()) + 1;
  return clamp(d, 1, DATA.plan.length || 13);
}

function viewHome() {
  const st = todayStat();
  const goal = 20;
  const pct = clamp(Math.round(st.n / goal * 100), 0, 100);
  const day = planIndex();
  const plan = DATA.plan.find(p => p.day === day) || DATA.plan[0] || { tasks: [], note: '' };
  const topic = DATA.topics.length ? DATA.topics[(day - 1) % DATA.topics.length] : null;

  return `
  <section class="hero fade">
    <div class="between" style="align-items:flex-start">
      <div>
        <div class="day">距 ${EXAM.getMonth() + 1} 月 ${EXAM.getDate()} 日笔试</div>
        <div class="big">${daysLeft()} <span style="font-size:15px;font-weight:600;opacity:.85">天</span></div>
        <div class="line">连续打卡 ${state.streak || 0} 天 · 已学 ${studiedCount()}/${WORDS.length} 词</div>
      </div>
      <div class="ring" style="--p:${pct}"><b>${st.n}/${goal}</b></div>
    </div>
    <div class="row" style="margin-top:14px;gap:8px">
      <button class="btn sm" style="background:rgba(255,255,255,.16);border-color:rgba(255,255,255,.28);color:#fff" data-go="words">继续背词</button>
      <button class="btn sm" style="background:rgba(255,255,255,.16);border-color:rgba(255,255,255,.28);color:#fff" data-go="quiz">测一测</button>
    </div>
  </section>

  ${(!(window.CET4Native && window.CET4Native.platform) && !state.hideInstall) ? `<div class="card" style="margin-top:12px;background:linear-gradient(180deg,var(--accent-soft),transparent)">
    <div class="between"><b>装到手机上，离线也能背</b><span class="tag">Android</span></div>
    <p class="sub" style="margin:6px 0 10px">APK 约 0.2 MB，词库内置；启动时自动检查新版本与内容更新。</p>
    <div class="row" style="gap:8px">
      <a class="btn primary sm" href="download/cet4.apk" download>下载 APK</a>
      <button class="btn sm ghost" data-act="hide-install">以后再说</button>
    </div>
  </div>` : ''}

  <div class="h1">今日任务 <span class="sub">第 ${day} / ${DATA.plan.length} 天</span></div>
  <div class="card">
    ${(plan.tasks || []).map((t, i) => {
      const done = !!(st.tasks && st.tasks[i]);
      return `<div class="task ${done ? 'done' : ''}" data-task="${i}">
        <div class="cb">${done ? '✓' : ''}</div>
        <div><div class="tt">${esc(t)}</div>${i === 0 ? `<div class="dd">${esc(plan.note || '')}</div>` : ''}</div>
      </div>`;
    }).join('')}
  </div>

  <div class="h1">快速开始</div>
  <div class="quick">
    <button data-go="words"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5z"/></svg>背 20 词</button>
    <button data-go="quiz"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="4"/><path d="M8 12l3 3 5-6"/></svg>测 10 题</button>
    <button data-act="cheat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 5h16M4 12h10M4 19h7"/></svg>速查卡</button>
  </div>

  ${topic ? `<div class="h1">今天看一个话题</div>
  <div class="card">
    <div class="between"><b>${esc(topic.title)}</b><span class="tag">${esc(topic.type || '预测')}</span></div>
    <p class="sub" style="margin:8px 0">${esc(topic.why || '')}</p>
    <div class="sub" style="color:var(--ink);font-size:13px">${esc(topic.words || '')}</div>
    <div class="tmpl mt">${esc(topic.sentence || '')}</div>
  </div>` : ''}

  <div class="h1">数据</div>
  <div class="grid3">
    <div class="stat"><b>${masteredCount()}</b><span>已掌握</span></div>
    <div class="stat"><b>${Object.keys(state.stars).length}</b><span>收藏</span></div>
    <div class="stat"><b>${quizAcc()}%</b><span>答题正确率</span></div>
  </div>`;
}

/* ---------------- 词卡 ---------------- */
let deck = { list: [], i: 0, flipped: false };
let wordsMode = 'card';
let listQuery = '';
let listTheme = 'all';

function viewWords() {
  const tabs = `<div class="scroller" style="margin:12px 0 6px">
    ${[['card', '卡片'], ['list', '词表'], ['star', '收藏']].map(([k, n]) =>
    `<button class="pill ${wordsMode === k ? 'on' : ''}" data-wmode="${k}">${n}</button>`).join('')}
  </div>`;
  if (wordsMode === 'card') return tabs + viewDeck();
  if (wordsMode === 'star') return tabs + viewStarList();
  return tabs + viewList();
}

function viewDeck() {
  if (!deck.list.length) {
    deck.list = buildQueue(20); deck.i = 0; deck.flipped = false;
  }
  const total = deck.list.length;
  if (deck.i >= total) {
    return `<div class="card" style="margin-top:10px;text-align:center;padding:34px 18px">
      <div style="font-size:34px">🎉</div>
      <b style="display:block;margin:10px 0 4px;font-size:17px">这一组背完了</b>
      <div class="sub">共 ${total} 词 · 今天累计 ${todayStat().n} 词</div>
      <div class="row" style="justify-content:center;margin-top:16px;gap:10px">
        <button class="btn primary" data-act="newdeck">再来一组</button>
        <button class="btn" data-go="quiz">去测一测</button>
      </div>
    </div>`;
  }
  const w = deck.list[deck.i];
  const starred = !!state.stars[w.id];
  return `
  <div class="between" style="margin-top:8px">
    <span class="sub mono">${deck.i + 1} / ${total}</span>
    <div class="row" style="gap:6px">
      <button class="icon-btn" data-act="spk-cur" aria-label="朗读">🔊</button>
      <button class="icon-btn" data-act="star-cur" aria-label="收藏" style="${starred ? 'color:var(--amber);border-color:var(--amber)' : ''}">${starred ? '★' : '☆'}</button>
    </div>
  </div>
  <div class="prog"><i style="width:${(deck.i / total) * 100}%"></i></div>

  <div class="fc-wrap">
    <div class="fc ${deck.flipped ? 'flip' : ''}" id="fc">
      <div class="face front">
        <div class="word">${esc(w.w)}</div>
        <div class="pos">${esc(w.p)} · ${esc(THEMES[w.t] || '')}${w.l === 1 ? ' · 核心' : ''}</div>
        <div class="hint">点一下看释义</div>
      </div>
      <div class="face back">
        <div class="zh">${esc(w.z)}</div>
        ${w.e ? `<div class="ex">${esc(w.e)}</div>` : ''}
        <div class="hint">记住了就往下走 →</div>
      </div>
    </div>
  </div>

  <div class="rate">
    <button class="btn again" data-rate="again">不认识</button>
    <button class="btn hard" data-rate="hard">模糊</button>
    <button class="btn easy" data-rate="easy">认识</button>
  </div>
  <div class="strip">
    <div><b>${todayStat().n}</b><span>今日已背</span></div>
    <div><b>${WORDS.filter(isDue).length}</b><span>待复习</span></div>
    <div><b>${masteredCount()}</b><span>已掌握</span></div>
  </div>
  <p class="sub" style="margin-top:12px;text-align:center">不认识的词 10 分钟后会再出现；连续按\"认识\"会进入 1→2→4→7→15 天的长间隔复习</p>`;
}

function viewList() {
  const q = listQuery.trim().toLowerCase();
  const all = WORDS.filter(w =>
    (listTheme === 'all' || w.t === listTheme) &&
    (!q || w.w.toLowerCase().includes(q) || w.z.toLowerCase().includes(q))
  );
  const list = all.slice(0, 300);
  return `
  <div class="row" style="margin:10px 0 8px">
    <input id="search" class="btn" style="flex:1;text-align:left;font-weight:400" placeholder="搜索单词或中文" value="${esc(listQuery)}">
  </div>
  <div class="scroller">
    <button class="pill ${listTheme === 'all' ? 'on' : ''}" data-theme-filter="all">全部 ${WORDS.length}</button>
    ${Object.entries(THEMES).map(([k, n]) => {
    const c = WORDS.filter(w => w.t === k).length;
    return c ? `<button class="pill ${listTheme === k ? 'on' : ''}" data-theme-filter="${k}">${n} ${c}</button>` : '';
  }).join('')}
  </div>
  <div class="sub" style="margin:8px 0 4px">共 ${all.length} 词${all.length > list.length ? `，显示前 ${list.length} 个` : ''}（点开看例句与搭配）</div>
  <div class="card" style="padding:4px 14px">
    ${list.map(w => {
    const b = box(w);
    return `<div class="listrow" data-word="${esc(w.id)}">
        <div style="min-width:0">
          <b style="font-size:15px">${esc(w.w)}</b>
          <div class="sub" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(w.z)}</div>
        </div>
        <span class="tag ${b >= 3 ? '' : 'grey'}">${b < 0 ? '新' : b >= 3 ? '掌握' : '盒' + (b + 1)}</span>
      </div>`;
  }).join('') || '<div class="empty">没有匹配的词</div>'}
  </div>`;
}

function viewStarList() {
  const ids = Object.keys(state.stars).filter(id => BY_ID[id]);
  if (!ids.length) return `<div class="empty">还没有收藏。背词时点右上角 ☆ 收藏生词。</div>`;
  return `<div class="card" style="padding:4px 14px">
    ${ids.map(id => {
    const w = BY_ID[id];
    return `<div class="listrow" data-word="${esc(w.id)}">
      <div><b>${esc(w.w)}</b><div class="sub">${esc(w.z)}</div></div>
      <button class="icon-btn" data-unstar="${esc(w.id)}">★</button></div>`;
  }).join('')}
  </div>`;
}

function wordSheet(w) {
  const b = box(w);
  openSheet(w.w, `
    <div class="sub" style="margin-bottom:8px">${esc(w.p)} · ${esc(THEMES[w.t] || '')} · ${b < 0 ? '未学' : '记忆盒 ' + (b + 1)}</div>
    <p style="font-size:16px;font-weight:600;margin:0 0 10px">${esc(w.z)}</p>
    ${w.e ? `<div class="tmpl">${esc(w.e)}</div>` : ''}
    <div class="row" style="margin-top:14px;gap:8px">
      <button class="btn" data-act="spk-word" data-text="${esc(w.w)}">🔊 朗读</button>
      <button class="btn" data-star="${esc(w.id)}">${state.stars[w.id] ? '★ 取消收藏' : '☆ 收藏'}</button>
    </div>`);
}

/* ---------------- 测一测 ---------------- */
let quiz = null;

function makeQuestion(type) {
  if (type === 'syn' && DATA.syn.length >= 4) {
    const item = DATA.syn[Math.random() * DATA.syn.length | 0];
    const others = shuffle(DATA.syn.filter(s => s.b !== item.b)).slice(0, 3).map(s => s.b);
    return { type, prompt: item.a, sub: '选出最接近的替换表达', answer: item.b, options: shuffle([item.b, ...others]) };
  }
  const pool = WORDS.filter(w => w.z && w.z.length > 2);
  const w = pool[Math.random() * pool.length | 0];
  const distractor = shuffle(pool.filter(x => x.id !== w.id && (x.p || '') === (w.p || '')));
  const back = shuffle(pool.filter(x => x.id !== w.id));
  const cand = (distractor.length >= 3 ? distractor : back).slice(0, 3);
  if (type === 'zh') {
    return { type, prompt: short(w.z), sub: '选出对应的英文', answer: w.w, options: shuffle([w.w, ...cand.map(x => x.w)]), word: w };
  }
  return { type, prompt: w.w, sub: '选出正确的中文意思', answer: short(w.z), options: shuffle([short(w.z), ...cand.map(x => short(x.z))]), word: w };
}

function startQuiz() {
  const types = ['en', 'zh', 'syn'];
  const qs = [];
  for (let i = 0; i < 10; i++) qs.push(makeQuestion(types[i % 3]));
  quiz = { qs, i: 0, right: 0, wrong: [], answered: false };
  render();
}

function planSheet(day) {
  const p = DATA.plan.find(x => String(x.day) === String(day));
  if (!p) return;
  const done = !!state.plan[p.day];
  openSheet(`D${p.day} · ${p.week} ${p.date}`, `
    <ul style="padding-left:18px;font-size:14px;line-height:1.95;margin:0 0 8px">
      ${(p.tasks || []).map(t => `<li>${esc(t)}</li>`).join('')}
    </ul>
    ${p.note ? `<div class="tmpl">${esc(p.note)}</div>` : ''}
    <button class="btn ${done ? '' : 'primary'} block mt" data-plan-done="${p.day}">${done ? '取消打卡' : '标记今天完成'}</button>`);
}

function viewQuiz() {
  if (!quiz) {
    return `<div class="h1">测一测</div>
    <div class="card">
      <div class="h2"><span class="dot"></span>10 道题，三种题型</div>
      <div class="kv"><b>英 → 中</b><span>选出正确释义，考"认得"</span></div>
      <div class="kv"><b>中 → 英</b><span>反向回忆，考"想得起"</span></div>
      <div class="kv"><b>同义替换</b><span>四级阅读的命门，考"换得动"</span></div>
      <p class="sub" style="margin-top:12px">题库共 ${WORDS.length} 词 + ${DATA.syn.length} 组同义替换，每次随机抽题。</p>
      <button class="btn primary block mt" data-act="start-quiz">开始 10 题</button>
    </div>
    <div class="h1">错题本</div>
    <div class="card" style="padding:4px 14px">
      ${Object.keys(state.wrong).filter(id => BY_ID[id]).length
        ? Object.keys(state.wrong).filter(id => BY_ID[id]).slice(0, 30).map(id => {
          const w = BY_ID[id];
          return `<div class="listrow" data-word="${esc(id)}"><div><b>${esc(w.w)}</b><div class="sub">${esc(w.z)}</div></div>
            <span class="tag amber">错 ${state.wrong[id]} 次</span></div>`;
        }).join('')
        : '<div class="empty">还没有错题，先做一组试试</div>'}
    </div>`;
  }
  if (quiz.i >= quiz.qs.length) return viewQuizResult();

  const q = quiz.qs[quiz.i];
  const opts = q.options.map((o, i) => {
    let cls = 'opt';
    if (quiz.answered) {
      if (o === q.answer) cls += ' right';
      else if (o === quiz.picked) cls += ' wrong';
      else cls += ' dim';
    }
    return `<button class="${cls}" data-opt="${i}" ${quiz.answered ? 'disabled' : ''}>
      <span class="k">${'ABCD'[i]}</span><span>${esc(o)}</span></button>`;
  }).join('');

  return `
  <div class="between" style="margin-top:12px">
    <span class="sub mono">第 ${quiz.i + 1} / ${quiz.qs.length} 题 · 已对 ${quiz.right}</span>
    <span class="tag">${q.type === 'syn' ? '同义替换' : q.type === 'zh' ? '中→英' : '英→中'}</span>
  </div>
  <div class="prog"><i style="width:${(quiz.i / quiz.qs.length) * 100}%"></i></div>
  <div class="card" style="margin-top:12px">
    <div class="qtext">${esc(q.prompt)}</div>
    <div class="qsub">${esc(q.sub)}</div>
  </div>
  <div style="margin-top:14px">${opts}</div>
  ${quiz.answered && q.word ? `<div class="card" style="margin-top:6px;padding:12px 14px">
      <div class="row" style="gap:8px"><b>${esc(q.word.w)}</b><span class="tag grey">${esc(q.word.p)}</span></div>
      <div class="sub" style="margin-top:4px">${esc(q.word.z)}</div>
      ${q.word.e ? `<div class="ex" style="font-size:12.5px;color:var(--muted);margin-top:6px;border-left:3px solid var(--accent);padding-left:8px">${esc(q.word.e)}</div>` : ''}
    </div>` : ''}
  ${quiz.answered ? `<button class="btn primary block" data-act="next-q">${quiz.i + 1 === quiz.qs.length ? '看结果' : '下一题'}</button>` : ''}`;
}

function viewQuizResult() {
  const pct = Math.round(quiz.right / quiz.qs.length * 100);
  const word = pct >= 80 ? '稳！这个正确率过 425 没问题' : pct >= 60 ? '还行，错题再过一遍' : '偏低，回到词卡再背一组';
  return `<div class="h1">本组结果</div>
  <div class="card" style="text-align:center;padding:26px">
    <div style="font-size:40px;font-weight:800;color:var(--accent)">${pct}%</div>
    <div class="sub" style="margin-top:4px">${quiz.right} / ${quiz.qs.length} 正确 · ${word}</div>
  </div>
  ${quiz.wrong.length ? `<div class="card"><div class="h2"><span class="dot"></span>错题回顾</div>
    ${quiz.wrong.map(x => `<div class="kv"><b>${esc(x.q)}</b><span>${esc(x.a)}</span></div>`).join('')}
  </div>` : ''}
  <div class="row" style="margin-top:14px;gap:10px">
    <button class="btn primary" style="flex:1" data-act="start-quiz">再来一组</button>
    <button class="btn" style="flex:1" data-go="words">去背词</button>
  </div>`;
}

/* ---------------- 技巧 ---------------- */
let openAcc = {};

function viewLearn() {
  return `<div class="h1">技巧与模板</div>
  <p class="sub">按考试顺序排：听力 → 阅读 → 翻译 → 写作 → 考场。点开看要点，都是能直接用的。</p>
  ${DATA.tips.map(t => `
    <div class="acc ${openAcc[t.id] ? 'open' : ''}" data-acc="${t.id}">
      <button data-acc-toggle="${t.id}">
        <span>${esc(t.title)}</span>
        <svg class="chev" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 9l6 6 6-6"/></svg>
      </button>
      <div class="body">${t.items.map(it => `<p><span class="k">${esc(it.h)}</span>${esc(it.t)}</p>`).join('')}</div>
    </div>`).join('')}

  <div class="h1">写作模板</div>
  <div class="scroller">
    ${DATA.templates.map((t, i) => `<button class="pill ${i === 0 ? 'on' : ''}" data-tmpl="${i}">${esc(t.name)}</button>`).join('')}
  </div>
  <div class="card"><div id="tmplBox" class="tmpl">${esc(DATA.templates[0] ? DATA.templates[0].body : '')}</div>
    <div class="sub" id="tmplScene" style="margin-top:8px">${esc(DATA.templates[0] ? DATA.templates[0].scene : '')}</div>
  </div>

  <div class="h1">翻译词库</div>
  ${DATA.lexicon.map(l => `<div class="card">
    <div class="h2"><span class="dot"></span>${esc(l.cat)}</div>
    <div style="display:flex;flex-wrap:wrap;gap:6px">
      ${l.items.map(it => `<span class="tag grey" style="font-weight:500">${esc(it.en)} ${esc(it.zh)}</span>`).join('')}
    </div></div>`).join('')}

  <div class="h1">听力 12 场景</div>
  <div class="scroller">
    ${DATA.scenes.map((s, i) => `<button class="pill ${i === 0 ? 'on' : ''}" data-scene="${i}">${esc(s.name)}</button>`).join('')}
  </div>
  <div class="card"><div id="sceneBox" style="display:flex;flex-wrap:wrap;gap:6px">
    ${(DATA.scenes[0] ? DATA.scenes[0].words : []).map(w => `<span class="tag grey" style="font-weight:500">${esc(w)}</span>`).join('')}
  </div></div>`;
}

/* ---------------- 我的 ---------------- */
function viewMe() {
  const st = todayStat();
  const planDone = Object.keys(state.plan).filter(k => state.plan[k]).length;
  const native = window.CET4Native && window.CET4Native.versionName;
  const verLabel = native ? ('v' + window.CET4Native.versionName() + ' · App') : 'v1.0.0 · 网页版';
  return `<div class="h1">我的</div>
  <div class="card">
    <div class="between"><b>学习概览</b><span class="tag">连续 ${state.streak || 0} 天</span></div>
    <div class="grid3" style="margin-top:12px">
      <div class="stat"><b>${studiedCount()}</b><span>学过</span></div>
      <div class="stat"><b>${masteredCount()}</b><span>掌握</span></div>
      <div class="stat"><b>${quizAcc()}%</b><span>正确率</span></div>
    </div>
    <div class="sub" style="margin-top:10px">今日已学 ${st.n} 词 · 题库 ${WORDS.length} 词 / ${DATA.phrases.length} 词组 / ${DATA.syn.length} 组替换</div>
  </div>

  <div class="h1">13 天计划 <span class="sub">${planDone}/${DATA.plan.length} 天已打卡</span></div>
  <div class="card" style="padding:2px 14px">
  ${DATA.plan.map(p => {
    const done = !!state.plan[p.day];
    const today = p.day === planIndex();
    return `<div class="listrow" data-plansheet="${p.day}" style="${today ? 'background:var(--accent-soft);border-radius:10px;padding-left:8px;padding-right:8px' : ''}">
      <div class="row" style="min-width:0;gap:10px">
        <b style="width:32px;flex:none;color:${today ? 'var(--accent)' : 'inherit'}">D${p.day}</b>
        <div style="min-width:0">
          <div style="font-size:13.5px;font-weight:600">${esc(p.week)} · ${esc(p.date)}${today ? ' <span class="tag">今天</span>' : ''}</div>
          <div class="sub" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:190px">${(p.tasks || []).length} 项 · ${esc((p.tasks || [])[0] || '')}</div>
        </div>
      </div>
      <button class="icon-btn" data-plan="${p.day}" style="width:30px;height:30px;border-radius:9px;flex:none;${done ? 'background:var(--accent);color:var(--accent-ink);border-color:transparent' : ''}">${done ? '✓' : ''}</button>
    </div>`;
  }).join('')}
  </div>

  <div class="h1">版本与更新</div>
  <div class="card">
    <div class="listrow"><span>当前版本</span><span class="v" id="verLine">${esc(verLabel)}</span></div>
    <div class="listrow"><span>内容版本</span><span class="v">#${DATA.v || 1} · ${WORDS.length} 词</span></div>
    <div class="listrow"><span>更新检查</span><button class="btn sm" data-act="check-update">立即检查</button></div>
    <div class="listrow"><span>下载 APK</span><a class="btn sm" href="download/cet4.apk" download>下载</a></div>
    <div class="listrow"><span>深色模式</span><button class="btn sm" data-act="toggle-theme">${state.theme === 'dark' ? '已开启' : '关闭'}</button></div>
    <div class="listrow"><span>清空学习记录</span><button class="btn sm" data-act="reset">重置</button></div>
  </div>
  <p class="sub" style="margin:16px 0 0;text-align:center">内容依据近五年四级真题整理 · 仅供学习使用<br>CET-4 冲刺 · 2026 年 12 月</p>`;
}

/* ---------------- 路由与事件 ---------------- */
let tab = 'home';
function render() {
  const v = $('#view');
  const map = { home: viewHome, words: viewWords, quiz: viewQuiz, learn: viewLearn, me: viewMe };
  v.innerHTML = (map[tab] || viewHome)();
  v.classList.remove('fade'); void v.offsetWidth; v.classList.add('fade');
  $$('.tab').forEach(b => b.classList.toggle('active', b.dataset.tab === tab));
  const sub = $('#brandSub');
  if (sub) sub.textContent = { home: '13 天 · 425 保底', words: `词卡 · ${WORDS.length} 词`, quiz: '测一测 · 10 题', learn: '技巧 · 模板 · 词库', me: '我的 · 计划 · 更新' }[tab];
}
function go(t) { tab = t; location.hash = '#/' + t; window.scrollTo({ top: 0 }); render(); }

document.addEventListener('click', e => {
  const t = e.target.closest('[data-go],[data-tab],[data-wmode],[data-rate],[data-act],[data-opt],[data-theme-filter],[data-word],[data-unstar],[data-star],[data-plan],[data-plan-done],[data-plansheet],[data-task],[data-tmpl],[data-scene],[data-acc-toggle],[data-spk]');
  if (!t) return;
  if (t.dataset.go) return go(t.dataset.go);
  if (t.dataset.tab) return go(t.dataset.tab);

  if (t.dataset.wmode) { wordsMode = t.dataset.wmode; return render(); }
  if (t.dataset.rate) {
    const w = deck.list[deck.i];
    rate(w, t.dataset.rate);
    if (t.dataset.rate === 'easy') toast('已记录：认识');
    deck.i++; deck.flipped = false;
    return render();
  }
  if (t.dataset.opt != null) {
    if (!quiz || quiz.answered) return;
    const q = quiz.qs[quiz.i];
    const picked = q.options[+t.dataset.opt];
    quiz.picked = picked; quiz.answered = true;
    if (picked === q.answer) { quiz.right++; state.quiz.right++; }
    else {
      quiz.wrong.push({ q: q.prompt, a: q.answer });
      if (q.word) state.wrong[q.word.id] = (state.wrong[q.word.id] || 0) + 1;
    }
    state.quiz.total++;
    markActive();
    save();
    return render();
  }
  if (t.dataset.themeFilter) { listTheme = t.dataset.themeFilter; return render(); }
  if (t.dataset.word) return wordSheet(BY_ID[t.dataset.word]);
  if (t.dataset.plansheet) return planSheet(t.dataset.plansheet);
  if (t.dataset.planDone) {
    const d = t.dataset.planDone;
    state.plan[d] = !state.plan[d]; markActive(); save(); closeSheet(); return render();
  }
  if (t.dataset.star) {
    const id = t.dataset.star;
    if (state.stars[id]) delete state.stars[id]; else state.stars[id] = 1;
    save(); closeSheet(); render(); return;
  }
  if (t.dataset.unstar) { delete state.stars[t.dataset.unstar]; save(); return render(); }
  if (t.dataset.plan) {
    const d = t.dataset.plan;
    state.plan[d] = !state.plan[d]; markActive(); save(); return render();
  }
  if (t.dataset.task) {
    const i = t.dataset.task; const st = todayStat();
    st.tasks[i] = !st.tasks[i]; save(); return render();
  }
  if (t.dataset.tmpl != null) {
    const i = +t.dataset.tmpl;
    $$('[data-tmpl]').forEach(b => b.classList.toggle('on', +b.dataset.tmpl === i));
    $('#tmplBox').textContent = DATA.templates[i].body;
    $('#tmplScene').textContent = DATA.templates[i].scene;
    return;
  }
  if (t.dataset.scene != null) {
    const i = +t.dataset.scene;
    $$('[data-scene]').forEach(b => b.classList.toggle('on', +b.dataset.scene === i));
    $('#sceneBox').innerHTML = DATA.scenes[i].words.map(w => `<span class="tag grey" style="font-weight:500">${esc(w)}</span>`).join('');
    return;
  }
  if (t.dataset.accToggle) {
    const id = t.dataset.accToggle;
    openAcc[id] = !openAcc[id];
    t.closest('.acc').classList.toggle('open', !!openAcc[id]);
    return;
  }
  const act = t.dataset.act;
  if (act === 'newdeck') { deck = { list: buildQueue(20), i: 0, flipped: false }; return render(); }
  if (act === 'start-quiz') return startQuiz();
  if (act === 'next-q') { quiz.i++; quiz.answered = false; quiz.picked = null; return render(); }
  if (act === 'spk-cur') { const w = deck.list[deck.i]; if (w) speak(w.w); return; }
  if (act === 'spk-word') return speak(t.dataset.text);
  if (act === 'star-cur') {
    const w = deck.list[deck.i];
    if (!w) return;
    if (state.stars[w.id]) delete state.stars[w.id]; else state.stars[w.id] = 1;
    save(); return render();
  }
  if (act === 'toggle-theme') return toggleTheme();
  if (act === 'check-update') return checkUpdate(true);
  if (act === 'reset') {
    if (confirm('确定清空所有学习记录？（收藏、进度、错题都会删除）')) {
      state = Object.assign({}, DEFAULT_STATE); save(); toast('已重置'); render();
    }
    return;
  }
  if (act === 'cheat') return openSheet('考前 30 分钟速查卡', cheatSheet());
  if (act === 'hide-install') { state.hideInstall = true; save(); return render(); }
});

document.addEventListener('input', e => {
  if (e.target.id === 'search') { listQuery = e.target.value; const v = $('#view'); const s = e.target.selectionStart; render(); const n = $('#search'); if (n) { n.focus(); n.setSelectionRange(s, s); } }
});

$('#btnTheme').onclick = toggleTheme;
function toggleTheme() {
  state.theme = state.theme === 'dark' ? 'light' : 'dark';
  applyTheme(); save(); render();
}
function applyTheme() {
  document.documentElement.dataset.theme = state.theme === 'dark' ? 'dark' : 'light';
  const m = document.querySelector('meta[name=theme-color]');
  if (m) m.setAttribute('content', state.theme === 'dark' ? '#0a1220' : '#0f766e');
}

/* 卡片翻转 */
document.addEventListener('click', e => {
  const fc = e.target.closest('#fc');
  if (fc) { deck.flipped = !deck.flipped; fc.classList.toggle('flip', deck.flipped); }
});
window.addEventListener('scroll', () => {
  $('.topbar').classList.toggle('scrolled', window.scrollY > 4);
}, { passive: true });

/* ---------------- 更新 / 云端内容 ---------------- */
async function fetchJSON(url) {
  if (window.CET4Native && window.CET4Native.fetchText) {
    try { return JSON.parse(window.CET4Native.fetchText(url)); } catch (e) { return null; }
  }
  try {
    const r = await fetch(url + (url.includes('?') ? '&' : '?') + 't=' + Date.now(), { cache: 'no-store' });
    if (!r.ok) return null;
    return await r.json();
  } catch (e) { return null; }
}

async function checkUpdate(manual) {
  const remote = await fetchJSON(SITE + 'data/version.json');
  const local = window.CET4Native && window.CET4Native.versionCode ? window.CET4Native.versionCode() : LOCAL_VERSION;
  if (!remote) { if (manual) toast('检查失败：请联网后重试'); return; }
  if ((remote.versionCode || 0) > local) {
    openSheet('发现新版本 v' + remote.versionName, `
      <p class="sub" style="margin-top:0">${esc(remote.notes || '')}</p>
      <div class="kv"><b>新版体积</b><span>${esc(remote.size || '约 0.3 MB')}</span></div>
      <div class="kv"><b>发布时间</b><span>${esc(remote.date || '')}</span></div>
      <button class="btn primary block mt" data-dl="${esc(remote.apk)}">下载并安装</button>
      <p class="sub" style="margin-top:10px">下载完成后点开安装包即可覆盖升级，学习记录不会丢。</p>`);
    return;
  }
  // 内容热更新
  const c = await fetchJSON(SITE + 'data/content.json');
  if (c && (c.v || 0) > (DATA.v || 0)) {
    try { localStorage.setItem(LS_CONTENT, JSON.stringify(c)); } catch (e) {}
    toast('内容已更新到 v' + c.v + '，正在刷新…');
    setTimeout(() => location.reload(), 800);
    return;
  }
  if (manual) toast('已是最新版本 v' + remote.versionName);
}

document.addEventListener('click', e => {
  const dl = e.target.closest('[data-dl]');
  if (!dl) return;
  const url = SITE + dl.dataset.dl.replace(/^\//, '');
  if (window.CET4Native && window.CET4Native.openUrl) window.CET4Native.openUrl(url);
  else window.open(url, '_blank');
});

/* ---------------- 速查卡 ---------------- */
function cheatSheet() {
  return `<div class="h2"><span class="dot"></span>必会 30 词</div>
  <div style="display:flex;flex-wrap:wrap;gap:6px">${DATA.words.filter(w => w.l === 1).slice(0, 30).map(w => `<span class="tag grey" style="font-weight:500">${esc(w.w)} ${esc(w.z.split(/[；;]/)[0])}</span>`).join('')}</div>
  <div class="h2 mt"><span class="dot"></span>5 组同义替换</div>
  ${DATA.syn.slice(0, 5).map(s => `<div class="kv"><b>${esc(s.a)}</b><span>${esc(s.b)}</span></div>`).join('')}
  <div class="h2 mt"><span class="dot"></span>3 个万能句</div>
  <div class="tmpl">It is high time that we took effective measures to ...
Only in this way can we ...
With the rapid development of ..., more and more people ...</div>
  <div class="h2 mt"><span class="dot"></span>考场 5 条</div>
  <div class="kv"><b>1</b><span>听力边听边涂卡，听力一结束答题卡 1 就收走</span></div>
  <div class="kv"><b>2</b><span>阅读先做仔细阅读（20%），选词填空最后</span></div>
  <div class="kv"><b>3</b><span>作文 140–160 词，三段，别贪长</span></div>
  <div class="kv"><b>4</b><span>翻译一句一译，每句必须有主谓</span></div>
  <div class="kv"><b>5</b><span>不会的词用上位词替代，绝不写拼音</span></div>`;
}

/* ---------------- 启动 ---------------- */
(function boot() {
  applyTheme();
  if (location.protocol === 'file:') {
    const l = document.querySelector('link[rel=manifest]');
    if (l) l.remove();  // 本地双击打开时 manifest 会被 CORS 拦，去掉避免控制台报错
  }
  if (location.hash.startsWith('#/')) {
    const t = location.hash.slice(2);
    if (['home', 'words', 'quiz', 'learn', 'me'].includes(t)) tab = t;
  }
  render();
  // 首次进入时静默检查一次更新（同域或原生壳内才查，避免本地预览时的跨域报错）
  const sameOrigin = location.host === new URL(SITE).host;
  if (sameOrigin || (window.CET4Native && window.CET4Native.fetchText)) {
    setTimeout(() => checkUpdate(false), 1200);
  }
  // PWA 注册（仅在 https 下，避免 file:// 报错）
  if ('serviceWorker' in navigator && location.protocol === 'https:' && !window.CET4Native) {
    navigator.serviceWorker.register('sw.js').catch(() => {});
  }
})();