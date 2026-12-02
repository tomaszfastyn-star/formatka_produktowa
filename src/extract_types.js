const fs=require('fs');
let html=fs.readFileSync('formatka_dynamiczna.html','utf8');
const m=html.match(/<script>([\s\S]*?)<\/script>/);
let js=m[1]+'\n;module.exports={TYPES};';
global.document={getElementById:()=>({}),querySelector:()=>({}),querySelectorAll:()=>[]};
const mod={exports:{}};
new Function('module','document','Blob','URL',js)(mod,global.document,function(){},{createObjectURL:()=>''});
fs.writeFileSync('types.json',JSON.stringify(mod.exports.TYPES,null,1));
console.log('exported');