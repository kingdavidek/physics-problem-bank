// Typeset an HTML page the way the revision sheets were saved: MathJax 3.2.2, TeX input, SVG output with a global
// glyph cache, and assistive MathML. Reads the page on stdin, writes it typeset on stdout. Used only to build the
// sample sheets of scripts/s67_import/sample/ (make_sample.py). NODE_PATH names the folder that holds mathjax-full.
const {mathjax} = require('mathjax-full/js/mathjax.js');
const {TeX} = require('mathjax-full/js/input/tex.js');
const {SVG} = require('mathjax-full/js/output/svg.js');
const {liteAdaptor} = require('mathjax-full/js/adaptors/liteAdaptor.js');
const {RegisterHTMLHandler} = require('mathjax-full/js/handlers/html.js');
const {AssistiveMmlHandler} = require('mathjax-full/js/a11y/assistive-mml.js');
const {AllPackages} = require('mathjax-full/js/input/tex/AllPackages.js');

const adaptor = liteAdaptor();
AssistiveMmlHandler(RegisterHTMLHandler(adaptor));
let input = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', chunk => { input += chunk; });
process.stdin.on('end', () => {
  const html = mathjax.document(input, {
    InputJax: new TeX({packages: AllPackages.filter(name => name !== 'bussproofs')}),
    OutputJax: new SVG({fontCache: 'global'}),
    skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code', 'svg'],
  });
  html.render();
  process.stdout.write('<!DOCTYPE html>\n' + adaptor.outerHTML(adaptor.root(html.document)));
});
