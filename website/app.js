"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const names = {
    fixed_order: "Fixed order",
    raw_counterexample: "Raw witness",
    min_counterexample: "Minimized witness",
    full_truth_control: "Full truth control",
  };
  const ops = ["add", "sub", "xor", "and", "or", "equal", "less", "mux"];
  const state = {
    operation: "or",
    width: 2,
    method: "min_counterexample",
    attempt: 0,
    kind: "raw_counterexample",
    horizon: 96,
    step: 1,
    page: 0,
    selected: 0,
  };
  let data, repairTimer, waveTimer;
  const escape = (value) =>
    String(value).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const text = (id, value) => {
    $(id).textContent = value;
  };
  const pressed = (label, active, run) => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = label;
    b.setAttribute("aria-pressed", String(active));
    b.onclick = run;
    return b;
  };
  function buttons(id, values, current, run, label = (x) => x) {
    const box = $(id);
    const focus = box.contains(document.activeElement)
      ? document.activeElement.textContent
      : null;
    box.replaceChildren(
      ...values.map((v) => pressed(label(v), v === current, () => run(v))),
    );
    if (focus) [...box.children].find((b) => b.textContent === focus)?.focus();
  }
  function svg(id, width, height, contents, label) {
    const scale = Math.max(
      1,
      parseFloat(
        getComputedStyle(document.documentElement).getPropertyValue(
          "--font-scale",
        ),
      ) || 1,
    );
    $(id).innerHTML =
      `<svg role="img" aria-label="${escape(label)}" viewBox="0 0 ${width * scale} ${height * scale}" style="min-width:${width * scale}px"><g style="--font-scale:1" transform="scale(${scale})">${contents}</g></svg>`;
  }
  function table(headers, rows, caption) {
    return `<div class="table-scroll" tabindex="0" role="region" aria-label="${escape(caption)}"><table><caption>${escape(caption)}</caption><thead><tr>${headers.map((h) => `<th scope="col">${escape(h)}</th>`).join("")}</tr></thead><tbody>${rows.map((r) => `<tr>${r.map((v, i) => (i === 0 ? `<th scope="row">${escape(v)}</th>` : `<td>${escape(v)}</td>`)).join("")}</tr>`).join("")}</tbody></table></div>`;
  }
  function cost(id, items) {
    $(id).innerHTML = items
      .map(([v, l]) => `<p><strong>${escape(v)}</strong>${escape(l)}</p>`)
      .join("");
  }
  const row = () =>
    data.repair.rows.find(
      (r) =>
        r.task === `${state.operation}-${state.width}` &&
        r.method === state.method,
    );
  function stopRepair() {
    clearInterval(repairTimer);
    repairTimer = null;
    text("repair-play", "Replay attempts");
  }
  function repair() {
    const r = row(),
      a = r.attempts[state.attempt];
    buttons("operations", ops, state.operation, (v) => {
      stopRepair();
      state.operation = v;
      state.attempt = 0;
      repair();
    });
    buttons(
      "widths",
      [2, 3, 4],
      state.width,
      (v) => {
        stopRepair();
        state.width = v;
        state.attempt = 0;
        repair();
      },
      String,
    );
    text(
      "task-name",
      `${state.operation.toUpperCase()} · ${state.width}-bit · ${r.split === "held_out" ? "Held out" : "Development"}`,
    );
    buttons(
      "attempts",
      r.attempts.map((_, i) => i),
      state.attempt,
      (v) => {
        stopRepair();
        state.attempt = v;
        repair();
      },
      (i) => `Check ${i + 1}: ${r.attempts[i].candidate}`,
    );
    text(
      "repair-play-state",
      `Saved check ${state.attempt + 1} of ${r.attempts.length}. ${repairTimer ? "Playback running." : matchMedia("(prefers-reduced-motion: reduce)").matches ? "Reduced motion: select any check directly." : "Select any check directly."}`,
    );
    const views = data.repair.witness_views.filter(
      (v) =>
        v.task === r.task &&
        v.method === r.method &&
        v.attempt === state.attempt,
    );
    if (!views.some((v) => v.kind === state.kind)) state.kind = views[0]?.kind;
    buttons(
      "witness-kinds",
      views.map((v) => v.kind),
      state.kind,
      (v) => {
        state.kind = v;
        repair();
      },
      (v) => (v === "raw_counterexample" ? "Solver input" : "Minimized input"),
    );
    const w = views.find((v) => v.kind === state.kind);
    const output = w ? w.candidate_outputs[a.candidate] : "—";
    svg(
      "candidate-diagram",
      520,
      190,
      `<path class="trace reference" d="M20 62H185M20 125H185M335 94H490"/><rect class="operator-box" x="185" y="42" width="150" height="104" rx="8"/><text x="260" y="100" text-anchor="middle">${escape(a.candidate.toUpperCase())}</text><text x="24" y="48">a = ${w ? w.inputs[0] : "—"}</text><text x="24" y="153">b = ${w ? w.inputs[1] : "—"}</text><text x="362" y="79">y = ${output}</text><text class="muted" x="24" y="182">${w ? `select = ${w.inputs[2]} · expected ${w.expected}` : "No distinguishing input for this check"}</text>`,
      `Saved ${a.candidate} candidate; ${w ? `inputs ${w.inputs.join(", ")}, output ${output}, expected ${w.expected}` : "no counterexample input"}`,
    );
    text(
      "attempt-note",
      a.status === "bounded_pass"
        ? "This saved candidate passed its formal check. The accepted repair was also checked over the complete small input domain."
        : `Recorded evidence: ${a.status.replaceAll("_", " ")}. Inspect the actual input or its minimization where available.`,
    );
    $("witness-values").innerHTML = w
      ? `<div class="bit-values">${w.inputs.map((v, i) => `<p>${["a", "b", "select"][i]}<code>${v.toString(2).padStart(i === 2 ? 1 : state.width, "0")}</code></p>`).join("")}</div>`
      : "<p>No witness was exported for this attempt.</p>";
    text(
      "survivor-note",
      w
        ? "Agreement here means only that this expression matches this one input. Other saved constraints may still exclude it."
        : "An accepted check has no distinguishing input to compare.",
    );
    $("candidate-table").innerHTML = w
      ? table(
          ["Expression", "Output", "This input"],
          ops.map((op) => [
            op,
            w.candidate_outputs[op],
            w.candidate_outputs[op] === w.expected ? "Agrees" : "Differs",
          ]),
          "Arithmetic replay of the saved input",
        )
      : "<p>Choose a failed attempt to compare candidate responses.</p>";
    cost("repair-cost", [
      [r.attempts.length, "Total formal checks"],
      [r.oracle_queries, "Extra oracle queries"],
      [r.solved ? "Solved" : "Unsolved", "Within four-check budget"],
    ]);
    text(
      "repair-outcome",
      r.solved
        ? `Selected repair: ${r.selected}. Exhaustive final checking found no errors in this finite input domain.`
        : "No accepted repair within the fixed four-check budget.",
    );
    $("repair-details").innerHTML = `<p>Fixed order: ${
      r.task &&
      data.repair.tasks
        .find((t) => t.id === r.task)
        .order.map(escape)
        .join(" → ")
    }.</p><p>Pruned candidates: ${r.pruned.length ? r.pruned.map(escape).join(", ") : "None"}.</p><p>Receipt: <a href="https://github.com/Harsh23Kashyap/circuit-repair-desk/blob/main/results/repair-logs/${encodeURIComponent(a.log)}">${escape(a.log)}</a></p><p class="small">OR / 2-bit is a post-run illustration, not a newly selected evaluation cohort. The comparison below includes every held-out task.</p>`;
  }
  function summaries() {
    const h = data.repair.held_out;
    text("primary-title", "Minimization missed its target");
    text(
      "primary-note",
      `34 checks versus 30 for raw witnesses; 11 versus 12 repairs solved. Minimization also used 97 extra oracle queries.`,
    );
    const chart = Object.entries(h)
      .map(([k, v], i) => {
        const y = 35 + i * 72;
        return `<text x="8" y="${y}">${escape(names[k])}</text><rect class="${k === "min_counterexample" ? "copper-bar" : "neutral-bar"}" x="8" y="${y + 12}" width="${v.formal_attempts * 9}" height="16"/><text x="${20 + v.formal_attempts * 9}" y="${y + 26}">${v.formal_attempts} checks · ${v.solved}/12 solved</text>`;
      })
      .join("");
    svg(
      "repair-chart",
      720,
      320,
      chart,
      "Held-out formal checks: fixed 41, raw 30, minimized 34, full truth 12",
    );
    svg(
      "hero-chart",
      510,
      260,
      `<text x="20" y="30">Formal checks · held-out tasks</text><text x="20" y="85">Raw witness</text><rect class="neutral-bar" x="20" y="100" width="300" height="30"/><text x="336" y="122">30 / 12 solved</text><text x="20" y="176">Minimized</text><rect class="copper-bar" x="20" y="192" width="340" height="30"/><text x="376" y="214">34 / 11</text>`,
      "Raw witnesses 30 checks and 12 solved; minimized 34 checks and 11 solved",
    );
    $("repair-summary").innerHTML = table(
      ["Method", "Solved / 12", "Formal checks", "Extra oracle queries"],
      Object.entries(h).map(([k, v]) => [
        names[k],
        v.solved,
        v.formal_attempts,
        v.oracle_queries,
      ]),
      "Fixed held-out comparison; shared final-validation work is separate",
    );
  }
  function stopWave() {
    clearInterval(waveTimer);
    waveTimer = null;
    text("wave-play", "Play saved trace");
  }
  function boundary() {
    const trace = data.boundary.traces[0],
      limit = state.horizon,
      frames = trace.frames.slice(0, limit);
    state.step = Math.min(state.step, limit);
    buttons(
      "boundary-controls",
      [50, 96],
      state.horizon,
      (v) => {
        stopWave();
        state.horizon = v;
        state.step = 1;
        boundary();
      },
      (v) => `${v}-step run`,
    );
    text(
      "boundary-status",
      limit === 50
        ? "50-step bounded pass · zero initialization"
        : "96-step original tool error · supplementary VCD counterexample verified",
    );
    text(
      "boundary-caption",
      limit === 50
        ? "The separate 50-step solver check passed. The plot below is the first 50 frames of the saved 96-step witness, not a model exported by that passing run."
        : "Saved 96-step VCD: the outputs differ at step 96, when both counters are 31. This is not a claim about the earliest possible divergence.",
    );
    $("step").disabled = false;
    $("step").max = limit;
    $("step").value = state.step;
    text("step-label", state.step);
    const x = (i) => 120 + i * 7;
    let paths = "";
    for (const [signal, y, cls] of [
      ["in_clk", 42, "trace"],
      ["gold_y", 112, "trace reference"],
      ["gate_y", 182, "trace candidate"],
    ]) {
      let d = "";
      frames.forEach((f, i) => {
        const py = y - (Number(f[signal]) ? 22 : 0);
        d += i ? `H${x(i)}V${py}` : `M${x(i)} ${py}`;
      });
      paths += `<text x="8" y="${y}">${signal}</text><path class="${cls}" d="${d}"/>`;
    }
    const f = frames[state.step - 1];
    svg(
      "waveform",
      820,
      240,
      `${paths}<line class="cursor-line" x1="${x(state.step - 1)}" x2="${x(state.step - 1)}" y1="5" y2="205"/><text x="120" y="232">1</text><text x="${x(limit - 1)}" y="232">${limit}</text>`,
      `Saved VCD prefix through ${limit} steps; cursor ${state.step}, reference output ${f.gold_y}, candidate output ${f.gate_y}`,
    );
    cost("wave-values", [
      [state.step, "BMC step"],
      [f["gold.state"], "Reference state"],
      [f["gate.state"], "Candidate state"],
      [`${f.gold_y} / ${f.gate_y}`, "Reference / candidate output"],
    ]);
    text(
      "wave-state",
      waveTimer
        ? "Playing saved frames. Pause at any point."
        : `Saved frame ${state.step}; ${Number(f.trigger) ? "outputs differ" : "outputs agree at this frame"}.`,
    );
    $("wave-play").disabled = matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    $("wave-reset").disabled = false;
  }
  function census() {
    const q = $("search").value.trim().toLowerCase(),
      filter = $("status-filter").value;
    const matches = data.census.cases.filter(
      (c) =>
        (filter === "all" || c.inspector_status === filter) &&
        `${c.index} ${c.modules.join(" ")}`.toLowerCase().includes(q),
    );
    const pages = Math.max(1, Math.ceil(matches.length / 6));
    state.page = Math.min(state.page, pages - 1);
    text(
      "case-count",
      `${matches.length} of ${data.census.cases.length} released pairs match.`,
    );
    const current = matches.slice(state.page * 6, state.page * 6 + 6);
    if (!matches.some((c) => c.index === state.selected))
      state.selected = current[0]?.index;
    buttons(
      "case-list",
      current.map((c) => c.index),
      state.selected,
      (v) => {
        state.selected = v;
        census();
      },
      (v) => {
        const c = data.census.cases.find((c) => c.index === v);
        return `Row ${v} · ${c.modules.join(", ")} · ${c.inspector_status.replaceAll("_", " ")}`;
      },
    );
    if (!matches.length)
      $("case-list").innerHTML =
        "<p>No recorded pairs match. Clear the filters to restore all 291.</p>";
    $("previous").disabled = state.page === 0;
    $("next").disabled = state.page >= pages - 1;
    text("page-label", `Page ${state.page + 1} of ${pages}`);
    const c = matches.find((c) => c.index === state.selected);
    text("case-title", c ? `Released pair ${c.index}` : "No matching pair");
    $("case-evidence").innerHTML = c
      ? `<p>${escape(c.inspector_status.replaceAll("_", " "))} · Released label: ${c.released_verified ? "verified" : "not verified"}</p><p>Native exit aggregation: ${c.native_exit_aggregation ? "accept" : "not accepted"}. Strong obligation control: ${escape(c.strong_obligation_control.replaceAll("_", " "))}. Inspector: ${escape(c.inspector_status.replaceAll("_", " "))}.</p>${table(
          ["Module", "Evidence", "Seconds"],
          c.jobs.map((j) => [
            j.module,
            j.status.replaceAll("_", " "),
            j.seconds.toFixed(3),
          ]),
          "Actual per-module checks",
        )}<p class="small">50-step horizon, zero initialization. A bounded pass does not establish unrestricted equivalence. Inconclusive includes resource-limited checks.</p><details><summary>Raw compressed receipts</summary>${c.jobs.map((j) => `<p><a href="https://github.com/Harsh23Kashyap/circuit-repair-desk/blob/main/results/benchmark-logs/${encodeURIComponent(j.log)}">${escape(j.log)}</a></p>`).join("")}</details>`
      : "<p>Clear the filters to select a recorded pair.</p>";
  }
  function play(which) {
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduced) return;
    if (which === "repair") {
      if (repairTimer) {
        stopRepair();
        repair();
        return;
      }
      if (state.attempt === row().attempts.length - 1) state.attempt = 0;
      repairTimer = setInterval(() => {
        if (state.attempt < row().attempts.length - 1) state.attempt++;
        else stopRepair();
        repair();
      }, 1300);
      text("repair-play", "Pause attempts");
      repair();
    } else {
      if (waveTimer) {
        stopWave();
        boundary();
        return;
      }
      if (state.step === state.horizon) state.step = 1;
      waveTimer = setInterval(() => {
        if (state.step < state.horizon) state.step++;
        else stopWave();
        boundary();
      }, 120);
      text("wave-play", "Pause trace");
      boundary();
    }
  }
  function bindControls() {
    $("theme").onclick = () => {
      const light = document.documentElement.dataset.theme !== "light";
      document.documentElement.dataset.theme = light ? "light" : "dark";
      text("theme", light ? "Dark theme" : "Light theme");
      $("theme").setAttribute(
        "aria-label",
        `Switch to ${light ? "dark" : "light"} theme`,
      );
    };
    $("repair-play").onclick = () => play("repair");
    $("repair-reset").onclick = () => {
      stopRepair();
      state.attempt = 0;
      repair();
    };
    $("wave-play").onclick = () => play("wave");
    $("wave-reset").onclick = () => {
      stopWave();
      state.step = 1;
      boundary();
    };
    $("step").oninput = () => {
      stopWave();
      state.step = Number($("step").value);
      boundary();
    };
    $("search").oninput = () => {
      state.page = 0;
      census();
    };
    $("status-filter").onchange = () => {
      state.page = 0;
      census();
    };
    $("clear-search").onclick = () => {
      $("search").value = "";
      $("status-filter").value = "all";
      state.page = 0;
      census();
    };
    $("previous").onclick = () => {
      state.page--;
      census();
    };
    $("next").onclick = () => {
      state.page++;
      census();
    };

    $("method").onchange = () => {
      stopRepair();
      state.method = $("method").value;
      state.attempt = 0;
      repair();
    };
  }
  async function load() {
    text("load-state", "Loading validated evidence…");
    $("retry").hidden = true;
    try {
      const response = await fetch("data.json", { cache: "no-cache" });
      if (!response.ok) throw Error(`HTTP ${response.status}`);
      const incoming = await response.json();
      if (
        incoming.schema !== "circuit-repair-desk-web-v1" ||
        incoming.census.cases.length !== 291 ||
        incoming.repair.rows.length !== 96 ||
        incoming.boundary.traces[0].frames.length !== 96
      )
        throw Error("Unexpected evidence format");
      data = incoming;
      $("method").replaceChildren(
        ...Object.entries(names).map(
          ([value, label]) => new Option(label, value),
        ),
      );
      $("method").value = state.method;
      for (const id of ["search", "status-filter", "clear-search"])
        $(id).disabled = false;
      $("application").hidden = false;
      repair();
      summaries();
      boundary();
      census();
      $("repair-play").disabled = matchMedia(
        "(prefers-reduced-motion: reduce)",
      ).matches;
      text(
        "load-state",
        "Validated saved results loaded. No solver runs in this browser.",
      );
    } catch (error) {
      data = null;
      $("application").hidden = true;
      text(
        "load-state",
        `Evidence could not load (${error.message}). Retry to inspect the actual results.`,
      );
      $("retry").hidden = false;
    }
  }
  function start() {
    bindControls();
    $("retry").onclick = load;
    load();
  }
  document.addEventListener("ui-content-restored", () => {
    stopRepair();
    stopWave();
    start();
  });
  document.addEventListener("ui-font-scale", () => {
    document.body.dataset.largeType = String(
      Number(
        getComputedStyle(document.documentElement).getPropertyValue(
          "--font-scale",
        ),
      ) > 1.5,
    );
    if (data) {
      repair();
      summaries();
      boundary();
    }
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      stopRepair();
      stopWave();
      if (data) {
        repair();
        boundary();
      }
    }
  });
  matchMedia("(prefers-reduced-motion: reduce)").addEventListener(
    "change",
    () => {
      stopRepair();
      stopWave();
      if (data) {
        repair();
        boundary();
        $("repair-play").disabled = matchMedia(
          "(prefers-reduced-motion: reduce)",
        ).matches;
      }
    },
  );
  document.body.dataset.largeType = String(
    Number(
      getComputedStyle(document.documentElement).getPropertyValue(
        "--font-scale",
      ),
    ) > 1.5,
  );
  start();
})();
