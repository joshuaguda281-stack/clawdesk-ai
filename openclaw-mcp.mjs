import { openDatabase, availability, book } from './server.mjs';

// A deliberately small stdio MCP server for one operator-selected demo tenant.
// The business slug is resolved once at startup and never accepted from tool input.
const slug = process.env.CLAWDESK_BUSINESS_SLUG;
if (!slug || !/^[a-z0-9-]{1,60}$/.test(slug)) {
  process.stderr.write('Set CLAWDESK_BUSINESS_SLUG to the one authorized demo tenant.\n');
  process.exit(2);
}
const db = openDatabase();
const business = db.prepare('SELECT id,name FROM businesses WHERE slug=?').get(slug);
if (!business) {
  process.stderr.write('Configured ClawDesk demo tenant was not found.\n');
  db.close();
  process.exit(2);
}
const tools = [
  { name:'clawdesk_services', description:'Read active salon services for the single tenant configured when this MCP server started. Call before availability lookup.', inputSchema:{type:'object',properties:{},additionalProperties:false} },
  { name:'clawdesk_availability', description:'Check real saved business and staff availability for a service and UTC calendar date. Use the returned exact startsAt and staffId; never claim an unreturned slot is available.', inputSchema:{type:'object',properties:{serviceName:{type:'string',minLength:1,maxLength:100},date:{type:'string',pattern:'^\\d{4}-\\d{2}-\\d{2}$'}},required:['serviceName','date'],additionalProperties:false} },
  { name:'clawdesk_book_appointment', description:'Create and persist one confirmed sandbox booking for the configured tenant. Only call after the customer explicitly requested a booking and clawdesk_availability returned the exact slot. The server independently revalidates service, staff, hours, conflicts, and future time. No messages or payments are sent.', inputSchema:{type:'object',properties:{serviceName:{type:'string',minLength:1,maxLength:100},staffId:{type:'string',minLength:1,maxLength:50},startsAt:{type:'string',format:'date-time'},customerName:{type:'string',minLength:1,maxLength:120}},required:['serviceName','staffId','startsAt','customerName'],additionalProperties:false} }
];
function service(name) { return db.prepare('SELECT id,name,duration_min,price_cents FROM services WHERE business_id=? AND active=1 AND name=? COLLATE NOCASE').get(business.id,name); }
function result(value) { return { content:[{type:'text',text:JSON.stringify(value)}] }; }
function call(name,args={}) {
  if (name==='clawdesk_services') return result({business:business.name,services:db.prepare('SELECT id,name,duration_min,price_cents FROM services WHERE business_id=? AND active=1 ORDER BY name').all(business.id)});
  if (name==='clawdesk_availability') {
    const svc=service(args.serviceName);
    if (!svc) throw new Error('Active service not found for configured tenant');
    const slots=availability(db,business.id,svc.id,args.date).slice(0,40);
    return result({business:business.name,service:svc.name,date:args.date,timezone:'UTC',slots});
  }
  if (name==='clawdesk_book_appointment') {
    const svc=service(args.serviceName);
    if (!svc) throw new Error('Active service not found for configured tenant');
    const slots=availability(db,business.id,svc.id,String(args.startsAt||'').slice(0,10));
    const slot=slots.find(x=>x.startsAt===args.startsAt&&x.staffId===args.staffId);
    if (!slot) throw new Error('Requested slot is not currently available for that staff member');
    const booking=book(db,{businessId:business.id,serviceId:svc.id,staffId:slot.staffId,customerName:args.customerName,startsAt:slot.startsAt,source:'sandbox_assistant'});
    db.prepare('INSERT INTO agent_tool_calls(id,business_id,tool_name,result_ref,created_at) VALUES(?,?,?,?,?)').run(crypto.randomUUID(),business.id,'clawdesk_book_appointment',booking.id,new Date().toISOString());
    return result({business:business.name,booking,verifiedPersisted:!!db.prepare('SELECT 1 FROM bookings b JOIN agent_tool_calls a ON a.business_id=b.business_id AND a.result_ref=b.id WHERE b.business_id=? AND b.id=? AND a.tool_name=?').get(business.id,booking.id,'clawdesk_book_appointment')});
  }
  throw new Error('Unknown tool');
}
function send(message) { process.stdout.write(JSON.stringify(message)+'\n'); }
function handle(msg) {
  if (!msg || typeof msg!=='object' || Array.isArray(msg)) return;
  const hasId=Object.hasOwn(msg,'id');
  if (msg.method==='notifications/initialized' || msg.method==='notifications/cancelled') return;
  if (!hasId) return;
  try {
    let body;
    if (msg.method==='initialize') body={protocolVersion:'2025-03-26',capabilities:{tools:{listChanged:false}},serverInfo:{name:'clawdesk-salon',version:'1.0.0'}};
    else if (msg.method==='ping') body={};
    else if (msg.method==='tools/list') body={tools};
    else if (msg.method==='tools/call') {
      if (!msg.params || typeof msg.params.name!=='string' || !msg.params.arguments || typeof msg.params.arguments!=='object' || Array.isArray(msg.params.arguments)) throw new Error('Invalid tool arguments');
      try { body=call(msg.params.name,msg.params.arguments); }
      catch(e) { body={isError:true,content:[{type:'text',text:e.status?e.message:(e.message||'Tool call failed')}]}; }
    } else { send({jsonrpc:'2.0',id:msg.id,error:{code:-32601,message:'Method not found'}}); return; }
    send({jsonrpc:'2.0',id:msg.id,result:body});
  } catch(e) { send({jsonrpc:'2.0',id:msg.id,error:{code:-32602,message:e.message||'Invalid request'}}); }
}
let pending='';
process.stdin.setEncoding('utf8');
process.stdin.on('data',chunk=>{
  pending+=chunk;
  if (pending.length>1048576) { process.stderr.write('MCP request exceeds 1 MiB.\n'); process.exit(1); }
  for (;;) { const n=pending.indexOf('\n'); if(n<0) break; const line=pending.slice(0,n); pending=pending.slice(n+1); if(!line.trim()) continue; try { handle(JSON.parse(line)); } catch { send({jsonrpc:'2.0',id:null,error:{code:-32700,message:'Parse error'}}); } }
});
process.stdin.on('end',()=>{ db.close(); });
process.on('SIGTERM',()=>{ db.close(); process.exit(0); });
process.on('SIGINT',()=>{ db.close(); process.exit(0); });
