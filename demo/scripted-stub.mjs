// SCRIPTED STUB, not a live language model. It emits a fixed sequence of tool
// calls for the booking request and reads only the tool results it receives.
// Purpose: drive the real OpenClaw runtime through the real clawdesk-salon MCP bridge.
import http from 'node:http';
import { appendFileSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path';
const LOG = process.env.STUB_LOG || '/tmp/stub/requests.jsonl';
mkdirSync(dirname(LOG), { recursive: true });
const send = (res, obj) => { res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify(obj)); };
function completion(message, finish = 'stop') {
  return { id: 'stub-' + Date.now(), object: 'chat.completion', created: Math.floor(Date.now() / 1000), model: 'scripted-stub',
    choices: [{ index: 0, message, finish_reason: finish }], usage: { prompt_tokens: 1, completion_tokens: 1, total_tokens: 2 } };
}
function toolCall(name, args) {
  return completion({ role: 'assistant', content: null, tool_calls: [{ id: 'call_' + name + '_' + Date.now(), type: 'function', function: { name, arguments: JSON.stringify(args) } }] }, 'tool_calls');
}
function textOf(m) {
  if (!m) return '';
  if (typeof m.content === 'string') return m.content;
  if (Array.isArray(m.content)) return m.content.map(p => p.text || '').join('');
  return '';
}
function parseJson(s) { try { return JSON.parse(s); } catch { return null; } }
http.createServer((req, res) => {
  let raw = '';
  req.on('data', c => { raw += c; });
  req.on('end', () => {
    if (req.url.endsWith('/models')) return send(res, { object: 'list', data: [{ id: 'scripted-stub', object: 'model' }] });
    const body = parseJson(raw) || {};
    const msgs = body.messages || [];
    appendFileSync(LOG, JSON.stringify({ t: new Date().toISOString(), path: req.url, count: msgs.length,
      last: msgs.slice(-3).map(m => ({ role: m.role, name: m.name, content: textOf(m).slice(0, 800) })) }) + '\n');
    const userText = msgs.filter(m => m.role === 'user').map(textOf).join(' ');
    const isBooking = /book/i.test(userText) && /signature cut/i.test(userText);
    if (!isBooking) return send(res, completion({ role: 'assistant', content: 'OK.' }));
    const toolMsgs = msgs.filter(m => m.role === 'tool');
    const n = toolMsgs.length;
    if (n === 0) return send(res, toolCall('clawdesk-salon__clawdesk_services', {}));
    if (n === 1) return send(res, toolCall('clawdesk-salon__clawdesk_availability', { serviceName: 'Signature cut', date: '2030-06-03' }));
    if (n === 2) {
      const avail = parseJson(textOf(toolMsgs[1])) ;
      const payload = avail && avail.content ? parseJson(avail.content[0].text) : parseJson(textOf(toolMsgs[1]));
      const slot = ((payload && payload.slots) || []).find(s => s.startsAt === '2030-06-03T09:00:00.000Z');
      if (!slot) return send(res, completion({ role: 'assistant', content: 'The 09:00 UTC slot is not available, so I did not book it.' }));
      return send(res, toolCall('clawdesk-salon__clawdesk_book_appointment', { serviceName: 'Signature cut', staffId: slot.staffId, startsAt: slot.startsAt, customerName: 'Jamie (synthetic)' }));
    }
    const booked = parseJson(textOf(toolMsgs[2])) || {};
    const b = (booked.content ? parseJson(booked.content[0].text) : booked).booking || {};
    return send(res, completion({ role: 'assistant', content: `Booked: Signature cut with ${b.staffName} on 2030-06-03 at 09:00 UTC, reference ${b.id}.` }));
  });
}).listen(8787, '127.0.0.1', () => console.log('stub on 8787'));
