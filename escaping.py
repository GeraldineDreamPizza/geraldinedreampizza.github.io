# Y'know, I wonder where I've seen something like these before...
ESCAPE_STRING = "<%"
UNESCAPE_STRING = "%>"
# A backslash before the start/end symbol is ignored and the symbol should be
# treated as regular text.

# https://stackoverflow.com/a/7088472
# Renaming from `escape` to `html_unescape` because of global namespace
# pollution, and because I'm planning to (ideally) implement JavaScript and CSS
# escaping and unescaping.
from html import escape as html_escape
try:
    from html import unescape as html_unescape
except ImportError:
    # from html.parser import HTMLParser
    # unescape = HTMLParser().unescape
    import html.parser
    html_unescape = html.parser.HTMLParser().unescape

from json import dumps as js_escape_quoted, loads as js_unescape

def js_escape(string):
    return js_escape_quoted(string)[1:-1]

def css_escape(string):
    return string.replace('"', '\\"').replace("'", "\\'")
def css_unescape(string):
    return string.replace('\\"', '"').replace("\\'", "'")

def template_escape(string):
    return string \
            .replace(ESCAPE_STRING, "\\" + ESCAPE_STRING) \
            .replace(UNESCAPE_STRING, "\\" + UNESCAPE_STRING)
def template_unescape(string):
    return string \
            .replace("\\" + ESCAPE_STRING, ESCAPE_STRING) \
            .replace("\\" + UNESCAPE_STRING, UNESCAPE_STRING)
