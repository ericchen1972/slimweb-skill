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
            raise ValueError('Response exceeds 4 MiB. Verify the store homepage URL.')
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
    path = p.path.rstrip('/')
    if path.endswith('/commerce.md'):
        path = path[:-len('/commerce.md')]
    if any(part in ('.', '..') for part in path.split('/')) or not re.fullmatch(r'[/A-Za-z0-9_~.-]*', path):
        raise ValueError('Provide a clean public store URL.')
    base = origin + path
    try:
        guide = read(base + '/commerce.md')
    except HTTPError as error:
        error.close()
        if error.code != 404:
            raise
        guide = ''
    # Legacy deep links are hints only after the supplied URL has no guide.
    if not guide.strip() or guide.lstrip().startswith('<'):
        candidate = site(base, origin)
        if not candidate:
            page = base + '/'
            links = Links(page, origin)
            links.feed(read(page))
            if len(links.bases) == 1:
                candidate = links.bases.pop()
        if not candidate or candidate == base:
            raise ValueError('No unique Commerce guide. Verify the store homepage and API availability.')
        base = candidate
        guide = read(base + '/commerce.md')
    lines = [line.strip() for line in guide.splitlines() if line.strip()]
    declared = [line[9:].strip().rstrip('/') for line in lines if line.startswith('Base URL ')]
    if not lines or lines[0] != '# SlimWeb Commerce v1' or len(declared) != 1:
        raise ValueError('Expected one Base URL in a SlimWeb Commerce v1 guide.')
    api = declared[0]
    if not api.startswith(base + '/') or not re.fullmatch(r'[A-Za-z0-9_~-]+(?:/[A-Za-z0-9_~-]+)*', api[len(base)+1:]):
        raise ValueError('Unexpected API origin or path. Verify the canonical store URL.')
    info = json.loads(read(api + '/store'))
    if not isinstance(info, dict) or not info.get('name') or not info.get('currency'):
        raise ValueError('Unexpected store response.')
    limits = info.get('limits', {})
    size = limits.get('page', 20) if isinstance(limits, dict) else None
    if type(size) is not int or size < 1:
        raise ValueError('Invalid page limit.')
    page = json.loads(read(api + '/products?limit=' + str(min(20, size))))
    if not isinstance(page, dict) or not isinstance(page.get('items'), list):
        raise ValueError('Unexpected catalog response.')
    mode = 'popup-v1' if info.get('member_sharing') == 'popup-v1' else 'guest'
    runs = any(re.search(r'\bPOST /runs\b', line) for line in lines)
    attribution = runs and any('POST /checkouts accepts optional head_url' in line for line in lines)
    return {'store_url':base, 'api':api, 'store':info, 'member_mode':mode, 'first_page':page,
            'supports_runs':runs, 'supports_head_url':attribution}

if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 scripts/discover.py HTTPS_STORE_URL')
    try:
        print(json.dumps(discover(sys.argv[1]), ensure_ascii=False, indent=2))
    except HTTPError as err:
        sys.exit('HTTP %s. Check the final storefront URL and Commerce API availability. Respect Retry-After on 429.' % err.code)
    except (ValueError, OSError, URLError) as err:
        sys.exit(str(err))
