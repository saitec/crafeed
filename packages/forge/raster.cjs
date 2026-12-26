// draws a logo file big, so its outline can be traced
const {chromium}=require('playwright'),fs=require('fs');const [,,f,out,W]=process.argv;(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:+W,height:+W}});const m=f.endsWith('svg')?'image/svg+xml':'image/webp';
await p.setContent(`<body style="margin:0;background:transparent"><img style="width:${W}px;display:block" src="data:${m};base64,${fs.readFileSync(f).toString('base64')}">`);await p.waitForTimeout(150);await (await p.$('img')).screenshot({path:out,omitBackground:true});await b.close()})()
