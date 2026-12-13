#!/usr/bin/env python3
'''
ui-store-new-product-alert.py

Ubiquiti We Store new priduct detector and discord bot alerter
'''

import urllib.request
import json
import re

# construct https://store.ui.com/us/en

store_url_base : str = "https://store.ui.com"
store_country : str = "us"
store_language : str = "en"
store_url : str = f"{store_url_base}/{store_country}/{store_language}"

build_id_regex : str = r'https://[^/]+/_next/static/([a-zA-Z0-9]+)/_ssgManifest\.js'

UI_STORE_CATEGORIES = [
# UniFi Categories
    "all-cloud-gateways",
    "all-switching",
    "all-wifi",
    "all-physical-security",
    "all-door-access",
    "all-integrations",
    "accessories-installations",
# UISP Categories
    "all-60ghz-wireless",
    "all-wireless",
    "all-fiber",
    "all-wired",
    "all-accessory-tech",
]

def find_build_id():
    'products jsons are behind a build ID in their url so I need to figure out the build ID first'
    try:
        store_html : str = urllib.request.urlopen(store_url).read().decode("utf-8")
        build_id_value = re.search(build_id_regex, store_html)[1]
        return build_id_value
    except Exception as e:
        return e

# https://store.ui.com/_next/data/<build_id>/us/en/category/<category>.json

def fetch_category_json(build_id_value : str, category : str):
    category_url : str = f"{store_url_base}/_next/data/{build_id_value}/{store_country}/{store_language}/category/{category}.json"
    try:
        sub_categories : dict = json.loads(urllib.request.urlopen(category_url).read().decode("utf-8"))
        return sub_categories
    except Exception as e:
            return e

def parse_products_in_category(category_json_from_store : dict):
    products : dict = {}
    for sub_category in category_json_from_store["pageProps"]["subCategories"]:
        for product in sub_category["products"]:
            #print(product)
            #print ("-----------------------------------------------------------------------")
            products.update({product.get("id"):product})
    return products

def find_all_products():
    products : dict = {}
    build_id = find_build_id()
    for category in UI_STORE_CATEGORIES:
        category_json = fetch_category_json(build_id, category)
        category_products = parse_products_in_category(category_json)
        products.append(category_products)
    return products

def load_known_products():
    products : dict = {}
    with open("products.json") as f:
        products = json.loads(f.read())
    return products

def save_products(products : dict):
    with open("products.json", "w") as f:
        f.write(json.dump(products))