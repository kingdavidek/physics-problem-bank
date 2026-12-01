// TeX to MathML with MathJax 3.2.2, the version the site loads (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, section 4).
// Reads [{tex, display}] as JSON on stdin and writes [MathML, or "ERROR ..."] as JSON on stdout.
// NODE_PATH names the folder that holds mathjax-full (npm install mathjax-full@3.2.2).
const {mathjax} = require('mathjax-full/js/mathjax.js');
const {TeX} = require('mathjax-full/js/input/tex.js');
const {liteAdaptor} = require('mathjax-full/js/adaptors/liteAdaptor.js');
const {RegisterHTMLHandler} = require('mathjax-full/js/handlers/html.js');
const {AllPackages} = require('mathjax-full/js/input/tex/AllPackages.js');
const {SerializedMmlVisitor} = require('mathjax-full/js/core/MmlTree/SerializedMmlVisitor.js');
const {STATE} = require('mathjax-full/js/core/MathItem.js');

RegisterHTMLHandler(liteAdaptor());
const packages = AllPackages.filter(name => name !== 'bussproofs');
const visitor = new SerializedMmlVisitor();

let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', chunk => { input += chunk; });
process.stdin.on('end', () => {
  const out = JSON.parse(input).map(({tex, display}) => {
    // a fresh document per formula, so a \def or \label in one cannot change the next
    const doc = mathjax.document('', {InputJax: new TeX({packages})});
    try {
      const mml = visitor.visitTree(doc.convert(tex, {display, end: STATE.CONVERT}));
      const error = mml.match(/<merror[^>]*title="([^"]*)"/);
      return error ? 'ERROR ' + error[1] : mml;
    } catch (err) {
      return 'ERROR ' + (err && err.message ? err.message : String(err));
    }
  });
  process.stdout.write(JSON.stringify(out));
});
