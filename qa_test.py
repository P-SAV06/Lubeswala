import urllib.request
import urllib.error

urls_to_test = [
    'http://127.0.0.1:8000/',
    'http://127.0.0.1:8000/about/',
    'http://127.0.0.1:8000/2-wheeler-oils/',
    'http://127.0.0.1:8000/4-wheeler-oils/',
    'http://127.0.0.1:8000/heavy-vehicle-oils/',
    'http://127.0.0.1:8000/heavy-machinery-oils/',
    'http://127.0.0.1:8000/coolants-topups/',
    'http://127.0.0.1:8000/2-wheeler-oils/?price=under100',
    'http://127.0.0.1:8000/products/CAS-2W-100ML/',
    'http://127.0.0.1:8000/cart/',
    'http://127.0.0.1:8000/checkout/',
    'http://127.0.0.1:8000/accounts/login/',
    'http://127.0.0.1:8000/accounts/signup/',
]

for url in urls_to_test:
    try:
        response = urllib.request.urlopen(url)
        print(f"PASS (200): {url}")
    except urllib.error.HTTPError as e:
        print(f"FAIL ({e.code}): {url}")
        print(e.read().decode('utf-8')[:500])
    except urllib.error.URLError as e:
        print(f"ERROR: {url} - {e.reason}")
