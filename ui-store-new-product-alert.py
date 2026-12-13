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


def find_build_id():
    'products jsons are behind a build ID in their url so I need to figure out the build ID first'
    try:
        store_html : str = urllib.request.urlopen(store_url).read().decode("utf-8")
        build_id_value = re.search(build_id_regex, store_html)[1]
        return build_id_value
    except Exception as e:
        return e

print (find_build_id())