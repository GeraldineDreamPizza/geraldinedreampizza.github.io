#!/usr/bin/python

from pathlib import Path

# Essentially, this is "PHP but I don't wanna download PHP" plus any extras I
# think I need.
INPUT_DIRECTORY = "src/"
OUTPUT_DIRECTORY = "out/"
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

from json import dumps as js_escape, loads as js_unescape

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

def relative_to_cwd(path):
    cwd = Path.cwd().resolve()
    return (cwd / Path(path)).resolve()

def cwd_contains(child):
    cwd = Path.cwd().resolve()
    child = Path(child).resolve()
    return cwd in child.parents

def cwd_contains_relative(child):
    cwd = Path.cwd().resolve()
    child = (cwd / Path(child)).resolve()
    return cwd in child.parents

def source_text(filepath):
    """Source Text

    Source text from one file into the raw file contents of another. Perhaps see
    htmlsafe_source_text if intending to place this in an HTML file, and
    especially if including user input."""
    print("Reading contents of file at {0}".format(relative_to_cwd(filepath)))
    try:
        # Disallow users from entering files not from within the current
        # directory. This is to avoid accidental malicious code from reading
        # private files by mistake.
        if not cwd_contains_relative(filepath):
            print("Could not access file at {0}".format(relative_to_cwd(filepath)))
            return ""

        with open(relative_to_cwd(filepath)) as file:
            return file.read().rstrip("\n")
    except Exception as e:
        # We can't print an error into the output file, so we just leave it
        # blank.
        print("Could not read file at {0}".format(relative_to_cwd(filepath)))
        print(e)
    return ""

# TODO
def function_text(args):
    if len(args) == 0: return 0
    name = args.pop(0)
    match name:
        case "test":
            return " ".join(args)
    return ""

def parse_text(text, root):
    output = ""
    listen = ""
    escaped = False
    text_to_parse = text
    while text_to_parse != "":
        char = text_to_parse[0]
        text_to_parse = text_to_parse[1:]

        if escaped:
            if not ESCAPE_STRING.startswith(char):
                output += "\\"
            escaped = char == "\\"
            output += char
            continue

        if char == "\\":
            escaped = True
            continue

        if listen == "":
            if ESCAPE_STRING.startswith(char):
                listen += char
            else:
                output += char
            continue

        listen += char
        if not listen.startswith(ESCAPE_STRING):
            if ESCAPE_STRING.startswith(listen):
                continue
            else:
                output += listen
                listen = ""
                continue

        if not listen.endswith(UNESCAPE_STRING):
            continue

        if listen.rstrip(UNESCAPE_STRING).endswith("\\"):
            continue

        stripped = listen.strip() \
                .lstrip(ESCAPE_STRING) \
                .rstrip(UNESCAPE_STRING) \
                .split(" ")
        # An empty one also counts as a comment, sometimes useful in HTML for
        # removing whitespace without having to type anything more than the
        # escape strings.
        if len(stripped) == 0:
            listen = ""
            continue
        command = stripped.pop(0)

        listen = ""
        args = stripped
        match command:
            case "raw":
                text_to_parse = source_text(root + " ".join(args)) + text_to_parse
            case "html_raw":
                text_to_parse = html_escape(source_text(root + " ".join(args))) + text_to_parse
            case "js_raw":
                text_to_parse = js_escape(source_text(root + " ".join(args))) + text_to_parse
            case "css_raw":
                text_to_parse = css_escape(source_text(root + " ".join(args))) + text_to_parse

            case "source":
                text_to_parse = template_escape(source_text(root + " ".join(args))) + text_to_parse
            case "html_source":
                text_to_parse = template_escape(html_escape(source_text(root + " ".join(args)))) + text_to_parse
            case "js_source":
                text_to_parse = template_escape(js_escape(source_text(root + " ".join(args)))) + text_to_parse
            case "css_source":
                text_to_parse = template_escape(css_escape(source_text(root + " ".join(args)))) + text_to_parse

            case "function":
                text_to_parse = function_text(args)

            # This is commented out because doing nothing is the default if the
            # command cannot be found. In the case of the command being
            # "comment", we *specifically* will not implement a command with
            # this name, so starting with it will always produce an empty
            # output string.
            # case "comment":
                # continue
            # The same is true for a command of "%"
            # case "%":
            #     continue
            case _:
                continue
    
    return output

if __name__ == "__main__":
    import sys

    # Just to parse some arguments ahead-of-time.
    variables = {}
    index = 0
    while index < len(sys.argv):
        # -var=value
        arg = sys.argv[index]
        if arg.startswith("-") and arg.index("=") > 0:
            split = arg.split("=")

            # Ignore the "-"
            variable = split[0][1:].lower()
            # Any following equals signs are part of the value.
            value = "=".join(split[1:])
            variables[variable] = value
        
            # Since we've already handled it, we're not passing the argumnent on
            # any further.
            sys.argv.pop(index)
        else:
            index += 1

    if len(sys.argv) < 4:
        print("Requires at least 3 arguments:")
        print("Argument one: input directory")
        print("Argument two: output directory")
        print("Arguments three to infinity: files to parse")
        exit

    source_directory = sys.argv[1]
    output_directory = sys.argv[2]
    if not source_directory.endswith("/"):
        source_directory += "/"
    if not output_directory.endswith("/"):
        output_directory += "/"
    files = sys.argv[3:]
    for file in files:
        try:
            source_file = relative_to_cwd(source_directory) / Path(file)
            output_file = relative_to_cwd(output_directory) / Path(file)
            if not cwd_contains(source_file):
                print("File {0} not within directory {1}".format(source_file, \
                        Path.cwd()))
                continue
            if not cwd_contains(output_file):
                print("File {0} not within directory {1}".format(output_file, \
                        Path.cwd()))
                continue

            with open(output_file, "w") as file:
                print("Writing to file at {0}".format(output_file))
                file.write(parse_text(source_text(source_file), source_directory))
        except Exception as e:
            print(e)

