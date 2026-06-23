#!/usr/bin/env python
from escaping import *
functions = {}

REGULAR_PIZZA_PRICE = 8.5
GOURMET_PIZZA_PRICE = 5 + REGULAR_PIZZA_PRICE

pizza_information = []
import json
with open("pizza_info.json", "r") as data_file:
    info = json.load(data_file)
    pizza_information = info["pizzas"]
    REGULAR_PIZZA_PRICE = info["regular_pizza_price"]
    GOURMET_PIZZA_PRICE = info["gourmet_pizza_price"]

def html_menu():
    string = ""
    for pizza in pizza_information:
        if pizza["is_gourmet"]:
            continue
        string += """<div class="pizza-outer"><div class="pizza-inner">
        <div class="miniheader">
            <p>${0:.2f}</p>
            <h3>{1}</h3>
        </div>
        <img src="{2}">
        <p>{3}</p></div>
        </div>""".format(
            REGULAR_PIZZA_PRICE,
            html_escape(pizza["name"]),
            html_escape(pizza["image_url"]),
            html_escape(pizza["description"])
        )
    return string
functions["html_menu"] = html_menu

def html_menu_gourmet():
    string = ""
    for pizza in pizza_information:
        if not pizza["is_gourmet"]:
            continue
        string += """<div class="pizza-outer"><div class="pizza-inner">
        <div class="miniheader">
            <p>${0:.2f}</p>
            <h3>{1}</h3>
        </div>
        <img src="{2}">
        <p>{3}</p></div>
        </div>""".format(
            GOURMET_PIZZA_PRICE,
            html_escape(pizza["name"]),
            html_escape(pizza["image_url"]),
            html_escape(pizza["description"])
        )
    return string
functions["html_menu_gourmet"] = html_menu_gourmet

def js_menu():
    string = "var menuItems = ["
    for pizza in pizza_information:
        string += """
  {{
    name: {0},
    isGourmet: {1},
    price: {2},
    description: {3}
  }},""".format(
            js_escape_quoted(pizza["name"]),
            str(pizza["is_gourmet"]).lower(),
            pizza["price"],
            js_escape_quoted(pizza["description"])
        )
    string = string[:-1]
    string += "\n];"
    return string
functions["js_menu"] = js_menu

def script_text(args):
    if len(args) == 0: return ""
    text = functions[args[0]](*args[1:])
    if not type(text) == str:
        return ""
    return text
