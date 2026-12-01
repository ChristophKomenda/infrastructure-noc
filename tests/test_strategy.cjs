const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const elements = new Map();
const ctx = {HTMLElement: class {}, customElements:{get:k=>elements.get(k),define:(k,v)=>elements.set(k,v)},window:{}};
vm.createContext(ctx);
const source = fs.readFileSync('custom_components/infrastructure_noc/strategy.js','utf8');
vm.runInContext(source,ctx);
vm.runInContext(`{${source}}`,ctx);
assert.equal(ctx.window.customStrategies.length,1);
const strategy = elements.get('ll-strategy-dashboard-infrastructure-noc');
(async()=>{
const result = {views:[]};
assert.equal(await strategy.generate({}, {callWS: async msg=>{assert.equal(msg.type,'infrastructure_noc/dashboard');return result;}}),result);
await assert.rejects(strategy.generate({}, {callWS:async()=>{throw new Error('not loaded');}}));
console.log('Strategy tests passed');
})().catch(e=>{console.error(e);process.exitCode=1;});
