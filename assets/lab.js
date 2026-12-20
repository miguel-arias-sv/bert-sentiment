/* bert-sentiment: the live graphs.
   Plain JavaScript, no libraries. Models are trained in Python (tools/); this file draws the saved results. The only model that
   runs here is the small word counter of Lesson 2, and tests/test_lab_js.py compares it with scikit-learn. */
(function () {
  "use strict";

  // ------------------------------------------------------------------ arithmetic (tested)
  const math = {
    sigmoid: (z) => 1 / (1 + Math.exp(-z)),
    /* Same steps as Python: lower case, no accents, words of two letters or more. */
    tokens: (text) => (text.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").match(/[\p{L}\p{N}_]{2,}/gu) || []),
    /* TF-IDF and logistic regression. model.words = { word: [idf, weight] } */
    read(model, text) {
      const count = new Map();
      for (const w of math.tokens(text)) count.set(w, (count.get(w) || 0) + 1);
      let norm = 0;
      const part = new Map();
      for (const [w, n] of count) if (Object.hasOwn(model.words, w)) { const v = (1 + Math.log(n)) * model.words[w][0]; part.set(w, v); norm += v * v; }
      norm = Math.sqrt(norm) || 1;
      let z = model.bias;
      const words = [...count.keys()].map((w) => { if (!part.has(w)) return { word: w, pull: null }; const pull = (part.get(w) / norm) * model.words[w][1]; z += pull; return { word: w, pull }; });
      return { words, known: part.size, p: math.sigmoid(z) };
    },
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = math; return; }

  // ------------------------------------------------------------------ helpers
  const here = document.currentScript.src.replace(/lab\.js.*$/, "");
  const pct = (x, d = 1) => (100 * x).toFixed(d) + "%";
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const css = (name) => getComputedStyle(document.body).getPropertyValue(name).trim();
  const redraw = new Set();
  let uid = 0;

  function frame(root, title) {
    root.innerHTML = "";
    const plot = el("div", "lab-plot"), side = el("div", "lab-side");
    root.setAttribute("role", "group");
    root.setAttribute("aria-label", title);
    root.append(plot, side);
    return { plot, side };
  }
  function slider(side, label, { min, max, step, value, show }, onInput) {
    const id = "lab-" + ++uid, box = el("div", "lab-slider");
    box.innerHTML = `<label for="${id}">${label}</label><output for="${id}"></output><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${value}">`;
    const input = box.querySelector("input"), out = box.querySelector("output");
    const sync = () => { out.textContent = show(+input.value); input.setAttribute("aria-valuetext", out.textContent); };
    input.addEventListener("input", () => { sync(); onInput(+input.value); });
    sync();
    side.append(box);
    return { set(v) { input.value = v; sync(); }, get: () => +input.value };
  }
  function choice(side, label, options, value, onPick) {
    const id = "lab-" + ++uid, box = el("fieldset", "lab-choice");
    box.innerHTML = `<legend>${label}</legend>` + options.map(([v, text]) => `<label><input type="radio" name="${id}" value="${v}"${v === value ? " checked" : ""}><span>${text}</span></label>`).join("");
    box.addEventListener("change", (e) => onPick(e.target.value));
    side.append(box);
  }
  function button(side, text, onClick) {
    const b = el("button", "lab-button", text);
    b.type = "button";
    b.addEventListener("click", onClick);
    side.append(b);
  }
  function tiles(side, names) {
    const box = el("div", "lab-tiles");
    const cells = names.map((n) => { const t = el("div", "lab-tile", `<span class="k">${n}</span><span class="v"></span>`); box.append(t); return t.querySelector(".v"); });
    side.append(box);
    return (values) => values.forEach((v, i) => { cells[i].textContent = v; });
  }
  function bubble(side) {
    const b = el("div", "lab-bubble", `<img src="${here}art/miguel-head.svg" alt="Miguel, cartoon" width="56" height="56"><p aria-live="polite"></p>`);
    side.append(b);
    const p = b.querySelector("p");
    return (t) => { if (p.innerHTML !== t) p.innerHTML = t; };
  }

  // ------------------------------------------------------------------ the widgets
  const NAME = { words: "Counting words", map: "Map of meaning", bert: "BERT" };
  const LANG = { es: "Spanish", en: "English" };
  const TALK = { es: "Peru, Spanish", en: "Waterloo, English", survey: "Regina survey" };
  const feel = (p) => (p >= 0.5 ? "positive" : "negative");
  const hue = (v) => (v >= 0 ? "--pos" : "--neg");
  const safe = (t) => t.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

  function meter(box, title) {
    const row = el("p", "lab-row", `<span>${title}</span><b></b>`), m = el("div", "lab-meter", "<b></b>");
    box.append(row, m, el("div", "lab-ends", "<span>◆ negative</span><span>positive ●</span>"));
    return (p) => { row.querySelector("b").textContent = p == null ? "no known words" : pct(p, 0) + " positive"; m.querySelector("b").style.left = 100 * (p == null ? 0.5 : p) + "%"; };
  }
  function pick(side, label, options, value, onPick) {
    const id = "lab-" + ++uid, box = el("div", "lab-pick");
    box.innerHTML = `<label for="${id}">${label}</label>`;
    const s = el("select", "lab-select"); s.id = id;
    for (const [group, list] of options) { const g = document.createElement("optgroup"); g.label = group; for (const [v, t] of list) g.append(new Option(t, v, false, v === value)); s.append(g); }
    s.addEventListener("change", () => onPick(s.value));
    box.append(s); side.append(box);
  }
  function bars(box, rows, mark) {
    box.className = "lab-bars";
    box.innerHTML = rows.map(([name, v, note, soft]) => `<div class="row${soft ? " soft" : ""}"><span class="what">${name}</span><div class="track"><div class="fill" style="width:${100 * v}%"></div>${mark != null ? `<i style="left:${100 * mark}%"></i>` : ""}</div><span class="num">${note || pct(v)}</span></div>`).join("");
  }
  function bySentence(lab) {
    const kinds = new Map();
    lab.sentences.forEach((s, i) => { if (!kinds.has(s.kind)) kinds.set(s.kind, []); kinds.get(s.kind).push([String(i), s.text]); });
    return [...kinds];
  }

  const widgets = {
    guess(root, lab) {
      const { plot, side } = frame(root, "Guess the label of a short answer"), G = lab.guess;
      let i = 0, right = 0, done = 0;
      const text = el("p", "lab-say"), ask = el("div"); plot.append(text, ask);
      const put = tiles(side, ["Answered", "You agree with the form"]), say = bubble(side);
      const b = [["1", "● positive"], ["0", "◆ negative"]].map(([v, t]) => { const x = el("button", "lab-button", t); x.type = "button"; x.style.marginRight = ".5rem"; x.addEventListener("click", () => answer(+v)); ask.append(x); return x; });
      const next = el("button", "lab-button", "Next answer"); next.type = "button"; next.addEventListener("click", () => { i = (i + 1) % G.length; show(); }); ask.append(next);
      function show() { text.textContent = "“" + G[i].text + "”"; b.forEach((x) => (x.disabled = false)); next.hidden = true; say("A student wrote this in a survey. Is it positive or negative?"); put([String(done), done ? `${right} of ${done}` : "–"]); }
      function answer(v) { done++; if (v === G[i].label) right++; b.forEach((x) => (x.disabled = true)); next.hidden = false; say(`The question was <em>“${G[i].asked}”</em>, so the label is <strong>${feel(G[i].label)}</strong>. ${G[i].why}`); put([String(done), `${right} of ${done}`]); }
      show();
    },

    write(root, lab) {
      const { plot, side } = frame(root, "Write a comment and see how each word counts");
      let lang = "es";
      const START = { es: "La biblioteca es buena pero faltan computadoras", en: "The professor is great but the assignments are boring" };
      const area = el("textarea", "lab-text"); area.setAttribute("aria-label", "Your comment"); area.maxLength = 300; area.value = START.es;
      const list = el("div", "lab-words"), gauge = el("div"); plot.append(area, list, gauge);
      const set = meter(gauge, "The word counter says");
      choice(side, "Model trained in", [["es", "Spanish"], ["en", "English"]], lang, (v) => { if (area.value === START[lang]) area.value = START[v]; lang = v; go(); });
      const say = bubble(side);
      side.append(el("p", "lab-note", "What you write stays in your browser."));
      area.addEventListener("input", go);
      function go() {
        const r = math.read(lab.browser[lang], area.value);
        const top = Math.max(0.001, ...r.words.map((w) => Math.abs(w.pull || 0)));
        list.innerHTML = r.words.slice(0, 40).map((w) => w.pull == null ? `<span class="w off" title="not in the model's list">${safe(w.word)}</span>` : `<span class="w"><i style="height:${4 + 44 * Math.abs(w.pull) / top}px;background:var(${hue(w.pull)})"></i>${safe(w.word)}</span>`).join("");
        set(r.known ? r.p : null);
        const sorted = r.words.filter((w) => w.pull != null).sort((a, b) => Math.abs(b.pull) - Math.abs(a.pull));
        say(sorted.length ? `<strong>${safe(sorted[0].word)}</strong> pulls the most, towards ${feel(sorted[0].pull >= 0 ? 1 : 0)}. Crossed-out words are not in my list. Now change the order of the words: nothing moves.` : "I don't know any of these words, so I can't say anything.");
      }
      go();
    },

    near(root, lab) {
      const { plot, side } = frame(root, "The closest sentences on the map of meaning"), S = lab.sentences;
      let i = 2;
      const me = el("p", "lab-say"), list = el("ol", "lab-near"); plot.append(me, el("p", "lab-h", "The closest of the other sentences"), list);
      pick(side, "Choose a sentence", bySentence(lab), String(i), (v) => { i = +v; go(); });
      const say = bubble(side);
      function go() {
        me.textContent = S[i].text;
        const order = S.map((s, j) => [lab.near[i][j], j]).filter(([, j]) => j !== i).sort((a, b) => b[0] - a[0]).slice(0, 5);
        list.innerHTML = order.map(([v, j]) => `<li><span class="lab-tag ${S[j].lang}">${S[j].lang.toUpperCase()}</span><span>${S[j].text}</span><b>${v.toFixed(2)}</b></li>`).join("");
        const twin = order.findIndex(([, j]) => S[j].pair === S[i].pair);
        say(twin === 0 ? "The closest one is its own translation. Nobody gave the map a dictionary for this sentence." : twin > 0 ? `Its translation is number ${twin + 1}. Close, but another sentence looks more similar.` : "Its translation is not even in the first five. The map is good, not perfect.");
      }
      go();
    },

    race(root, lab) {
      const { plot, side } = frame(root, "Score of three models as the number of training comments grows"), R = lab.race, N = R.sizes;
      let lang = "es", k = N.length - 1;
      const box = el("div"); plot.append(el("p", "lab-h", "Macro F1 on comments it has never seen (average of 3 runs)"), box);
      choice(side, "Language", [["es", "Spanish (Peru)"], ["en", "English (Waterloo)"]], lang, (v) => { lang = v; go(); });
      slider(side, "Comments to learn from", { min: 0, max: N.length - 1, step: 1, value: k, show: (v) => N[v].toLocaleString("en-CA") }, (v) => { k = v; go(); });
      const say = bubble(side);
      side.append(el("p", "lab-note", "The dashed line is a coin: 50%."));
      function go() {
        const v = Object.keys(NAME).map((m) => [m, R.f1[m][lang][lang][k]]).map(([m, x]) => [NAME[m], x]);
        bars(box, v, 0.5);
        const s = [...v].sort((a, b) => b[1] - a[1]), gap = 100 * (s[0][1] - s[1][1]);
        say(`With ${N[k].toLocaleString("en-CA")} comments, <strong>${s[0][0]}</strong> is first, ${gap < 1 ? "but by less than one point: call it a tie" : gap.toFixed(1) + " points ahead of " + s[1][0]}.`);
      }
      go();
    },

    hard(root, lab) {
      const { plot, side } = frame(root, "The same sentence read by three models"), S = lab.sentences;
      let i = 8;
      const me = el("p", "lab-say"), g = el("div"); plot.append(me, g);
      const set = Object.keys(NAME).map((m) => [m, meter(g, NAME[m])]);
      pick(side, "Choose a sentence", bySentence(lab), String(i), (v) => { i = +v; go(); });
      const say = bubble(side);
      function go() {
        const s = S[i]; me.textContent = s.text;
        const p = set.map(([m, f]) => { const q = lab.reading[m][s.lang][i]; f(q); return q; });
        if (s.label == null) return say("I gave it no label, because people could disagree. Look at how sure the models are anyway.");
        const ok = set.filter((_, j) => (p[j] >= 0.5 ? 1 : 0) === s.label).map(([m]) => NAME[m]);
        say(`I wrote it as <strong>${feel(s.label)}</strong>. ${ok.length === 3 ? "All three get it." : ok.length ? "Right: " + ok.join(" and ") + "." : "All three are wrong!"}`);
      }
      go();
    },

    cross(root, lab) {
      const { plot, side } = frame(root, "Train in one language, test in the other"), R = lab.race, last = R.sizes.length - 1;
      let m = "bert";
      const box = el("div", "lab-matrix"); plot.append(el("p", "lab-h", "Macro F1, after learning from 7,000 comments"), box);
      choice(side, "Model", Object.entries(NAME), m, (v) => { m = v; go(); });
      const say = bubble(side);
      function go() {
        const f = (a, b) => R.f1[m][a][b][last];
        const cell = (a, b) => { const v = f(a, b), s = Math.round(Math.max(0, Math.min(1, (v - 0.4) / 0.5)) * 55); return `<div style="background:color-mix(in srgb, var(--pos) ${s}%, var(--lab-surface))"><strong>${pct(v)}</strong></div>`; };
        box.innerHTML = `<span></span><b>Tested in<br>Spanish</b><b>Tested in<br>English</b><b>Learned<br>Spanish</b>${cell("es", "es")}${cell("es", "en")}<b>Learned<br>English</b>${cell("en", "es")}${cell("en", "en")}`;
        const lost = 100 * ((f("es", "es") + f("en", "en") - f("es", "en") - f("en", "es")) / 2);
        say(`Crossing to the other dataset costs <strong>${NAME[m]}</strong> ${lost.toFixed(0)} points on average. ${m === "words" ? "Almost no word is the same in both languages." : "It never saw a labelled comment in the other language."}`);
      }
      go();
    },

    survey(root, lab) {
      const { plot, side } = frame(root, "The Canadian survey read by models trained elsewhere"), V = lab.survey;
      let t = "es";
      const box = el("div"); plot.append(el("p", "lab-h", `Macro F1 on ${V.n} answers from the University of Regina`), box);
      choice(side, "The model learned from", [["es", "Peru, in Spanish"], ["en", "Waterloo, in English"]], t, (v) => { t = v; go(); });
      const say = bubble(side);
      side.append(el("p", "lab-note", "In brackets, the 95% interval of one run: with so few answers, small differences mean little."));
      function go() {
        bars(box, Object.keys(NAME).map((m) => [NAME[m], V.f1[m][t], `${pct(V.f1[m][t], 0)} (${V.ci[m][t].map((x) => Math.round(100 * x)).join("–")})`]), 0.5);
        say(V.say[t]);
      }
      go();
    },

    topics(root, lab) {
      const { plot, side } = frame(root, "A map of topics found by BERTopic"), T = lab.topics;
      const INKS = ["#2a78d6", "#b3262b", "#2f7d6d", "#c26a12", "#7a5aa6", "#4d6b1f", "#b0468c", "#5b6b7a", "#0f8fa8", "#a07a00"];
      let k = "10", on = 0;
      const canvas = el("canvas"), words = el("ul", "lab-chips"), head = el("p", "lab-h"); canvas.style.cssText = "width:100%;display:block;cursor:pointer;border-radius:.8rem"; canvas.setAttribute("role", "img");
      canvas.setAttribute("aria-label", "Each dot is a comment; dots of the chosen topic are highlighted");
      plot.append(canvas, head, words);
      choice(side, "About how many topics?", Object.keys(T.views).map((v) => [v, v]), k, (v) => { k = v; on = 0; go(); });
      const s = el("div"); side.append(s);
      const say = bubble(side);
      function list() { s.innerHTML = ""; const V = T.views[k]; pick(s, "Choose a topic, or touch the map", [["Biggest first", V.topics.map((t, i) => [String(i), `${i + 1} · ${t.words.slice(0, 3).join(", ")}`])]], String(on), (v) => { on = +v; draw(); }); }
      function draw() {
        const w = canvas.clientWidth, h = Math.round(w * 0.72), d = Math.min(2, devicePixelRatio || 1); if (!w) return;
        canvas.width = w * d; canvas.height = h * d; canvas.style.height = h + "px";
        const c = canvas.getContext("2d"), V = T.views[k], t = V.topics[on]; c.setTransform(d, 0, 0, d, 0, 0);
        c.fillStyle = css("--lab-panel"); c.fillRect(0, 0, w, h);
        for (const pass of [0, 1]) T.xy.forEach(([x, y], i) => {
          const a = V.label[i], me = a === on; if (me !== !!pass) return;
          c.globalAlpha = me ? 0.95 : a < 0 ? 0.16 : 0.34; c.fillStyle = a < 0 ? css("--lab-muted") : INKS[a % INKS.length];
          c.beginPath(); c.arc(8 + x * (w - 16), 8 + y * (h - 16), me ? 3.2 : 2, 0, 7); c.fill();
        });
        c.globalAlpha = 1;
        head.textContent = `Topic ${on + 1}: ${t.n.toLocaleString("en-CA")} comments`;
        words.innerHTML = t.words.map((x) => `<li>${x}</li>`).join("");
        say(`A possible name: <strong>${t.name || "no clear name"}</strong>. People filed ${pct(t.share, 0)} of these comments under <em>${t.human}</em>.`);
      }
      canvas.addEventListener("click", (e) => {
        const r = canvas.getBoundingClientRect(), x = (e.clientX - r.left - 8) / (r.width - 16), y = (e.clientY - r.top - 8) / (r.height - 16), V = T.views[k];
        let best = 0.03 ** 2, hit = -1; T.xy.forEach(([a, b], i) => { const q = (a - x) ** 2 + (b - y) ** 2; if (q < best && V.label[i] >= 0) { best = q; hit = V.label[i]; } });
        if (hit >= 0) { on = hit; list(); draw(); }
      });
      const go = () => { list(); draw(); };
      redraw.add(draw); new ResizeObserver(draw).observe(canvas); go();
    },

    quality(root, lab) {
      const { plot, side } = frame(root, "Coherence, diversity and stability of LDA and BERTopic"), Q = lab.topics.quality;
      const WHAT = { coherence: ["Coherence", "Do the words of a topic belong together?"], diversity: ["Diversity", "Are the topics different from each other?"], match: ["Match with people", "Do the groups look like the ones people made?"], stable: ["Stability", "Does it find the same groups when you run it again?"] };
      let what = "coherence";
      const box = el("div"), h = el("p", "lab-h"); plot.append(h, box);
      choice(side, "What to measure", Object.entries(WHAT).map(([a, [b]]) => [a, b]), what, (v) => { what = v; go(); });
      const say = bubble(side);
      function go() {
        h.textContent = WHAT[what][1];
        const rows = Q.flatMap((q) => [["LDA", "lda"], ["BERTopic", "bertopic"]].map(([n, m]) => [`${n}, about ${q.k} topics`, Math.max(0, q[m][what]), q[m][what].toFixed(2), m === "lda"]));
        bars(box, rows);
        const wins = Q.filter((q) => q.bertopic[what] > q.lda[what]).length;
        say(`BERTopic is ahead in ${wins} of ${Q.length} comparisons. ${lab.topics.say[what]}`);
      }
      go();
    },
  };

  // ------------------------------------------------------------------ start
  function start() {
    const roots = [...document.querySelectorAll("[data-lab]")];
    if (!roots.length) return;
    fetch(here + "data/lab.json").then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((lab) => {
      for (const root of roots) { widgets[root.dataset.lab](root, lab); root.classList.add("ready"); }
    }).catch(() => { for (const root of roots) root.insertAdjacentHTML("beforeend", "<p>The live graph could not load. The picture and the text below tell the same story.</p>"); });
    new MutationObserver(() => requestAnimationFrame(() => redraw.forEach((f) => f()))).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
