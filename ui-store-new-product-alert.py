#!/usr/bin/env python3
'''
ui-store-new-product-alert.py

Ubiquiti We Store new priduct detector and discord bot alerter
'''

import urllib.request
import json
import re

store_url = "https://store.ui.com/us/en"
build_id_regex = "https:\/\/[^/]+\/_next\/static\/([a-zA-Z0-9]+)\/_ssgManifest\.js"


def find_build_id():
    'products jsons are behind a build ID in their url so I need to figure out the build ID first'
    try:
        store_html = urllib.request.urlopen(store_url)
        build_id_value = re.search(build_id_regex, store_html)
        return build_id_value
    except:
        return None

