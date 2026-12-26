// node packages/site-checks/share.cjs      the picture people see when the link is shared: apps/web/site/img/share.jpg, taken from the top of the built page
const path = require('path'), { run } = require('./browser.cjs')
run(async (p) => {
  await p.addStyleTag({ content: `.start, header .ends, header nav { display: none !important } .hello.wrap { min-height: 0; height: 558px; padding-block: 0 } .hello h1 { font-size: 104px !important; align-self: center } .hello.wrap { grid-template-rows: 1fr } .ad { width: 424px !important }` })
  await p.waitForTimeout(3000); await p.screenshot({ path: path.join(__dirname, '../../apps/web/site/img/share.jpg'), type: 'jpeg', quality: 88 }); console.log('share.jpg')
}, { context: { viewport: { width: 1200, height: 630 } } }).catch((e) => { console.error(e.message); process.exit(1) })
