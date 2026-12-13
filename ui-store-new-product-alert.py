#!/usr/bin/env python3
'''
ui-store-new-product-alert.py

Ubiquiti Web Store new product detector and Discord bot alerter
'''

import urllib.request
import json
import re
import logging
import os

logger = logging.getLogger(__name__)
logging.basicConfig(
    filename='ui-store-new-product-alert.log', level=logging.DEBUG)

# construct https://store.ui.com/us/en

store_url_base: str = "https://store.ui.com"
store_country: str = "us"
store_language: str = "en"
store_url: str = f"{store_url_base}/{store_country}/{store_language}"

build_id_regex: str = r'https://[^/]+/_next/static/([a-zA-Z0-9]+)/_ssgManifest\.js'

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

DISCORD_WEBHOOK: str = os.getenv("DISCORD_WEBHOOK")

def find_build_id() -> str:
    """Funcion to decode the Ui webstore NextJS build ID from the store homepage content

    The UI store is built on shopify with NextJS.
    NextJS static files are hidden behind a build ID in the URL.
    This helper function finds that build ID in the content of the store homepage.

    Args:
        none, uses module constants as input

    Returns:
        A string containing the build ID value

    Raises:
        Re-raises errors from `urllib.request()`, `re.search()`, and `str.decode()` after logging them.
    """
    try:
        store_html: str = urllib.request.urlopen(
            store_url).read().decode("utf-8")
        build_id_value = re.search(build_id_regex, store_html)[1]
        logger.debug(f"Current BuildID: {build_id_value}")
        return build_id_value
    except Exception as e:
        logger.exception(e)
        raise e

# https://store.ui.com/_next/data/<build_id>/us/en/category/<category>.json


def fetch_category_json(build_id_value: str, category: str) -> dict:
    """Downloads Ui store json for a specific category

    The Ui store is built on shopify with NextJS
    Shopify normally has a `products.json` static file you can download to see a
    catalog of all the products in the store.
    NextJS disables this and instead has products files per-category with a
    build ID in the URL.
    This function takes the build ID and category to download, constructs the
    url, downloads the json, converts it to a Python dict and returns that.

    Call this function multiple times, once for each category.

    Args:
        build_id_value (str) : The build ID for NextJS for url construction for downloading the json file
        category (str) : A category of products to retrieve. Valid values are in the `UI_STORE_CATEGORIES` list.

    Returns:
        A Python dict representation of the downloaded json.

    Raises:
        Re-raises errors from `urllib.request` and `str.decode()` after logging them.
    """
    category_url: str = f"{store_url_base}/_next/data/{build_id_value}/{store_country}/{store_language}/category/{category}.json"
    try:
        logger.debug(f"Fetching Category: {category}")
        sub_categories: dict = json.loads(
            urllib.request.urlopen(category_url).read().decode("utf-8"))
        return sub_categories
    except Exception as e:
        logger.exception(e)
        raise e


def parse_products_in_category(category_json_from_store: dict) -> dict:
    """Parse the NextJS json products category file into a dict of all the products it contains

    Drill down in the json files for each category to get the individual products and add them all to a dict.

    Args:
        category_json_from_store (dict) : the dictionary conatining the json downloaded by fetch_category_json

    Returns:
        A dict containing all the products found within the sub-categories in the json from the store.
    """
    products: dict = {}
    for sub_category in category_json_from_store["pageProps"]["subCategories"]:
        logger.debug(f"parsing products in subcategory: {sub_category["id"]}")
        for product in sub_category["products"]:
            old_len = len(products)
            products.update({product.get("id"): product})
            if len(products) > old_len:
                logger.debug(
                    f"found {product["name"]}, added to products dict")
            else:
                logger.debug(f"DUPLICATE! {product["name"]}")
    return products


def fetch_ui_store_products() -> dict:
    """Chains together the functions above to get a dict of all the products on the ui store defined and within the defined categories

    Args:
        none

    Returns:
        dictionary of all products on the store

    Raises:
        None of its own (but may encounter errors from other functions in this module)
    """
    ui_store_products: dict = {}
    build_id = find_build_id()
    for category in UI_STORE_CATEGORIES:
        category_json = fetch_category_json(build_id, category)
        category_products = parse_products_in_category(category_json)
        ui_store_products.update(category_products)
    return ui_store_products


def load_known_products() -> dict:
    """Load known products from products.json file

    Args:
        none

    Returns:
        none

    Raises:
        file errors
    """
    products: dict = {}
    try:
        logger.debug("loading products file")
        with open("products.json", "r") as file:
            products: dict = json.load(file)
            logger.debug(f"loaded known_products is type {type(products)}")
        return products
    except Exception as e:
        logger.exception(e)
        return products


def save_products(products: dict) -> None:
    """Save found products to products.json on disk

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
        return
    except Exception as e:
        logger.exception(e)
        raise e


def detect_new_products(known_products: dict, ui_store_products: dict) -> dict:
    new_products: dict = ui_store_products.copy()
    for product in known_products:
        new_products.pop(known_products[product].get("id"), None)
    return new_products

def discord_alert(product: dict) -> None:
    
    return

def main():
    ui_store_products = fetch_ui_store_products()
    known_products = load_known_products()
    new_products = detect_new_products(known_products, ui_store_products)
    for product in new_products:
        logger.debug(f"new product {new_products[product]["name"]}")
        discord_alert(new_products[product])
    save_products(ui_store_products)


if __name__ == "__main__":
    main()

