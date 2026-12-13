#!/usr/bin/env python3
'''
ui-store-new-product-alert.py

Ubiquiti We Store new priduct detector and discord bot alerter
'''

import urllib.request
import json
import re
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(filename='ui-store-new-product-alert.log', level=logging.DEBUG)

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

def find_build_id() -> str:
    """helper funcion to decode the ui webstore next js build ID from the store homepage content
    
    the UI store is built on shopify with nextjs.
    nextjs static files are hidden behind a build id in the url.
    this helper function finds that build ID in the content of the store homepage.

    Args:
        none, uses global variables as input
    
    Returns:
        A string containing the build ID value
    
    Raises:
        urllib errors
    """
    try:
        store_html : str = urllib.request.urlopen(store_url).read().decode("utf-8")
        build_id_value = re.search(build_id_regex, store_html)[1]
        logger.debug(f"Current BuildID: {build_id_value}")
        return build_id_value
    except Exception as e:
        logger.exception(e)
        raise e

# https://store.ui.com/_next/data/<build_id>/us/en/category/<category>.json

def fetch_category_json(build_id_value : str, category : str) -> dict:
    """downloads ui store json for a specific category
    
    the ui store is built on shopify with nextjs
    shopify normally has a products.json static file you can download to see a catalog of all the products in the store
    nextjs disables this and instead has products files per category with a build id in the url
    this helper function takes the build id and which category you want to download, it constructs the url, downloads the file, converts it to a dict and returns the dict.
    call this function multiple times, once for each category you want to download the file for.

    Args:
        build_id_value (str) : the build id for nextjs for url construction for downloading the json file
        category (str) : a valid caegory for url construction for json downloading
    
    Returns:
        a dictoinary containing the content of the json downloaded with the supplied build ID and category
    
    Raises:
        urllib errors
    """
    category_url : str = f"{store_url_base}/_next/data/{build_id_value}/{store_country}/{store_language}/category/{category}.json"
    try:
        logger.debug(f"Fetching Category: {category}")
        sub_categories : dict = json.loads(urllib.request.urlopen(category_url).read().decode("utf-8"))
        return sub_categories
    except Exception as e:
            logger.exception(e)
            raise e

def parse_products_in_category(category_json_from_store : dict) -> dict:
    """this function parses the nextjs json products category file into a dict of all the products it contains
    
    drill down in the json files for each category to get the indevidual products and add them all to a dict.

    Args:
        category_json_from_store (dict) : the dictionary conatining the json downloaded by fetch_category_json
    
    Returns:
        a dict containing all the products found within the sub-categories in the json from the store.
    """
    products : dict = {}
    for sub_category in category_json_from_store["pageProps"]["subCategories"]:
        logger.debug(f"parsing products in subcategory: {sub_category["id"]}")
        for product in sub_category["products"]:
            old_len = len(products)
            products.update({product.get("id"):product})
            if len(products) > old_len:
                 logger.debug(f"found {product["name"]}, added to products dict")
            else:
                 logger.debug(f"DUPLICATE! {product["name"]}")
    return products

def fetch_ui_store_products() -> dict:
    """this function chains together the functions above to get a dict of all the products on the ui store defined and within the defined categories
    
    Args:
        none
    
    Returns:
        dictionary of all products on the store
    
    Raises:
        any errors from urllib raised by the used functions
    """
    ui_store_products : dict = {}
    build_id = find_build_id()
    for category in UI_STORE_CATEGORIES:
        category_json = fetch_category_json(build_id, category)
        category_products = parse_products_in_category(category_json)
        ui_store_products.update(category_products)
    return ui_store_products

def load_known_products() -> dict:
    """load known products from products.json file
    
    Args:
        none
    
    Returns:
        none
    
    Raises:
        file errors
    """
    products : dict = {}
    try:
        logger.debug("loading products file")
        with open("products.json", "r") as file:
            products : dict = json.load(file)
            logger.debug(type(products))
        return products
    except Exception as e:
            logger.exception(e)
            return products

def save_products(products : dict) -> dict:
    """save found products to products.json on disk

    Args:
        products (dict) : dictionary of all known products
    
    returns:
        none
    
    Raises:
        file errors
    """
    try:
        logger.debug("saving products file")
        with open("products.json", "w") as file:
            json.dump(products, file)
    except Exception as e:
            logger.exception(e)
            raise e

def detect_new_products(known_products : dict, ui_store_products : dict) -> dict:
    new_products : dict = ui_store_products.copy()
    for product in known_products:
        new_products.pop(known_products[product].get("id"), None)
    return new_products

def main():
    ui_store_products = fetch_ui_store_products()
    known_products = load_known_products()
    new_products = detect_new_products(known_products, ui_store_products)
    print (new_products)
    save_products(ui_store_products)

if __name__ == "__main__":
    main()