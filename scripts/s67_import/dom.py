"""A small HTML tree for the import tool, on the standard library's parser (no extra dependency).

The sheets are machine-written HTML with inline SVG. `parse` builds a tree of `Node`s; `Node.html()` writes it back.
The parser lowercases names, so SVG's mixed-case tag and attribute names (viewBox, keyTimes, animateTransform, ...) are
restored from the HTML standard's table when written.
"""
from __future__ import annotations

import html as _html
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
SVG_TAGS = {t.lower(): t for t in (
    'altGlyph', 'altGlyphDef', 'altGlyphItem', 'animateColor', 'animateMotion', 'animateTransform', 'clipPath',
    'feBlend', 'feColorMatrix', 'feComponentTransfer', 'feComposite', 'feConvolveMatrix', 'feDiffuseLighting',
    'feDisplacementMap', 'feDistantLight', 'feDropShadow', 'feFlood', 'feFuncA', 'feFuncB', 'feFuncG', 'feFuncR',
    'feGaussianBlur', 'feImage', 'feMerge', 'feMergeNode', 'feMorphology', 'feOffset', 'fePointLight',
    'feSpecularLighting', 'feSpotLight', 'feTile', 'feTurbulence', 'foreignObject', 'glyphRef', 'linearGradient',
    'radialGradient', 'textPath')}
SVG_ATTRS = {a.lower(): a for a in (
    'attributeName', 'attributeType', 'baseFrequency', 'baseProfile', 'calcMode', 'clipPathUnits', 'diffuseConstant',
    'edgeMode', 'filterUnits', 'glyphRef', 'gradientTransform', 'gradientUnits', 'kernelMatrix', 'kernelUnitLength',
    'keyPoints', 'keySplines', 'keyTimes', 'lengthAdjust', 'limitingConeAngle', 'markerHeight', 'markerUnits',
    'markerWidth', 'maskContentUnits', 'maskUnits', 'numOctaves', 'pathLength', 'patternContentUnits',
    'patternTransform', 'patternUnits', 'pointsAtX', 'pointsAtY', 'pointsAtZ', 'preserveAlpha', 'preserveAspectRatio',
    'primitiveUnits', 'refX', 'refY', 'repeatCount', 'repeatDur', 'requiredExtensions', 'requiredFeatures',
    'specularConstant', 'specularExponent', 'spreadMethod', 'startOffset', 'stdDeviation', 'stitchTiles',
    'surfaceScale', 'systemLanguage', 'tableValues', 'targetX', 'targetY', 'textLength', 'viewBox', 'viewTarget',
    'xChannelSelector', 'yChannelSelector', 'zoomAndPan')}


class Node:
    __slots__ = ('tag', 'attrs', 'children', 'parent', 'svg')

    def __init__(self, tag, attrs=None, parent=None, svg=False):
        self.tag = tag
        self.attrs = dict(attrs or {})
        self.children = []
        self.parent = parent
        self.svg = svg

    # --- reading -----------------------------------------------------------------------------------------------
    def get(self, name, default=None):
        return self.attrs.get(name, default)

    def classes(self):
        return (self.attrs.get('class') or '').split()

    def has_class(self, name):
        return name in self.classes()

    def kids(self):
        return [c for c in self.children if isinstance(c, Node)]

    def iter(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.iter()

    def _match(self, tag, cls, attrs):
        if tag is not None and self.tag not in ((tag,) if isinstance(tag, str) else tag):
            return False
        if cls is not None and cls not in self.classes():
            return False
        return all(self.attrs.get(k) == v for k, v in attrs.items())

    def find_all(self, tag=None, cls=None, **attrs):
        return [n for n in self.iter() if n._match(tag, cls, attrs)]

    def find(self, tag=None, cls=None, **attrs):
        for n in self.iter():
            if n._match(tag, cls, attrs):
                return n
        return None

    def closest(self, tag=None, cls=None):
        n = self.parent
        while n is not None:
            if n._match(tag, cls, {}):
                return n
            n = n.parent
        return None

    def text(self):
        out = []
        for c in self.children:
            out.append(c.text() if isinstance(c, Node) else c)
        return ''.join(out)

    # --- changing ------------------------------------------------------------------------------------------------
    def replace_with(self, *items):
        siblings = self.parent.children
        i = next(k for k, c in enumerate(siblings) if c is self)
        for item in items:
            if isinstance(item, Node):
                item.parent = self.parent
        siblings[i:i + 1] = list(items)

    def remove(self):
        self.replace_with()

    # --- writing -------------------------------------------------------------------------------------------------
    def name(self):
        return SVG_TAGS.get(self.tag, self.tag) if self.svg else self.tag

    def open_tag(self):
        parts = [self.name()]
        for k, v in self.attrs.items():
            key = SVG_ATTRS.get(k, k) if self.svg else k
            parts.append(key if v is None else '%s="%s"' % (key, _html.escape(v, quote=True)))
        return '<' + ' '.join(parts) + '>'

    def inner_html(self):
        return ''.join(c.html() if isinstance(c, Node) else _html.escape(c, quote=False) for c in self.children)

    def html(self):
        if self.tag == '#root':
            return self.inner_html()
        if self.tag in VOID and not self.svg:
            return self.open_tag()
        if self.svg and not self.children:
            return self.open_tag()[:-1] + '/>'
        return self.open_tag() + self.inner_html() + '</%s>' % self.name()


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('#root')
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        svg = tag == 'svg' or self.cur.svg
        if self.cur.tag == 'foreignobject':
            svg = tag == 'svg'
        node = Node(tag, attrs, self.cur, svg)
        self.cur.children.append(node)
        if tag not in VOID or svg:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        svg = tag == 'svg' or self.cur.svg
        self.cur.children.append(Node(tag, attrs, self.cur, svg))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(text):
    b = _Builder()
    b.feed(text)
    b.close()
    return b.root


def fragment(text):
    """The nodes of an HTML fragment, as a list (text and elements)."""
    return parse(text).children
