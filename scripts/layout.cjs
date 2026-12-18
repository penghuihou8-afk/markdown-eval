// Run against the HTML prepared by evaluate.py, with no remote resource loading.
const {chromium} = require('playwright')
const fs = require('node:fs')
const input = process.argv[2]
const output = process.argv[3]
const styles = `
* { box-sizing:border-box }
body {margin:0; color:#162625; font:16px/1.55 Arial,sans-serif; overflow-wrap:anywhere}
article {max-width:920px; margin:auto; padding:20px}
table {border-collapse:collapse}
td, th {border:1px solid #ccd; padding:6px}
pre {font-size:14px; white-space:pre}
`
async function main() {
  const batch = JSON.parse(fs.readFileSync(input,'utf8'))
  const browser = await chromium.launch({channel:'chrome', headless:true, chromiumSandbox:true})
  try {
    const context = await browser.newContext({offline:true, serviceWorkers:'block', javaScriptEnabled:false})
    await context.route('**/*', route => route.abort())
    const page = await context.newPage()
    const result = {engine:browser.version(), platform:process.platform,
      playwright:require('playwright/package.json').version, rows:[]}
    for (const {id,html,sha256} of batch) {
      await page.setContent(`<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'"><style>${styles}</style><article>${html}</article>`)
      const sizes = {}
      for (const width of [390,1200]) {
        await page.setViewportSize({width,height:844})
        sizes[width] = await page.evaluate(() => {
          const box = document.querySelector('article')
          const right = box.getBoundingClientRect().right - 20
          const count = sel => [...box.querySelectorAll(sel)].filter(
            el => el.getBoundingClientRect().left + el.scrollWidth > right+1).length
          return {page_px: Math.max(0,document.documentElement.scrollWidth-innerWidth),
            wide_tables:count('table'), wide_code:count('pre')}
        })
        sizes[width].contained_px = await page.evaluate(() => {
          const pres = [...document.querySelectorAll("article pre")]
          for (const pre of pres) pre.style.overflowX = "auto"
          const px = Math.max(0,document.documentElement.scrollWidth-innerWidth)
          for (const pre of pres) pre.style.removeProperty("overflow-x")
          return px
        })
      }
      result.rows.push({id,sha256,sizes})
    }
    fs.writeFileSync(output,JSON.stringify(result)+'\n',{flag:'wx'})
    console.log(result.rows.length, 'documents measured in Chrome', result.engine)
  } finally {await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})
