"""Read-only CLI for a developer's trusted, public SlimWeb storefront URL."""
import ipaddress
import socket
import json
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError, URLError

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def get(url):
    addresses = socket.getaddrinfo(urlsplit(url).hostname, 443, type=socket.SOCK_STREAM)
    for entry in addresses:
        address = ipaddress.ip_address(entry[4][0])
        if not address.is_global or address.is_multicast:
            raise ValueError('Only public storefront addresses are supported.')
    with build_opener(NoRedirect).open(Request(url, headers={'User-Agent':'SlimWeb-Commerce-Discovery/1'}), timeout=12) as response:
        data = response.read(4194305)
        if len(data) > 4194304:
            raise ValueError('Response exceeds 4 MiB. Use the complete /sites/... URL.')
        return data.decode('utf-8-sig')

def site(url, origin):
    parsed = urlsplit(url)
    match = re.match(r'^/sites/([A-Za-z0-9_-]+)(?:/|$)', parsed.path)
    if match and parsed.scheme == 'https' and parsed.netloc.lower() == origin[8:]:
        return origin + '/sites/' + match[1]

class Links(HTMLParser):
    def __init__(self, url, origin):
        super().__init__()
        self.url, self.origin, self.bases = url, origin, set()

    def handle_starttag(self, tag, attrs):
        if tag not in ('a','link','form'):
            return
        link = dict(attrs).get('action' if tag == 'form' else 'href')
        if link:
            candidate = site(urljoin(self.url, link), self.origin)
            if candidate:
                self.bases.add(candidate)

def discover(url, read=get):
    p = urlsplit(url)
    if (p.scheme != 'https' or not p.hostname or p.username is not None or p.port not in (None,443)
            or not re.fullmatch(r'[a-zA-Z0-9.-]+(:443)?', p.netloc)):
        raise ValueError('Use a trusted public HTTPS storefront URL without credentials.')
    origin = 'https://' + p.netloc.lower()
    base = site(url, origin)
    if not base:
        page = origin + (p.path or '/')
        links = Links(page, origin)
        links.feed(read(page))
        if len(links.bases) != 1:
            raise ValueError('No unique store. Supply the full storefront URL containing /sites/<callback_code>.')
        base = links.bases.pop()
    api = base + '/api/commerce/v1'
    guide = read(base + '/commerce.md')
    if not any(line.strip() == 'Base URL ' + api for line in guide.splitlines()):
        raise ValueError('Unexpected guide or store origin. Verify the canonical store URL.')
    info = json.loads(read(api + '/store'))
    page = json.loads(read(api + '/products?limit=20'))
    if not (isinstance(info,dict) and info.get('name') and info.get('currency') and
            isinstance(page,dict) and isinstance(page.get('items'),list)):
        raise ValueError('Unexpected Commerce v1 response.')
    return {'store_url':base, 'api':api, 'store':info, 'first_page':page}

if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 scripts/discover.py HTTPS_STORE_URL')
    try:
        print(json.dumps(discover(sys.argv[1]), ensure_ascii=False, indent=2))
    except HTTPError as err:
        sys.exit('HTTP %s. Check the final storefront URL and SaaS availability. Respect Retry-After on 429.' % err.code)
    except (ValueError, OSError, URLError) as err:
        sys.exit(str(err))
