import json
import subprocess
import tempfile
import time
from pathlib import Path

cookie_file = tempfile.NamedTemporaryFile(prefix='osso-christmas-', delete=False).name

def request(path, data=None):
    time.sleep(1)
    command = ['curl', '--silent', '--show-error', '--fail-with-body',
               '--cookie', cookie_file, '--cookie-jar', cookie_file,
               '--user-agent', 'Mozilla/5.0', '--header', 'Accept: application/json']
    if data is not None:
        command.extend(['--header', 'Content-Type: application/json', '--data', json.dumps(data)])
    command.append('https://ossomosso.com' + path)
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    return json.loads(result.stdout)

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

    Path(cookie_file).unlink(missing_ok=True)
