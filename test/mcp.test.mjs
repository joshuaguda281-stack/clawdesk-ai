import test from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { randomUUID } from 'node:crypto';
import { openDatabase } from '../server.mjs';

const script=resolve('openclaw-mcp.mjs');
test('OpenClaw MCP bridge exposes pinned-tenant lookup and persists verified bookings',async t=>{
  const dir=mkdtempSync(join(tmpdir(),'clawdesk-mcp-')),dbPath=join(dir,'fixture.sqlite'),db=openDatabase(dbPath);
  t.after(()=>{try{db.close();}catch{}rmSync(dir,{recursive:true,force:true});});
  const id=randomUUID(),svc=randomUUID(),staff=randomUUID(),created=new Date().toISOString();
  db.prepare('INSERT INTO businesses(id,name,slug,email,password_hash,created_at) VALUES(?,?,?,?,?,?)').run(id,'Fictional Demo Salon','fictional-demo','owner@example.test','not-a-login','2026-01-01T00:00:00.000Z');
  db.prepare('INSERT INTO services(id,business_id,name,duration_min,price_cents,created_at) VALUES(?,?,?,?,?,?)').run(svc,id,'Signature cut',45,3000,created);
  db.prepare('INSERT INTO staff(id,business_id,name,created_at) VALUES(?,?,?,?)').run(staff,id,'Demo Stylist',created);
  db.prepare('INSERT INTO staff_services(business_id,staff_id,service_id) VALUES(?,?,?)').run(id,staff,svc);
  db.prepare('INSERT INTO business_hours VALUES(?,?,?,?,1)').run(id,1,'09:00','17:00');
  db.prepare('INSERT INTO staff_hours VALUES(?,?,?,?,?,1)').run(id,staff,1,'09:00','17:00');
  db.close();
  const proc=spawn(process.execPath,[script],{cwd:resolve('.'),env:{...process.env,DATABASE_PATH:dbPath,CLAWDESK_BUSINESS_SLUG:'fictional-demo'},stdio:['pipe','pipe','pipe']});
  const out=[],errs=[];proc.stdout.setEncoding('utf8');proc.stderr.setEncoding('utf8');proc.stdout.on('data',x=>out.push(x));proc.stderr.on('data',x=>errs.push(x));
  const messages=[
    {jsonrpc:'2.0',id:1,method:'initialize',params:{protocolVersion:'2025-03-26',capabilities:{},clientInfo:{name:'contract-test',version:'1'}}},
    {jsonrpc:'2.0',id:2,method:'tools/list',params:{}},
    {jsonrpc:'2.0',id:3,method:'tools/call',params:{name:'clawdesk_services',arguments:{}}},
    {jsonrpc:'2.0',id:4,method:'tools/call',params:{name:'clawdesk_availability',arguments:{serviceName:'Signature cut',date:'2030-06-03'}}},
    {jsonrpc:'2.0',id:5,method:'tools/call',params:{name:'clawdesk_book_appointment',arguments:{serviceName:'Signature cut',staffId:staff,startsAt:'2030-06-03T09:00:00.000Z',customerName:'Fictional Customer',businessId:'attacker-selected-tenant'}}}
  ];
  proc.stdin.end(messages.map(JSON.stringify).join('\n')+'\n');
  const code=await new Promise((resolvePromise,reject)=>{const timer=setTimeout(()=>{proc.kill('SIGKILL');reject(new Error('MCP child timed out'));},5000);proc.once('error',e=>{clearTimeout(timer);reject(e);});proc.once('close',c=>{clearTimeout(timer);resolvePromise(c);});});
  assert.equal(code,0,errs.join(''));
  const replies=out.join('').trim().split('\n').map(JSON.parse);assert.equal(replies.length,5);
  assert.equal(replies[0].result.serverInfo.name,'clawdesk-salon');
  assert.deepEqual(replies[1].result.tools.map(x=>x.name),['clawdesk_services','clawdesk_availability','clawdesk_book_appointment']);
  assert.equal(JSON.parse(replies[2].result.content[0].text).services[0].name,'Signature cut');
  const slots=JSON.parse(replies[3].result.content[0].text).slots;assert.ok(slots.some(x=>x.startsAt==='2030-06-03T09:00:00.000Z'&&x.staffId===staff));
  const booked=JSON.parse(replies[4].result.content[0].text);assert.equal(booked.verifiedPersisted,true);assert.equal(booked.booking.status,'confirmed');
  const verify=openDatabase(dbPath);assert.equal(verify.prepare('SELECT source FROM bookings WHERE id=?').get(booked.booking.id).source,'sandbox_assistant');assert.equal(verify.prepare('SELECT count(*) n FROM agent_tool_calls WHERE business_id=? AND result_ref=? AND tool_name=?').get(id,booked.booking.id,'clawdesk_book_appointment').n,1);assert.equal(verify.prepare('SELECT count(*) n FROM bookings WHERE business_id<>?').get(id).n,0);verify.close();
});

test('MCP server refuses to start without a valid pinned tenant',async()=>{
  const proc=spawn(process.execPath,[script],{cwd:resolve('.'),env:{...process.env,CLAWDESK_BUSINESS_SLUG:''},stdio:['pipe','pipe','pipe']});let err='';proc.stderr.setEncoding('utf8');proc.stderr.on('data',x=>err+=x);proc.stdin.end();const code=await new Promise(resolvePromise=>proc.once('close',resolvePromise));assert.equal(code,2);assert.match(err,/CLAWDESK_BUSINESS_SLUG/);
});
