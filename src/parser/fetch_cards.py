import json
import requests
import random
import time
from urllib.parse import urlparse, urlencode

CATEGORIES = {
    "tablets": "https://ozon.kz/category/planshety-15525/",
    "smartphones": "https://ozon.kz/category/smartfony-15502/",
    "laptop": "https://ozon.kz/category/noutbuki-15692/"
}

cookies = {
    '__Secure-ETC': '',
    'abt_data': '',
    '__Secure-access-token': '',
    '__Secure-refresh-token': '',
    '__Secure-ab-group': '',
    '__Secure-user-id': '',
    '__Secure-ext_xcid': '',
    'ADDRESSBOOKBAR_WEB_CLARIFICATION': '',
    'rfuid': '',
    'xcid': '',
    'guest': '',
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:149.0) Gecko/20100101 Firefox/149.0',
    'Accept': 'application/json',
    'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
    # 'Accept-Encoding': 'gzip, deflate, br, zstd',
    'Referer': 'https://ozon.kz/product/apple-smartfon-iphone-15-sim-esim-128-gb-siniy-1185261285/',
    'x-o3-app-name': 'dweb_client',
    'x-o3-app-version': 'release_17-3-2026_ce6c79ce',
    'x-o3-manifest-version': 'frontend-ozon-ru:ce6c79cef2b7331e4395150280f540142b988351,pdp-render-api:78e197ee0d8ae5c23c94ce213be958a3008657e8,checkout-render-api:5feb5c71178296edb24e269302b89b1634a840c5,sf-render-api:95ac8be2cfc5f71340c6200f8f03b667761aeb5b,search-render-api:d8b94ab92cb85a8ae66991d36f72b7eb32f069bb,fav-render-api:98a701174a7f5f23dff57e880f2c6fdf76ab5a5a',
    'x-page-previous': 'category',
    'Content-Type': 'application/json',
    'Connection': 'keep-alive',

    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-origin',
    'Priority': 'u=4',
    # Requests doesn't support trailers
    # 'TE': 'trailers',
}


def fetch_product_data(product_url):
    try:
        path = urlparse(product_url).path
        if not path.endswith('/'): path += '/'
        product_id = path.split('-')[-1].strip('/')
    except:
        return None

    result = {
        "url": product_url,
        "product_id": product_id,
        "base_info": {
            "name": None,
            "price": None,
            "old_price": None,
            "installment_price": None,
            "product_rating": None,
            "reviews_count": None,
            "seller_name": None,
            "seller_rating": None
        },
        "characteristics": {}
    }

    # 1. API BASIC INFORMATION
    api_url_1 = f"https://ozon.kz/api/entrypoint-api.bx/page/json/v2?url=%2Fproduct%2F{product_id}%2F"
    try:
        res1 = requests.get(api_url_1, headers=headers, cookies=cookies, timeout=10)
        if res1.status_code == 200:
            data = res1.json()
            states = data.get('widgetStates', {})
            
            for state_key, v in states.items():
                state_data = json.loads(v) if isinstance(v, str) else v
                if not state_data: continue

                # --- Price and Old Price ---
                if isinstance(state_data, dict) and 'price' in state_data and 'originalPrice' in state_data:
                    result["base_info"]["price"] = str(state_data.get('price'))
                    result["base_info"]["old_price"] = str(state_data.get('originalPrice'))

                # --- Installment plan ---
                if 'webInstallmentPurchase' in state_key and not result["base_info"]['installment_price']:
                    try:
                        raw_inst = state_data['colorBlock']['data']['text'][0]['content']
                        result["base_info"]['installment_price'] = str(raw_inst)
                    except: pass

                # --- Product Rating and Number of Reviews ---
                if 'webSingleProductScore' in state_key:
                    text_rating = state_data.get('text', '') # Формат: "4.8 • 150 отзывов"
                    if '•' in text_rating:
                        parts = text_rating.split('•')
                        result["base_info"]['product_rating'] = parts[0].strip()
                        result["base_info"]['reviews_count'] = ''.join(filter(str.isdigit, parts[1]))

                # --- Store and its rating ---
                if 'webCurrentSeller' in state_key:
                    seller_name = state_data.get('sellerCell', {}).get('centerBlock', {}).get('title', {}).get('text')
                    seller_rating = state_data.get('rating', {}).get('title', {}).get('text')
                    result["base_info"]['seller_name'] = seller_name
                    result["base_info"]['seller_rating'] = seller_rating

                # --- FULL ---
                if 'webStickyProducts' in state_key:
                    result["base_info"]['name'] = state_data.get('name')

    except Exception as e:
        print(f"Ошибка в блоке base_info: {e}")

    # 2.CHARACTERISTICS
    params2 = {'url': path, 'layout_container': 'pdpPage2column', 'layout_page_index': '2', 'sh': 'cdOwHlpGzA'}
    api_url_2 = f"https://ozon.kz/api/entrypoint-api.bx/page/json/v2?{urlencode(params2)}"
    
    try:
        headers['Referer'] = product_url
        res2 = requests.get(api_url_2, headers=headers, cookies=cookies, timeout=10)
        if res2.status_code == 200:
            states = res2.json().get('widgetStates', {})
            for k, v in states.items():
                if 'webCharacteristics' in k:
                    raw_data = json.loads(v) if isinstance(v, str) else v
                    all_chars = []
                    if 'characteristics' in raw_data:
                        for group in raw_data['characteristics']:
                            all_chars.extend(group.get('short', []))
                            all_chars.extend(group.get('long', []))
                    
                    for char in all_chars:
                        name = char.get('name')
                        vals = char.get('values', [])
                        val_text = ", ".join([v.get('text', '') for v in vals if v.get('text')])
                        if name and val_text:
                            result["characteristics"][name] = val_text
                    break
    except: pass

    return result

