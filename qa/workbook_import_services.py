import re

def identity_matches(serial,value):
    serial=re.sub(r'[^a-z0-9]','',serial.casefold())
    raw=str(value).casefold();recorded=re.sub(r'[^a-z0-9]','',raw)
    if not serial:return True
    if serial.isdigit():return re.search(r'(?<!\d)'+re.escape(serial)+r'(?!\d)',raw) is not None
    return recorded in {serial,'sn'+serial,'serial'+serial}
