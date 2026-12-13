#!/usr/bin/env python3
'''
ui-store-new-product-alert.py

Ubiquiti We Store new priduct detector and discord bot alerter
'''

import urllib.request
import json
import re

store_url : str = "https://store.ui.com/us/en"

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

