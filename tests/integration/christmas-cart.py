import json
import urllib.request
import http.cookiejar
import urllib.error
import time

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

def request(path, data=None):
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request('https://ossomosso.com' + path, data=body, headers={
        'Content-Type': 'application/json', 'Accept': 'application/json',
        'User-Agent': 'Ossomosso Christmas verification', 'Origin': 'https://ossomosso.com'
    })
    for attempt in range(4):
        time.sleep(0.8)
        try:
            with opener.open(req, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 3:
                raise
            time.sleep(min(30, int(error.headers.get('Retry-After', '10'))))

lamp = 57603928588620
portable = 59782137741644
vase = 58237374366028
upgrade = 59791062958412
cases = [
    ('one piece', [(lamp, 1)], 5500),
    ('one piece plus bulb upgrade', [(lamp, 1), (upgrade, 1)], 6500),
    ('two identical pieces', [(lamp, 2)], 8800),
    ('portable lamp plus vase', [(portable, 1), (vase, 1)], 9920),
    ('three pieces', [(lamp, 1), (portable, 1), (vase, 1)], 14320),
    ('two pieces plus full-price upgrade', [(lamp, 2), (upgrade, 1)], 9800),
]
try:
    for name, items, expected in cases:
        request('/cart/clear.js', {})
        request('/cart/add.js', {'items': [{'id': item, 'quantity': qty} for item, qty in items]})
        cart = request('/cart.js')
        assert cart['total_price'] == expected, (name, cart['total_price'], expected)
        for item in cart['items']:
            if item['variant_id'] == upgrade:
                assert item['final_price'] == 1000, 'Bulb upgrade must stay full price'
        print(json.dumps({'case': name, 'total': cart['total_price'], 'passed': True}))
    request('/cart/update.js', {'discount': 'WELCOMEHOME10'})
    cart = request('/cart.js')
    assert cart['total_price'] == 9800, 'Welcome code must not stack'
    print(json.dumps({'case': 'no stacking with welcome code', 'total': cart['total_price'], 'passed': True}))
    request('/cart/update.js', {'discount': '', 'updates': {str(lamp): 1}})
    cart = request('/cart.js')
    assert cart['total_price'] == 6500, 'Removing a piece must remove the Christmas discount'
    print(json.dumps({'case': 'quantity falls below threshold', 'total': cart['total_price'], 'passed': True}))
finally:
    try:
        request('/cart/update.js', {'discount': ''})
        request('/cart/clear.js', {})
    except Exception:
        pass
