#!/usr/bin/env node
// Read-only DSH desktop session.v4.jsonl(.zstd) trajectory auditor for ONE turn.
// Usage:
//   node trajectory_auditor.js <session log> --turn 17 [--write-json out.json]
//   node trajectory_auditor.js <session log> --turn 17 --wait-and-finalize <作业一目录> [--popup-report]
// The session log is read-only; only explicitly requested output files are written.
'use strict';
const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

function readText(file) {
  const buf = fs.readFileSync(file);
  const magic = Buffer.from([0x28, 0xb5, 0x2f, 0xfd]);
  const starts = [];
  let at = 0;
  for (;;) {
    const j = buf.indexOf(magic, at);
    if (j < 0) break;
    starts.push(j);
    at = j + 1;
  }
  const chunks = [];
  for (let k = 0; k < starts.length; k++) {
    const frame = buf.subarray(starts[k], starts[k + 1] ?? buf.length);
    try { chunks.push(zlib.zstdDecompressSync(frame)); }
    catch (e) {
      if (k === starts.length - 1) break; // last frame may be partially appended
      throw new Error(`zstd frame ${k} failed: ${e.message}`);
    }
  }
  return Buffer.concat(chunks).toString('utf8');
}
const pad = (n, w = 2) => String(n).padStart(w, '0');
const tz = (ms) => { const d = new Date(ms + 8 * 3600 * 1000); return `${d.getUTCFullYear()}-${pad(d.getUTCMonth() + 1)}-${pad(d.getUTCDate())}T${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}:${pad(d.getUTCSeconds())}.${pad(d.getUTCMilliseconds(), 3)}+08:00`; };
const r1 = (x) => (x === null || x === undefined ? null : Math.round(x * 10) / 10);

function parseArgs(argv) {
  const a = { file: argv[2] };
  for (let i = 3; i < argv.length; i++) {
    const x = argv[i];
    if (x === '--turn') a.turn = Number(argv[++i]);
    else if (x === '--write-json') a.writeJson = argv[++i];
    else if (x === '--wait-and-finalize') { a.waitFinalize = true; a.outDir = argv[++i]; }
    else if (x === '--patch-report') a.patchReport = true;
    else if (x === '--poll-ms') a.pollMs = Number(argv[++i]);
  }
  return a;
}
const args = parseArgs(process.argv);
if (!args.file) { console.error('missing session log path'); process.exit(2); }

function summarize(evs, turnNo) {
  const starts = evs.filter(e => e.type === 'turn/start');
  const idx = starts.findIndex(e => e.data.turn === turnNo);
  if (idx < 0) return null;
  const startEv = starts[idx];
  const nextStart = starts[idx + 1];
  const endEv = evs.find(e => e.type === 'turn/end' && e.data.turn === turnNo);
  const readSeqMax = evs.reduce((m, e) => Math.max(m, e.seq || 0), 0);
  const hi = nextStart ? nextStart.seq - 1 : (endEv ? endEv.seq : Infinity);
  const tevs = evs.filter(e => e.seq >= startEv.seq && e.seq <= hi);
  const eventCounts = {};
  for (const e of tevs) eventCounts[e.type] = (eventCounts[e.type] || 0) + 1;
  const counts = { turns: 1, steps_started: eventCounts['step/start'] || 0, steps_completed: eventCounts['step/end'] || 0, assistant_messages: eventCounts['assistant/message'] || 0, tool_calls: eventCounts['tool/call'] || 0, tool_results: eventCounts['tool/result'] || 0 };
  const stepStarts = tevs.filter(e => e.type === 'step/start');
  const stepEnds = new Map(tevs.filter(e => e.type === 'step/end').map(e => [e.data.step, e]));
  const assms = tevs.filter(e => e.type === 'assistant/message');
  const toolCalls = tevs.filter(e => e.type === 'tool/call');
  const toolResults = tevs.filter(e => e.type === 'tool/result');
  const resultByCallId = new Map();
  for (const tr of toolResults) { const id = tr.data.message?.toolCallId || tr.data.message?.source?.callId; if (id) resultByCallId.set(id, tr); }

  const steps = stepStarts.map(s => {
    const stepNo = s.data.step;
    const se = stepEnds.get(stepNo);
    const am = assms.find(a => a.data.step === stepNo);
    const usage = am?.data?.usage || null;
    const streamTimes = (am?.data?.stream || []).flatMap(x => {
      const out = [];
      for (const k of ['time', 'time0']) if (typeof x[k] === 'number') out.push(x[k]);
      if (Array.isArray(x.chunkTimes)) for (const t of x.chunkTimes) if (typeof t === 'number') out.push(t);
      return out;
    });
    if (am && typeof am.time === 'number') streamTimes.push(am.time);
    const firstStream = (am?.data?.stream || []).length ? Math.min(...streamTimes) : null;
    const calls = toolCalls.filter(tc => tc.data.step === stepNo).map(tc => {
      const tr = resultByCallId.get(tc.data.callId);
      let resultChars = 0;
      for (const c of tr?.data?.message?.content || []) if (typeof c.text === 'string') resultChars += c.text.length;
      return { seq: tc.seq, time: tc.time, name: tc.data.name, callId: tc.data.callId, resultSeq: tr?.seq ?? null, resultTime: tr?.time ?? null, durationMs: tr ? tr.time - tc.time : null, resultTextChars: resultChars, resultIsError: tr?.data?.message?.isError ?? null };
    });
    return {
      step: stepNo, startSeq: s.seq, startTime: tz(s.time), endSeq: se?.seq ?? null, endTime: se ? tz(se.time) : null,
      wallMs: se ? se.time - s.time : null,
      assistantSeq: am?.seq ?? null, assistantTime: am ? tz(am.time) : null,
      modelTimeMsFromStepStart: am ? am.time - s.time : null,
      streamFirstTime: firstStream ? tz(firstStream) : null,
      generationMsFirstStreamToMessage: firstStream ? am.time - firstStream : null,
      usage: usage ? { inputTokens: usage.inputTokens, outputTokens: usage.outputTokens, cacheReadTokens: usage.cacheReadTokens, cacheWriteTokens: usage.cacheWriteTokens, totalTokens: usage.totalTokens } : null,
      toolCalls: calls.map(c => c.name),
      toolDurationMsSum: calls.reduce((a, c) => a + (c.durationMs || 0), 0),
      toolResultChars: calls.reduce((a, c) => a + c.resultTextChars, 0),
      finishContentTypes: (am?.data?.message?.content || []).map(c => c.type),
    };
  });

  const toolNames = {};
  for (const tc of toolCalls) toolNames[tc.data.name] = (toolNames[tc.data.name] || 0) + 1;
  const calls = toolCalls.map(tc => {
    const tr = resultByCallId.get(tc.data.callId);
    let resultChars = 0;
    for (const c of tr?.data?.message?.content || []) if (typeof c.text === 'string') resultChars += c.text.length;
    return { step: tc.data.step, seq: tc.seq, time: tz(tc.time), name: tc.data.name, callId: tc.data.callId, resultSeq: tr?.seq ?? null, resultTime: tr ? tz(tr.time) : null, durationMs: tr ? tr.time - tc.time : null, resultTextChars: resultChars };
  });
  const sum = (arr, f) => arr.reduce((a, x) => a + (f(x) || 0), 0);
  const tok = { inputTokens: 0, outputTokens: 0, cacheReadTokens: 0, cacheWriteTokens: 0, totalTokens: 0 };
  for (const st of steps) if (st.usage) for (const k of Object.keys(tok)) tok[k] += st.usage[k] || 0;
  const wall = endEv ? endEv.time - startEv.time : null;
  const modelInclusive = sum(steps, s => s.modelTimeMsFromStepStart);
  const genOnly = sum(steps, s => s.generationMsFirstStreamToMessage);
  const toolSum = sum(calls, c => c.durationMs);
  const completed = !!endEv;
  const byTotal = steps.filter(s => s.usage).slice().sort((a, b) => b.usage.totalTokens - a.usage.totalTokens);
  const byOut = steps.filter(s => s.usage).slice().sort((a, b) => b.usage.outputTokens - a.usage.outputTokens);
  const byModel = steps.filter(s => s.modelTimeMsFromStepStart != null).slice().sort((a, b) => b.modelTimeMsFromStepStart - a.modelTimeMsFromStepStart);
  const byResultChars = steps.slice().sort((a, b) => b.toolResultChars - a.toolResultChars);
  const out = {
    generatedAt: tz(Date.now()), scope: 'single DSH desktop turn read from its session.v4.jsonl(.zstd) log; raw chat text excluded except usage/timing/tool names',
    sessionFile: args.file, turn: turnNo, completed,
    startSeq: startEv.seq, startTime: tz(startEv.time), startEpochMs: startEv.time,
    endSeq: endEv?.seq ?? null, endTime: endEv ? tz(endEv.time) : null, endEpochMs: endEv?.time ?? null,
    endReason: endEv?.data?.reason ?? null, lastLoggedSeq: readSeqMax, lastLoggedTime: tz(Math.max(...evs.map(e => e.time || 0))),
    counts, eventCounts,
    timing: {
      wallMsTotal: wall, wallSecondsTotal: wall === null ? null : r1(wall / 1000),
      modelTimeMsFromStepStartSum: modelInclusive, modelTimeSecondsFromStepStartSum: r1(modelInclusive / 1000),
      generationMsFirstStreamToMessageSum: genOnly, generationSecondsFirstStreamToMessageSum: r1(genOnly / 1000),
      toolTimeMsSum: toolSum, toolTimeSecondsSum: r1(toolSum / 1000),
      otherOverheadMs: wall === null ? null : wall - modelInclusive - toolSum,
      note: '模型时间主口径=每个有助手回复的 step 的 assistant/message.time − step/start.time 之和（含首 token 前等待与生成全过程）；generationMsFirstStreamToMessage是 stream 最早块到消息完成的纯生成时段，仅作参考。工具时间=每个 tool/call 到其对应 tool/result 的墙钟耗时之和（并行调用按各自耗时相加）。'
    },
    tokens: tok, tokensNote: '来自每个 assistant/message.data.usage；totalTokens = inputTokens + outputTokens + cacheReadTokens + cacheWriteTokens（含缓存读取的重复上下文，非账单金额）。',
    mostTotalTokensStep: byTotal[0] ? { step: byTotal[0].step, totalTokens: byTotal[0].usage.totalTokens, inputTokens: byTotal[0].usage.inputTokens, outputTokens: byTotal[0].usage.outputTokens, cacheReadTokens: byTotal[0].usage.cacheReadTokens } : null,
    mostOutputTokensStep: byOut[0] ? { step: byOut[0].step, outputTokens: byOut[0].usage.outputTokens, totalTokens: byOut[0].usage.totalTokens } : null,
    longestModelStep: byModel[0] ? { step: byModel[0].step, modelTimeMs: byModel[0].modelTimeMsFromStepStart } : null,
    largestToolResultStep: byResultChars[0] ? { step: byResultChars[0].step, toolResultChars: byResultChars[0].toolResultChars, tools: byResultChars[0].toolCalls } : null,
    toolNames, toolCalls: calls, steps,
  };
  return out;
}

function mdReport(s) {
  const t = s.timing, k = s.tokens;
  const lines = [];
  lines.push('# 步骤 B 本轮 Trajectory 留痕摘要（自动从 DSH 桌面会话日志提取）');
  lines.push('');
  lines.push(`- 统计对象：当前协调会话 \`${path.basename(path.dirname(path.dirname(args.file)))}\` 的 **turn ${s.turn}**（自用户发出「直接执行步骤B」起）；不含此前环境配置、A 对话及其他 turn。`);
  lines.push(`- 起止事件：turn/start **seq ${s.startSeq}** @ ${s.startTime} → turn/end **seq ${s.endSeq}** @ ${s.endTime}；reason=${JSON.stringify(s.endReason)}。`);
  lines.push(`- 日志：DSH 桌面版 session.v4.jsonl.zstd（只读解压、按 seq 截取；生成时间 ${s.generatedAt}）。`);
  lines.push('');
  lines.push('## 交付摘要');
  lines.push('');
  lines.push(`- turns：**${s.counts.turns}**；steps：**${s.counts.steps_completed}** 个完成（step/start ${s.counts.steps_started}）；assistant 消息 ${s.counts.assistant_messages} 条；tool/call ${s.counts.tool_calls} 次、tool/result ${s.counts.tool_results} 条。`);
  lines.push(`- 总墙钟：**${t.wallSecondsTotal} s**（${t.wallMsTotal} ms）。`);
  lines.push(`- 模型时间（各步 step/start→assistant/message 之和）：**${t.modelTimeSecondsFromStepStartSum} s**（${t.modelTimeMsFromStepStartSum} ms），占 ${r1(t.modelTimeMsFromStepStartSum / t.wallMsTotal * 100)}%；纯生成时段（stream 首块→消息完成）${t.generationSecondsFirstStreamToMessageSum} s 仅参考。`);
  lines.push(`- 工具时间（每个 tool/call→对应 tool/result 耗时之和）：**${t.toolTimeSecondsSum} s**（${t.toolTimeMsSum} ms），占 ${r1(t.toolTimeMsSum / t.wallMsTotal * 100)}%；其余调度/落盘/事件间隙 ${t.otherOverheadMs} ms。`);
  lines.push(`- Token 用量（DSH 自身模型请求，非脚本的 30 次 DeepSeek API 调用）：input **${k.inputTokens}**，output **${k.outputTokens}**，cacheRead **${k.cacheReadTokens}**，cacheWrite **${k.cacheWriteTokens}**，total **${k.totalTokens}**。`);
  lines.push('');
  if (s.mostTotalTokensStep) lines.push(`- totalTokens 最高的一步：step ${s.mostTotalTokensStep.step}（total ${s.mostTotalTokensStep.totalTokens}=input ${s.mostTotalTokensStep.inputTokens}+output ${s.mostTotalTokensStep.outputTokens}+cacheRead ${s.mostTotalTokensStep.cacheReadTokens}）；主要因上下文累计后的 cacheRead，并非单步新输出最多。`);
  if (s.mostOutputTokensStep) lines.push(`- outputTokens 最高的一步：step ${s.mostOutputTokensStep.step}（output ${s.mostOutputTokensStep.outputTokens}，total ${s.mostOutputTokensStep.totalTokens}）。`);
  if (s.longestModelStep) lines.push(`- 模型耗时最长的一步：step ${s.longestModelStep.step}（${r1(s.longestModelStep.modelTimeMs / 1000)} s）。`);
  if (s.largestToolResultStep) lines.push(`- 工具返回文本最大的步骤：step ${s.largestToolResultStep.step}（${s.largestToolResultStep.toolResultChars} 字符，工具 ${s.largestToolResultStep.tools.join('、')}）。`);
  lines.push('');
  lines.push('## 工具调用次数');
  lines.push('');
  lines.push('| 工具 | 次数 |'); lines.push('|---|---:|');
  for (const [name, n] of Object.entries(s.toolNames).sort((a, b) => b[1] - a[1])) lines.push(`| ${name} | ${n} |`);
  lines.push('');
  lines.push('## 逐步用量与耗时');
  lines.push('');
  lines.push('| step | 开始 | 结束 | 墙钟ms | 模型ms(step起) | 纯生成ms | input | output | cacheRead | total | 工具 | tool ms | tool结果字符 |');
  lines.push('|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|');
  for (const x of s.steps) {
    const u = x.usage || {};
    lines.push(`| ${x.step} | ${x.startTime?.slice(11, 23) ?? ''} | ${x.endTime ? x.endTime.slice(11, 23) : '（未收尾）'} | ${x.wallMs ?? ''} | ${x.modelTimeMsFromStepStart ?? ''} | ${x.generationMsFirstStreamToMessage ?? ''} | ${u.inputTokens ?? ''} | ${u.outputTokens ?? ''} | ${u.cacheReadTokens ?? ''} | ${u.totalTokens ?? ''} | ${x.toolCalls.join('、') || '（无，最终答复）'} | ${x.toolDurationMsSum ?? ''} | ${x.toolResultChars ?? ''} |`);
  }
  lines.push('');
  lines.push('## 口径与限制');
  lines.push('');
  lines.push('- 数据来自 DSH 自己的 session.v4.jsonl.zstd；对话正文/内部推理不复制进本摘要，只保留用量、时间、工具名与结果字符数。');
  lines.push('- 这是 **dsh 本轮协调/执行智能体** 的模型请求与工具调用统计；步骤 B 脚本内部另发起的 30 次 DeepSeek API 请求是另一层，不计入本表的 turns/steps/tokens（其原始用量在 `步骤B_结果.json` 每条记录的 `raw_response.usage` 中）。');
  lines.push('- 工具时间按每个 tool/call→tool/result 的墙钟耗时分别相加，并行调用可能重叠；模型时间为 step/start→assistant/message 的墙钟时长，包含首 token 前等待。');
  lines.push('- token 的 total 包含 cacheRead 累计上下文，仅代表 DSH 报表口径，不等同于现金成本。');
  lines.push('');
  return lines.join('\n');
}

async function main() {
  if (args.waitFinalize) {
    const outDir = args.outDir;
    const poll = args.pollMs || 500;
    const started = Date.now();
    for (;;) {
      let evs = [];
      try {
        const txt = readText(args.file);
        evs = txt.split(/\r?\n/).filter(Boolean).map(l => { try { return JSON.parse(l); } catch (e) { return null; } }).filter(Boolean);
      } catch (e) { if (Date.now() - started > 30 * 60 * 1000) throw e; await new Promise(r => setTimeout(r, poll)); continue; }
      const s = summarize(evs, args.turn);
      if (s && s.completed) {
        const jp = path.join(outDir, '原始记录', '03_步骤B', 'Trajectory摘要.json');
        const mp = path.join(outDir, '原始记录', '03_步骤B', 'Trajectory摘要.md');
        fs.writeFileSync(jp, JSON.stringify(s, null, 2) + '\n', 'utf8');
        fs.writeFileSync(mp, mdReport(s), 'utf8');
        if (args.patchReport) {
          const rp = path.join(outDir, '实验报告.md');
          let rt = fs.readFileSync(rp, 'utf8');
          const rep = {
            '{{TRAJ_TURN}}': String(s.turn), '{{TRAJ_START_SEQ}}': String(s.startSeq), '{{TRAJ_END_SEQ}}': String(s.endSeq),
            '{{TRAJ_START_TIME}}': s.startTime, '{{TRAJ_END_TIME}}': s.endTime, '{{TRAJ_STEPS}}': String(s.counts.steps_completed),
            '{{TRAJ_ASSISTANT_MSGS}}': String(s.counts.assistant_messages), '{{TRAJ_TOOLS_CALLS}}': String(s.counts.tool_calls),
            '{{TRAJ_TOOL_NAMES}}': Object.entries(s.toolNames).sort((a, b) => b[1] - a[1]).map(([n, c]) => `${n} ×${c}`).join('、'),
            '{{TRAJ_WALL_S}}': String(s.timing.wallSecondsTotal), '{{TRAJ_MODEL_S}}': String(s.timing.modelTimeSecondsFromStepStartSum),
            '{{TRAJ_MODEL_PCT}}': String(r1(s.timing.modelTimeMsFromStepStartSum / s.timing.wallMsTotal * 100)),
            '{{TRAJ_TOOL_S}}': String(s.timing.toolTimeSecondsSum), '{{TRAJ_TOOL_PCT}}': String(r1(s.timing.toolTimeMsSum / s.timing.wallMsTotal * 100)),
            '{{TRAJ_INPUT_TOK}}': String(s.tokens.inputTokens), '{{TRAJ_OUTPUT_TOK}}': String(s.tokens.outputTokens), '{{TRAJ_CACHE_READ}}': String(s.tokens.cacheReadTokens),
            '{{TRAJ_CACHE_WRITE}}': String(s.tokens.cacheWriteTokens), '{{TRAJ_TOTAL_TOK}}': String(s.tokens.totalTokens),
            '{{TRAJ_GEN_S}}': String(s.timing.generationSecondsFirstStreamToMessageSum), '{{TRAJ_OVERHEAD_MS}}': String(s.timing.otherOverheadMs),
            '{{TRAJ_MOST_TOTAL_STEP}}': String(s.mostTotalTokensStep?.step ?? ''),
            '{{TRAJ_MOST_TOTAL_TOK}}': String(s.mostTotalTokensStep?.totalTokens ?? ''),
            '{{TRAJ_MOST_TOTAL_INPUT}}': String(s.mostTotalTokensStep?.inputTokens ?? ''),
            '{{TRAJ_MOST_TOTAL_OUTPUT}}': String(s.mostTotalTokensStep?.outputTokens ?? ''),
            '{{TRAJ_MOST_TOTAL_CACHE}}': String(s.mostTotalTokensStep?.cacheReadTokens ?? ''),
            '{{TRAJ_MOST_OUTPUT_STEP}}': String(s.mostOutputTokensStep?.step ?? ''),
            '{{TRAJ_MOST_OUTPUT_TOK}}': String(s.mostOutputTokensStep?.outputTokens ?? ''),
            '{{TRAJ_LONGEST_STEP}}': String(s.longestModelStep?.step ?? ''),
            '{{TRAJ_LONGEST_STEP_S}}': String(s.longestModelStep ? r1(s.longestModelStep.modelTimeMs / 1000) : ''),
            '{{TRAJ_LARGEST_RESULT_STEP}}': String(s.largestToolResultStep?.step ?? ''),
            '{{TRAJ_LARGEST_RESULT_CHARS}}': String(s.largestToolResultStep?.toolResultChars ?? ''),
            '{{TRAJ_LARGEST_RESULT_TOOLS}}': String((s.largestToolResultStep?.tools || []).join('、')),
            '{{TRAJ_MODEL_MS}}': String(s.timing.modelTimeMsFromStepStartSum),
            '{{TRAJ_TOOL_MS}}': String(s.timing.toolTimeMsSum),
            '{{TRAJ_WALL_MS}}': String(s.timing.wallMsTotal),
          };
          for (const [k, v] of Object.entries(rep)) rt = rt.split(k).join(v);
          fs.writeFileSync(rp, rt, 'utf8');
        }
        fs.writeFileSync(path.join(outDir, '原始记录', '03_步骤B', 'Trajectory收尾标记.txt'), `finalized ${new Date().toISOString()} turn=${args.turn} endSeq=${s.endSeq}\n`, 'utf8');
        return;
      }
      if (Date.now() - started > 30 * 60 * 1000) { fs.writeFileSync(path.join(outDir, '原始记录', '03_步骤B', 'Trajectory收尾标记.txt'), 'TIMEOUT waiting for turn/end\n', 'utf8'); return; }
      await new Promise(r => setTimeout(r, poll));
    }
  }
  const txt = readText(args.file);
  const evs = txt.split(/\r?\n/).filter(Boolean).map(l => { try { return JSON.parse(l); } catch (e) { return null; } }).filter(Boolean);
  const s = summarize(evs, args.turn);
  if (!s) { console.error('turn not found'); process.exit(1); }
  if (args.writeJson) { fs.writeFileSync(args.writeJson, JSON.stringify(s, null, 2) + '\n', 'utf8'); }
  if (process.argv.includes('--md')) process.stdout.write(mdReport(s));
  else process.stdout.write(JSON.stringify(s, null, 2) + '\n');
}
main().catch(e => { console.error(e); process.exit(1); });
