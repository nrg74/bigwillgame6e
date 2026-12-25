import base64
import hashlib
import json
import random
import tempfile
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Block Blast", page_icon="🧱", layout="wide")

_COMPONENT_HTML = base64.b64decode(
    (
        b"PCFkb2N0eXBlIGh0bWw+CjxodG1sPgo8aGVhZD4KPG1ldGEgY2hhcnNldD0idXRmLTgiPgo8bWV0YSBuYW1lPSJ2aWV3cG9ydCIgY29udGVudD0id2lkdGg9"
        b"ZGV2aWNlLXdpZHRoLCBpbml0aWFsLXNjYWxlPTEiPgo8c3R5bGU+Cjpyb290IHsgY29sb3Itc2NoZW1lOiBkYXJrOyB9CiogeyBib3gtc2l6aW5nOiBib3Jk"
        b"ZXItYm94OyB9Cmh0bWwsIGJvZHkgewogIG1hcmdpbjogMDsgcGFkZGluZzogMDsgYmFja2dyb3VuZDogdHJhbnNwYXJlbnQ7CiAgY29sb3I6ICNmMWY1Zjk7"
        b"IGZvbnQtZmFtaWx5OiBJbnRlciwgIlNlZ29lIFVJIiwgQXJpYWwsIHNhbnMtc2VyaWY7CiAgLXdlYmtpdC10YXAtaGlnaGxpZ2h0LWNvbG9yOiB0cmFuc3Bh"
        b"cmVudDsKfQoubGF5b3V0IHsgd2lkdGg6IDEwMCU7IG1heC13aWR0aDogNzIwcHg7IG1hcmdpbjogMCBhdXRvOyBwYWRkaW5nOiA1cHggNHB4IDEycHg7IH0K"
        b"aDIgeyBtYXJnaW46IDEwcHggMCA4cHg7IGZvbnQtc2l6ZTogMXJlbTsgbGV0dGVyLXNwYWNpbmc6IC4wM2VtOyB9Ci5waWVjZXMgeyBkaXNwbGF5OmdyaWQ7"
        b"IGdyaWQtdGVtcGxhdGUtY29sdW1uczpyZXBlYXQoMyxtaW5tYXgoMCwxZnIpKTsKICBnYXA6MTJweDsgbWFyZ2luOjhweCBhdXRvIDE0cHg7IH0KLnBpZWNl"
        b"LWNhcmQgewogIG1pbi1oZWlnaHQ6MTEycHg7IGRpc3BsYXk6ZmxleDsgZmxleC1kaXJlY3Rpb246Y29sdW1uOyBhbGlnbi1pdGVtczpjZW50ZXI7CiAganVz"
        b"dGlmeS1jb250ZW50OmNlbnRlcjsgZ2FwOjlweDsgcGFkZGluZzo5cHg7IGJvcmRlci1yYWRpdXM6MTZweDsKICBib3JkZXI6MXB4IHNvbGlkICMyYjNjNTg7"
        b"IGJhY2tncm91bmQ6bGluZWFyLWdyYWRpZW50KDE0NWRlZywjMTMxZjM0LCMwZTE3MjgpOwogIGNvbG9yOiNlMmU4ZjA7IGN1cnNvcjpncmFiOyB1c2VyLXNl"
        b"bGVjdDpub25lOyB0b3VjaC1hY3Rpb246bm9uZTsKICAtd2Via2l0LXVzZXItc2VsZWN0Om5vbmU7IC13ZWJraXQtdG91Y2gtY2FsbG91dDpub25lOwogIGJv"
        b"eC1zaGFkb3c6MCA4cHggMjJweCAjMDIwNjE3NTU7IHRyYW5zaXRpb246dHJhbnNmb3JtIC4xMnMsYm9yZGVyLWNvbG9yIC4xMnM7Cn0KLnBpZWNlLWNhcmQ6"
        b"aG92ZXIgeyBib3JkZXItY29sb3I6IzM4YmRmODsgdHJhbnNmb3JtOnRyYW5zbGF0ZVkoLTJweCk7IH0KLnBpZWNlLWNhcmQ6YWN0aXZlIHsgY3Vyc29yOmdy"
        b"YWJiaW5nOyB0cmFuc2Zvcm06c2NhbGUoLjk3KTsgfQoucGllY2UtY2FyZC5zZWxlY3RlZCB7IGJvcmRlcjoycHggc29saWQgIzM4YmRmODsgYm94LXNoYWRv"
        b"dzowIDAgMThweCAjMGVhNWU5NTU7IH0KLnBpZWNlLWNhcmQudXNlZCB7IG9wYWNpdHk6LjM4OyBjdXJzb3I6ZGVmYXVsdDsgfQoucGllY2UtbmFtZSB7IGZv"
        b"bnQtc2l6ZTouN3JlbTsgbGV0dGVyLXNwYWNpbmc6LjEzZW07IGNvbG9yOiM5NGEzYjg7IGZvbnQtd2VpZ2h0OjgwMDsgfQoucGllY2Utc2hhcGUgeyBkaXNw"
        b"bGF5OmdyaWQ7IGdhcDozcHg7IC0tbWluaS1jZWxsLXNpemU6MjBweDsgfQoubWluaS1ibG9jayB7IHdpZHRoOnZhcigtLW1pbmktY2VsbC1zaXplKTsgaGVp"
        b"Z2h0OnZhcigtLW1pbmktY2VsbC1zaXplKTsgYm9yZGVyLXJhZGl1czo1cHg7CiAgYm94LXNoYWRvdzppbnNldCAwIDJweCAwICNmZmZmZmY2NiwwIDJweCA0"
        b"cHggIzAwMDU7IH0KLm1pbmktZW1wdHkgeyB3aWR0aDp2YXIoLS1taW5pLWNlbGwtc2l6ZSk7IGhlaWdodDp2YXIoLS1taW5pLWNlbGwtc2l6ZSk7IH0KLmhl"
        b"bHAgeyB0ZXh0LWFsaWduOmNlbnRlcjsgY29sb3I6Izk0YTNiODsgZm9udC1zaXplOi44MnJlbTsgbWFyZ2luOjNweCAwIDE0cHg7IH0KLmJvYXJkLXNoZWxs"
        b"IHsKICB3aWR0aDptaW4oMTAwJSx2YXIoLS1iYi1ib2FyZC1saW1pdCw1OTBweCkpOyBtYXJnaW46MCBhdXRvOyBwYWRkaW5nOjlweDsgYm9yZGVyLXJhZGl1"
        b"czoyMXB4OwogIGJvcmRlcjoxcHggc29saWQgIzJjM2M1ODsgYmFja2dyb3VuZDpsaW5lYXItZ3JhZGllbnQoMTQ1ZGVnLCMxMjFjMzAsIzBkMTcyOSk7CiAg"
        b"Ym94LXNoYWRvdzowIDE4cHggNTBweCAjMDIwNjE3ODg7Cn0KLmJvYXJkIHsgZGlzcGxheTpncmlkOyBncmlkLXRlbXBsYXRlLWNvbHVtbnM6cmVwZWF0KDgs"
        b"bWlubWF4KDAsMWZyKSk7IGdhcDo1cHg7IH0KLmNlbGwgewogIGFwcGVhcmFuY2U6bm9uZTsgYm9yZGVyOjFweCBzb2xpZCAjMjUzNDRjOyBib3JkZXItcmFk"
        b"aXVzOjlweDsKICBwb3NpdGlvbjpyZWxhdGl2ZTsgZGlzcGxheTpmbGV4OyBhbGlnbi1pdGVtczpjZW50ZXI7IGp1c3RpZnktY29udGVudDpjZW50ZXI7CiAg"
        b"d2lkdGg6MTAwJTsgYXNwZWN0LXJhdGlvOjE7IHBhZGRpbmc6MDsgYmFja2dyb3VuZDojMWEyNjNiOyBjb2xvcjojZGJlYWZlOwogIGN1cnNvcjpwb2ludGVy"
        b"OyB0b3VjaC1hY3Rpb246bm9uZTsgdXNlci1zZWxlY3Q6bm9uZTsgLXdlYmtpdC11c2VyLXNlbGVjdDpub25lOwogIC13ZWJraXQtdG91Y2gtY2FsbG91dDpu"
        b"b25lOyB0cmFuc2l0aW9uOnRyYW5zZm9ybSAuMTJzLAogIGJvcmRlci1jb2xvciAuMTJzLGZpbHRlciAuMTJzOyBvdmVyZmxvdzp2aXNpYmxlOwp9Ci5jZWxs"
        b"OmhvdmVyIHsgdHJhbnNmb3JtOnNjYWxlKDEuMDQ1KTsgYm9yZGVyLWNvbG9yOiM3ZGQzZmM7IGZpbHRlcjpicmlnaHRuZXNzKDEuMTIpOyB6LWluZGV4OjI7"
        b"IH0KLmNlbGwuZW1wdHk6OmFmdGVyIHsgY29udGVudDoiIjsgd2lkdGg6N3B4OyBoZWlnaHQ6N3B4OyBib3JkZXItcmFkaXVzOjUwJTsgYmFja2dyb3VuZDoj"
        b"MjYzNjUwOyB9Ci5jZWxsLnpvbmUgeyBvdXRsaW5lOjFweCBkYXNoZWQgI2EzZTYzNTsgb3V0bGluZS1vZmZzZXQ6LTNweDsgfQouY2VsbC5wcmV2aWV3LWdv"
        b"b2Q6OmFmdGVyLAouY2VsbC5wcmV2aWV3LWJhZDo6YWZ0ZXIgewogIGNvbnRlbnQ6IiI7IHBvc2l0aW9uOmFic29sdXRlOyB6LWluZGV4OjQ7IGluc2V0OjFw"
        b"eDsgYm9yZGVyLXJhZGl1czo4cHg7CiAgd2lkdGg6YXV0bzsgaGVpZ2h0OmF1dG87IGRpc3BsYXk6YmxvY2s7CiAgcG9pbnRlci1ldmVudHM6bm9uZTsgb3Bh"
        b"Y2l0eTouNTg7IGJvcmRlcjoxcHggc29saWQgI2ZmZmZmZmE4OwogIGJveC1zaGFkb3c6aW5zZXQgMCAycHggMCAjZmZmZmZmYjAsaW5zZXQgMCAtNHB4IDAg"
        b"IzA3MTAxYjU1LAogICAgICAgICAgICAgMCAzcHggN3B4ICMwMjA2MTc1NTsKfQouY2VsbC5wcmV2aWV3LWdvb2Q6OmFmdGVyIHsgYmFja2dyb3VuZDp2YXIo"
        b"LS1wcmV2aWV3LWNvbG9yKTsgfQouY2VsbC5wcmV2aWV3LWJhZDo6YWZ0ZXIgeyBiYWNrZ3JvdW5kOiNlZjQ0NDQ7IGJvcmRlci1jb2xvcjojZmVjYWNhOyB9"
        b"Ci5kcmFnLWdob3N0IHsKICBwb3NpdGlvbjpmaXhlZDsgei1pbmRleDo5OTk5OTk7IHBvaW50ZXItZXZlbnRzOm5vbmU7IGRpc3BsYXk6Z3JpZDsgZ2FwOjRw"
        b"eDsKICBvcGFjaXR5Oi45MjsgdHJhbnNmb3JtOnRyYW5zbGF0ZSgtNTAlLC01MCUpOyBmaWx0ZXI6ZHJvcC1zaGFkb3coMCAxMnB4IDE4cHggIzAyMDYxN2Fh"
        b"KTsKfQouZ2hvc3QtYmxvY2sgewogIHdpZHRoOjI4cHg7IGhlaWdodDoyOHB4OyBib3JkZXItcmFkaXVzOjdweDsgYm9yZGVyOjFweCBzb2xpZCAjZmZmZmZm"
        b"ODA7CiAgYm94LXNoYWRvdzppbnNldCAwIDJweCAwICNmZmZmZmY4OCxpbnNldCAwIC00cHggMCAjMDcxMDFiNGQsMCAzcHggNXB4ICMwMjA2MTc2NjsKfQou"
        b"Z2hvc3QtZW1wdHkgeyB3aWR0aDoyOHB4OyBoZWlnaHQ6MjhweDsgfQouYmxvY2sgewogIHBvc2l0aW9uOmFic29sdXRlOyBpbnNldDoxcHg7IGJvcmRlci1y"
        b"YWRpdXM6OHB4OyBiYWNrZ3JvdW5kOnZhcigtLWJsb2NrKTsKICBib3JkZXI6MXB4IHNvbGlkICNmZmZmZmYzODsKICBib3gtc2hhZG93Omluc2V0IDAgMnB4"
        b"IDAgI2ZmZmZmZjU1LGluc2V0IDAgLTRweCAwICMwNzEwMWI0NCwwIDNweCA3cHggIzAyMDYxNzY2OwogIGFuaW1hdGlvbjpwbGFjZSAuMTZzIGVhc2Utb3V0"
        b"Owp9CkBrZXlmcmFtZXMgcGxhY2UgewogIGZyb20geyB0cmFuc2Zvcm06c2NhbGUoLjc2KTsgZmlsdGVyOmJyaWdodG5lc3MoMS41KTsgfQogIHRvIHsgdHJh"
        b"bnNmb3JtOnNjYWxlKDEpOyBmaWx0ZXI6YnJpZ2h0bmVzcygxKTsgfQp9Ci5nZW0gewogIHBvc2l0aW9uOmFic29sdXRlOyByaWdodDoycHg7IHRvcDotNHB4"
        b"OyB6LWluZGV4OjM7IGNvbG9yOiNmZGUwNDc7CiAgZm9udC1zaXplOmNsYW1wKC42NXJlbSwydncsLjlyZW0pOyBsaW5lLWhlaWdodDoxOwogIHRleHQtc2hh"
        b"ZG93OjAgMXB4IDVweCAjZmFjYzE1Owp9Ci5icmVhay1mcmFnbWVudCB7CiAgcG9zaXRpb246YWJzb2x1dGU7IGluc2V0OjFweDsgei1pbmRleDo0OyBib3Jk"
        b"ZXItcmFkaXVzOjhweDsKICBiYWNrZ3JvdW5kOnZhcigtLWJsb2NrKTsgYm94LXNoYWRvdzppbnNldCAwIDJweCAwICNmZmZmZmY2NjsKICBhbmltYXRpb246"
        b"c2hhdHRlciAuNDhzIGVhc2Utb3V0IGZvcndhcmRzOyBwb2ludGVyLWV2ZW50czpub25lOwp9CkBrZXlmcmFtZXMgc2hhdHRlciB7CiAgMCUgeyBvcGFjaXR5"
        b"OjE7IHRyYW5zZm9ybTpzY2FsZSgxKSByb3RhdGUoMCk7IH0KICAzMCUgeyBvcGFjaXR5OjE7IHRyYW5zZm9ybTpzY2FsZSgxLjA4KSByb3RhdGUoLTNkZWcp"
        b"OyB9CiAgMTAwJSB7IG9wYWNpdHk6MDsgdHJhbnNmb3JtOnNjYWxlKC4xNikgcm90YXRlKDE4ZGVnKTsgfQp9Ci5zcGFyayB7CiAgcG9zaXRpb246YWJzb2x1"
        b"dGU7IHotaW5kZXg6NTsgd2lkdGg6N3B4OyBoZWlnaHQ6N3B4OyBib3JkZXItcmFkaXVzOjUwJTsKICBiYWNrZ3JvdW5kOiNlMGYyZmU7IHBvaW50ZXItZXZl"
        b"bnRzOm5vbmU7IGFuaW1hdGlvbjpzcGFyayAuNDhzIGVhc2Utb3V0IGZvcndhcmRzOwp9Ci5zcGFyay5hIHsgbGVmdDoxOCU7IHRvcDoyMCU7IC0tZHg6LTE1"
        b"cHg7IC0tZHk6LTE2cHg7IH0KLnNwYXJrLmIgeyByaWdodDoxNSU7IHRvcDoyNSU7IC0tZHg6MTdweDsgLS1keTotMTRweDsgYmFja2dyb3VuZDojZmFjYzE1"
        b"OyB9Ci5zcGFyay5jIHsgbGVmdDo1NSU7IGJvdHRvbToxMiU7IC0tZHg6OHB4OyAtLWR5OjE4cHg7IGJhY2tncm91bmQ6I2Y0NzJiNjsgfQpAbWVkaWEgKG1h"
        b"eC13aWR0aDogODIwcHgpIHsKICAubGF5b3V0IHsgcGFkZGluZzozcHggMnB4IDhweDsgfQogIGgyIHsgbWFyZ2luOjNweCAwIDRweDsgZm9udC1zaXplOi44"
        b"NnJlbTsgfQogIC5waWVjZXMgeyBnYXA6NnB4OyBtYXJnaW46M3B4IGF1dG8gNnB4OyB9CiAgLnBpZWNlLWNhcmQgeyBtaW4taGVpZ2h0OjcycHg7IGdhcDo0"
        b"cHg7IHBhZGRpbmc6NXB4OyBib3JkZXItcmFkaXVzOjEycHg7IH0KICAucGllY2UtbmFtZSB7IGZvbnQtc2l6ZTouNTlyZW07IH0KICAuaGVscCB7IGZvbnQt"
        b"c2l6ZTouNjhyZW07IG1hcmdpbjoxcHggMCA1cHg7IH0KICAuYm9hcmQtc2hlbGwgeyBwYWRkaW5nOmNsYW1wKDVweCwxLjh2dyw5cHgpOyBib3JkZXItcmFk"
        b"aXVzOmNsYW1wKDEzcHgsMy41dncsMjFweCk7IH0KICAuYm9hcmQgeyBnYXA6Y2xhbXAoMnB4LDEuMXZ3LDVweCk7IH0KICAuY2VsbCB7IGJvcmRlci1yYWRp"
        b"dXM6Y2xhbXAoNXB4LDJ2dyw5cHgpOyB9CiAgLmNlbGw6aG92ZXIgeyB0cmFuc2Zvcm06bm9uZTsgZmlsdGVyOm5vbmU7IH0KfQpAbWVkaWEgKG1heC13aWR0"
        b"aDogMzgwcHgpIHsKICAucGllY2VzIHsgZ2FwOjVweDsgfQogIC5waWVjZS1jYXJkIHsgbWluLWhlaWdodDo2NnB4OyBwYWRkaW5nOjRweDsgZ2FwOjNweDsg"
        b"fQogIC5waWVjZS1zaGFwZSB7IC0tbWluaS1jZWxsLXNpemU6MTZweDsgZ2FwOjJweDsgfQogIC5waWVjZS1uYW1lIHsgZm9udC1zaXplOi41NnJlbTsgbGV0"
        b"dGVyLXNwYWNpbmc6LjA5ZW07IH0KICAuYm9hcmQtc2hlbGwgeyBwYWRkaW5nOjRweDsgfQogIC5ib2FyZCB7IGdhcDoycHg7IH0KfQpAbWVkaWEgKG1pbi13"
        b"aWR0aDogOTAwcHgpIHsKICAubGF5b3V0IHsgbWF4LXdpZHRoOjc4MHB4OyB9CiAgLmJvYXJkLXNoZWxsIHsgd2lkdGg6bWluKDEwMCUsdmFyKC0tYmItYm9h"
        b"cmQtbGltaXQsNjIwcHgpKTsgfQp9Ci5zaG9ydC1sYXlvdXQgLmxheW91dCB7CiAgbWF4LXdpZHRoOjEwMCU7IHBhZGRpbmc6MnB4OyBkaXNwbGF5OmdyaWQ7"
        b"CiAgZ3JpZC10ZW1wbGF0ZS1jb2x1bW5zOm1pbm1heCgwLDFmcikgbWlubWF4KDAsMS4yNWZyKTsKICBnYXA6NnB4OyBhbGlnbi1pdGVtczpjZW50ZXI7Cn0K"
        b"LnNob3J0LWxheW91dCBoMiwuc2hvcnQtbGF5b3V0IC5oZWxwIHsgZGlzcGxheTpub25lOyB9Ci5zaG9ydC1sYXlvdXQgLnBpZWNlcyB7CiAgZ3JpZC1jb2x1"
        b"bW46MTsgZ3JpZC1yb3c6MTsgbWFyZ2luOjA7IGdhcDo0cHg7CiAgZ3JpZC10ZW1wbGF0ZS1jb2x1bW5zOnJlcGVhdCgzLG1pbm1heCgwLDFmcikpOwp9Ci5z"
        b"aG9ydC1sYXlvdXQgLnBpZWNlLWNhcmQgeyBtaW4taGVpZ2h0OjU4cHg7IGdhcDozcHg7IHBhZGRpbmc6M3B4OyB9Ci5zaG9ydC1sYXlvdXQgLnBpZWNlLW5h"
        b"bWUgeyBmb250LXNpemU6LjQ4cmVtOyBsZXR0ZXItc3BhY2luZzouMDVlbTsgfQouc2hvcnQtbGF5b3V0IC5waWVjZS1zaGFwZSB7IC0tbWluaS1jZWxsLXNp"
        b"emU6MTJweDsgZ2FwOjFweDsgfQouc2hvcnQtbGF5b3V0IC5ib2FyZC1zaGVsbCB7IGdyaWQtY29sdW1uOjI7IGdyaWQtcm93OjE7IG1hcmdpbjowOyBwYWRk"
        b"aW5nOjRweDsgfQouZ29sZC10aGVtZSBib2R5LC5nb2xkLXRoZW1lIGgyIHsgY29sb3I6I2ZmZjBiMzsgfQouZ29sZC10aGVtZSAucGllY2UtY2FyZCB7CiAg"
        b"Ym9yZGVyLWNvbG9yOiM4YjY4MWQ7IGJhY2tncm91bmQ6bGluZWFyLWdyYWRpZW50KDE0NWRlZywjM2IyYzBiLCMyMTE4MDYpOwp9Ci5nb2xkLXRoZW1lIC5w"
        b"aWVjZS1jYXJkLnNlbGVjdGVkIHsgYm9yZGVyLWNvbG9yOiNmYWNjMTU7IGJveC1zaGFkb3c6MCAwIDE4cHggI2VhYjMwODU1OyB9Ci5nb2xkLXRoZW1lIC5w"
        b"aWVjZS1uYW1lLC5nb2xkLXRoZW1lIC5oZWxwIHsgY29sb3I6I2Q3YmQ3NDsgfQouZ29sZC10aGVtZSAuYm9hcmQtc2hlbGwgewogIGJvcmRlci1jb2xvcjoj"
        b"OWM3NDFlOyBiYWNrZ3JvdW5kOmxpbmVhci1ncmFkaWVudCgxNDVkZWcsIzMwMjQwYiwjMWQxNjA3KTsKICBib3gtc2hhZG93OjAgMThweCA1MHB4ICMwMDA5"
        b"LDAgMCAyMnB4ICNkNmE3MzUyMjsKfQouZ29sZC10aGVtZSAuY2VsbCB7IGJhY2tncm91bmQ6IzMwMjUwZDsgYm9yZGVyLWNvbG9yOiM3MTU1MTU7IH0KLmdv"
        b"bGQtdGhlbWUgLmNlbGwuem9uZSB7IG91dGxpbmUtY29sb3I6I2ZhY2MxNTsgfQpAa2V5ZnJhbWVzIHNwYXJrIHsKICAwJSB7IG9wYWNpdHk6MTsgdHJhbnNm"
        b"b3JtOnRyYW5zbGF0ZSgwLDApIHNjYWxlKDEpOyB9CiAgMTAwJSB7IG9wYWNpdHk6MDsgdHJhbnNmb3JtOnRyYW5zbGF0ZSh2YXIoLS1keCksdmFyKC0tZHkp"
        b"KSBzY2FsZSguMSk7IH0KfQo8L3N0eWxlPgo8L2hlYWQ+Cjxib2R5Pgo8ZGl2IGNsYXNzPSJsYXlvdXQiPgogIDxoMj5Zb3VyIHBpZWNlczwvaDI+CiAgPGRp"
        b"diBpZD0icGllY2VzIiBjbGFzcz0icGllY2VzIj48L2Rpdj4KICA8ZGl2IGNsYXNzPSJoZWxwIj5DbGljayBhIHBpZWNlLCB0aGVuIGNsaWNrIGEgc3F1YXJl"
        b"IOKAlCBvciBkcmFnIGEgcGllY2Ugb250byB0aGUgYm9hcmQuPC9kaXY+CiAgPGRpdiBjbGFzcz0iYm9hcmQtc2hlbGwiPjxkaXYgaWQ9ImJvYXJkIiBjbGFz"
        b"cz0iYm9hcmQiPjwvZGl2PjwvZGl2Pgo8L2Rpdj4KPHNjcmlwdD4KKCgpID0+IHsKICBjb25zdCByb290UGllY2VzID0gZG9jdW1lbnQuZ2V0RWxlbWVudEJ5"
        b"SWQoInBpZWNlcyIpOwogIGNvbnN0IHJvb3RCb2FyZCA9IGRvY3VtZW50LmdldEVsZW1lbnRCeUlkKCJib2FyZCIpOwogIGNvbnN0IGxheW91dCA9IGRvY3Vt"
        b"ZW50LnF1ZXJ5U2VsZWN0b3IoIi5sYXlvdXQiKTsKICBsZXQgcmVuZGVyQXJncyA9IHt9OwogIGxldCBwcmV2aWV3Q2VsbHMgPSBbXTsKICBsZXQgZHJhZ1N0"
        b"YXRlID0gbnVsbDsKICBsZXQgZHJhZ0dob3N0ID0gbnVsbDsKICBsZXQgcGVuZGluZ1Njcm9sbFkgPSBudWxsOwogIGxldCBsYXN0RnJhbWVIZWlnaHQgPSAw"
        b"OwoKICBmdW5jdGlvbiBjbGVhclByZXZpZXcoKSB7CiAgICBmb3IgKGNvbnN0IGNlbGwgb2YgcHJldmlld0NlbGxzKSB7CiAgICAgIGNlbGwuY2xhc3NMaXN0"
        b"LnJlbW92ZSgicHJldmlldy1nb29kIiwgInByZXZpZXctYmFkIik7CiAgICAgIGNlbGwuc3R5bGUucmVtb3ZlUHJvcGVydHkoIi0tcHJldmlldy1jb2xvciIp"
        b"OwogICAgfQogICAgcHJldmlld0NlbGxzID0gW107CiAgfQoKICBmdW5jdGlvbiBwaWVjZUFuY2hvcihzaGFwZSkgewogICAgY29uc3QgY3ggPSBzaGFwZS5y"
        b"ZWR1Y2UoKHN1bSwgY2VsbCkgPT4gc3VtICsgY2VsbFswXSwgMCkgLyBzaGFwZS5sZW5ndGg7CiAgICBjb25zdCBjeSA9IHNoYXBlLnJlZHVjZSgoc3VtLCBj"
        b"ZWxsKSA9PiBzdW0gKyBjZWxsWzFdLCAwKSAvIHNoYXBlLmxlbmd0aDsKICAgIHJldHVybiBzaGFwZS5yZWR1Y2UoKGJlc3QsIGNlbGwpID0+IHsKICAgICAg"
        b"Y29uc3QgZCA9IChjZWxsWzBdIC0gY3gpICoqIDIgKyAoY2VsbFsxXSAtIGN5KSAqKiAyOwogICAgICBjb25zdCBiZCA9IChiZXN0WzBdIC0gY3gpICoqIDIg"
        b"KyAoYmVzdFsxXSAtIGN5KSAqKiAyOwogICAgICByZXR1cm4gZCA8IGJkIHx8IChkID09PSBiZCAmJiAoY2VsbFsxXSA8IGJlc3RbMV0gfHwKICAgICAgICAo"
        b"Y2VsbFsxXSA9PT0gYmVzdFsxXSAmJiBjZWxsWzBdIDwgYmVzdFswXSkpKSA/IGNlbGwgOiBiZXN0OwogICAgfSk7CiAgfQoKICBmdW5jdGlvbiBwaWVjZU9y"
        b"aWdpbih0YXJnZXRSb3csIHRhcmdldENvbCwgc2hhcGUpIHsKICAgIGNvbnN0IFthbmNob3JYLCBhbmNob3JZXSA9IHBpZWNlQW5jaG9yKHNoYXBlKTsKICAg"
        b"IHJldHVybiBbdGFyZ2V0Um93IC0gYW5jaG9yWSwgdGFyZ2V0Q29sIC0gYW5jaG9yWF07CiAgfQoKICBmdW5jdGlvbiBzaG93UHJldmlldyh0YXJnZXRSb3cs"
        b"IHRhcmdldENvbCwgcGllY2VJbmRleCkgewogICAgY2xlYXJQcmV2aWV3KCk7CiAgICBjb25zdCBwaWVjZSA9IChyZW5kZXJBcmdzLnBpZWNlcyB8fCBbXSlb"
        b"cGllY2VJbmRleF07CiAgICBpZiAoIXBpZWNlIHx8ICFwaWVjZS5zaGFwZSB8fCAhcGllY2Uuc2hhcGUubGVuZ3RoKSByZXR1cm47CiAgICBjb25zdCBbcm93"
        b"LCBjb2xdID0gcGllY2VPcmlnaW4odGFyZ2V0Um93LCB0YXJnZXRDb2wsIHBpZWNlLnNoYXBlKTsKICAgIGNvbnN0IGJvYXJkID0gcmVuZGVyQXJncy5ib2Fy"
        b"ZCB8fCBbXTsKICAgIGNvbnN0IHNoYXBlID0gcGllY2Uuc2hhcGU7CiAgICBjb25zdCB2YWxpZCA9IHNoYXBlLmV2ZXJ5KChbZHgsIGR5XSkgPT4gewogICAg"
        b"ICBjb25zdCByID0gcm93ICsgZHk7CiAgICAgIGNvbnN0IGMgPSBjb2wgKyBkeDsKICAgICAgcmV0dXJuIHIgPj0gMCAmJiByIDwgOCAmJiBjID49IDAgJiYg"
        b"YyA8IDggJiYKICAgICAgICAgICAgIGJvYXJkW3JdICYmIGJvYXJkW3JdW2NdID09PSBudWxsOwogICAgfSk7CgogICAgZm9yIChjb25zdCBbZHgsIGR5XSBv"
        b"ZiBzaGFwZSkgewogICAgICBjb25zdCByID0gcm93ICsgZHk7CiAgICAgIGNvbnN0IGMgPSBjb2wgKyBkeDsKICAgICAgaWYgKHIgPCAwIHx8IHIgPj0gOCB8"
        b"fCBjIDwgMCB8fCBjID49IDgpIGNvbnRpbnVlOwogICAgICBjb25zdCBjZWxsID0gcm9vdEJvYXJkLnF1ZXJ5U2VsZWN0b3IoCiAgICAgICAgJ1tkYXRhLXJv"
        b"dz0iJyArIHIgKyAnIl1bZGF0YS1jb2w9IicgKyBjICsgJyJdJwogICAgICApOwogICAgICBpZiAoIWNlbGwpIGNvbnRpbnVlOwogICAgICBjZWxsLmNsYXNz"
        b"TGlzdC5hZGQodmFsaWQgPyAicHJldmlldy1nb29kIiA6ICJwcmV2aWV3LWJhZCIpOwogICAgICBjZWxsLnN0eWxlLnNldFByb3BlcnR5KCItLXByZXZpZXct"
        b"Y29sb3IiLCBwaWVjZS5jb2xvcik7CiAgICAgIHByZXZpZXdDZWxscy5wdXNoKGNlbGwpOwogICAgfQogIH0KCiAgZnVuY3Rpb24gcmVhZFBhZ2VTY3JvbGwo"
        b"KSB7CiAgICB0cnkgewogICAgICBjb25zdCBwYWdlID0gd2luZG93LnBhcmVudDsKICAgICAgcmV0dXJuIE1hdGgubWF4KDAsIHBhZ2Uuc2Nyb2xsWSB8fCBw"
        b"YWdlLmRvY3VtZW50LmRvY3VtZW50RWxlbWVudC5zY3JvbGxUb3AgfHwgMCk7CiAgICB9IGNhdGNoIChfKSB7CiAgICAgIHJldHVybiBudWxsOwogICAgfQog"
        b"IH0KCiAgZnVuY3Rpb24gcmVtZW1iZXJQYWdlU2Nyb2xsKCkgewogICAgcGVuZGluZ1Njcm9sbFkgPSByZWFkUGFnZVNjcm9sbCgpOwogICAgaWYgKHBlbmRp"
        b"bmdTY3JvbGxZICE9PSBudWxsKSB7CiAgICAgIHRyeSB7IHNlc3Npb25TdG9yYWdlLnNldEl0ZW0oImJiLXBhZ2Utc2Nyb2xsLXkiLCBTdHJpbmcocGVuZGlu"
        b"Z1Njcm9sbFkpKTsgfQogICAgICBjYXRjaCAoXykge30KICAgIH0KICB9CgogIGZ1bmN0aW9uIHJlc3RvcmVQYWdlU2Nyb2xsKCkgewogICAgbGV0IHkgPSBw"
        b"ZW5kaW5nU2Nyb2xsWTsKICAgIGlmICh5ID09PSBudWxsKSB7CiAgICAgIHRyeSB7CiAgICAgICAgY29uc3Qgc3RvcmVkID0gc2Vzc2lvblN0b3JhZ2UuZ2V0"
        b"SXRlbSgiYmItcGFnZS1zY3JvbGwteSIpOwogICAgICAgIGlmIChzdG9yZWQgIT09IG51bGwpIHkgPSBOdW1iZXIoc3RvcmVkKTsKICAgICAgICBzZXNzaW9u"
        b"U3RvcmFnZS5yZW1vdmVJdGVtKCJiYi1wYWdlLXNjcm9sbC15Iik7CiAgICAgIH0gY2F0Y2ggKF8pIHt9CiAgICB9IGVsc2UgewogICAgICB0cnkgeyBzZXNz"
        b"aW9uU3RvcmFnZS5yZW1vdmVJdGVtKCJiYi1wYWdlLXNjcm9sbC15Iik7IH0gY2F0Y2ggKF8pIHt9CiAgICB9CiAgICBwZW5kaW5nU2Nyb2xsWSA9IG51bGw7"
        b"CiAgICBpZiAoIU51bWJlci5pc0Zpbml0ZSh5KSkgcmV0dXJuOwogICAgY29uc3QgcmVzdG9yZSA9ICgpID0+IHsKICAgICAgdHJ5IHsgd2luZG93LnBhcmVu"
        b"dC5zY3JvbGxUbygwLCB5KTsgfSBjYXRjaCAoXykge30KICAgIH07CiAgICByZXF1ZXN0QW5pbWF0aW9uRnJhbWUoKCkgPT4gcmVxdWVzdEFuaW1hdGlvbkZy"
        b"YW1lKHJlc3RvcmUpKTsKICAgIHdpbmRvdy5zZXRUaW1lb3V0KHJlc3RvcmUsIDYwKTsKICB9CgogIGZ1bmN0aW9uIHNlbmQoYWN0aW9uKSB7CiAgICByZW1l"
        b"bWJlclBhZ2VTY3JvbGwoKTsKICAgIGFjdGlvbi5pZCA9IERhdGUubm93KCkudG9TdHJpbmcoMzYpICsgTWF0aC5yYW5kb20oKS50b1N0cmluZygzNikuc2xp"
        b"Y2UoMik7CiAgICB3aW5kb3cucGFyZW50LnBvc3RNZXNzYWdlKHsKICAgICAgaXNTdHJlYW1saXRNZXNzYWdlOiB0cnVlLAogICAgICB0eXBlOiAic3RyZWFt"
        b"bGl0OnNldENvbXBvbmVudFZhbHVlIiwKICAgICAgdmFsdWU6IGFjdGlvbgogICAgfSwgIioiKTsKICB9CgogIGZ1bmN0aW9uIGJvYXJkQ2VsbEF0KHgsIHkp"
        b"IHsKICAgIGNvbnN0IGVsZW1lbnQgPSBkb2N1bWVudC5lbGVtZW50RnJvbVBvaW50KHgsIHkpOwogICAgY29uc3QgY2VsbCA9IGVsZW1lbnQgJiYgZWxlbWVu"
        b"dC5jbG9zZXN0ID8gZWxlbWVudC5jbG9zZXN0KCIuY2VsbCIpIDogbnVsbDsKICAgIGlmICghY2VsbCB8fCAhcm9vdEJvYXJkLmNvbnRhaW5zKGNlbGwpKSBy"
        b"ZXR1cm4gbnVsbDsKICAgIHJldHVybiB7cm93Ok51bWJlcihjZWxsLmRhdGFzZXQucm93KSwgY29sOk51bWJlcihjZWxsLmRhdGFzZXQuY29sKX07CiAgfQoK"
        b"ICBmdW5jdGlvbiByZW1vdmVHaG9zdCgpIHsKICAgIGlmIChkcmFnR2hvc3QpIGRyYWdHaG9zdC5yZW1vdmUoKTsKICAgIGRyYWdHaG9zdCA9IG51bGw7CiAg"
        b"fQoKICBmdW5jdGlvbiBtYWtlR2hvc3QocGllY2UsIHgsIHkpIHsKICAgIHJlbW92ZUdob3N0KCk7CiAgICBjb25zdCBzaGFwZSA9IHBpZWNlLnNoYXBlOwog"
        b"ICAgY29uc3Qgd2lkdGggPSBNYXRoLm1heCguLi5zaGFwZS5tYXAoY2VsbCA9PiBjZWxsWzBdKSkgKyAxOwogICAgY29uc3QgaGVpZ2h0ID0gTWF0aC5tYXgo"
        b"Li4uc2hhcGUubWFwKGNlbGwgPT4gY2VsbFsxXSkpICsgMTsKICAgIGNvbnN0IGZpbGxlZCA9IG5ldyBTZXQoc2hhcGUubWFwKGNlbGwgPT4gY2VsbFswXSAr"
        b"ICIsIiArIGNlbGxbMV0pKTsKICAgIGNvbnN0IGdob3N0ID0gZG9jdW1lbnQuY3JlYXRlRWxlbWVudCgiZGl2Iik7CiAgICBnaG9zdC5jbGFzc05hbWUgPSAi"
        b"ZHJhZy1naG9zdCI7CiAgICBnaG9zdC5zdHlsZS5ncmlkVGVtcGxhdGVDb2x1bW5zID0gInJlcGVhdCgiICsgd2lkdGggKyAiLDI4cHgpIjsKICAgIGdob3N0"
        b"LnN0eWxlLnRyYW5zZm9ybSA9ICJub25lIjsKICAgIGZvciAobGV0IHJvdyA9IDA7IHJvdyA8IGhlaWdodDsgcm93KyspIHsKICAgICAgZm9yIChsZXQgY29s"
        b"ID0gMDsgY29sIDwgd2lkdGg7IGNvbCsrKSB7CiAgICAgICAgY29uc3QgdGlsZSA9IGRvY3VtZW50LmNyZWF0ZUVsZW1lbnQoInNwYW4iKTsKICAgICAgICBp"
        b"ZiAoZmlsbGVkLmhhcyhjb2wgKyAiLCIgKyByb3cpKSB7CiAgICAgICAgICB0aWxlLmNsYXNzTmFtZSA9ICJnaG9zdC1ibG9jayI7CiAgICAgICAgICB0aWxl"
        b"LnN0eWxlLmJhY2tncm91bmQgPSBwaWVjZS5jb2xvcjsKICAgICAgICB9IGVsc2UgewogICAgICAgICAgdGlsZS5jbGFzc05hbWUgPSAiZ2hvc3QtZW1wdHki"
        b"OwogICAgICAgIH0KICAgICAgICBnaG9zdC5hcHBlbmRDaGlsZCh0aWxlKTsKICAgICAgfQogICAgfQogICAgZG9jdW1lbnQuYm9keS5hcHBlbmRDaGlsZChn"
        b"aG9zdCk7CiAgICBkcmFnR2hvc3QgPSBnaG9zdDsKICAgIHBvc2l0aW9uR2hvc3QoeCwgeSk7CiAgfQoKICBmdW5jdGlvbiBwb3NpdGlvbkdob3N0KHgsIHkp"
        b"IHsKICAgIGlmICghZHJhZ0dob3N0IHx8ICFkcmFnU3RhdGUpIHJldHVybjsKICAgIGNvbnN0IHBpZWNlID0gKHJlbmRlckFyZ3MucGllY2VzIHx8IFtdKVtk"
        b"cmFnU3RhdGUuaW5kZXhdOwogICAgaWYgKCFwaWVjZSkgcmV0dXJuOwogICAgY29uc3QgW2FuY2hvclgsIGFuY2hvclldID0gcGllY2VBbmNob3IocGllY2Uu"
        b"c2hhcGUpOwogICAgZHJhZ0dob3N0LnN0eWxlLmxlZnQgPSAoeCAtIGFuY2hvclggKiAzMiAtIDE0KSArICJweCI7CiAgICBkcmFnR2hvc3Quc3R5bGUudG9w"
        b"ID0gKHkgLSBhbmNob3JZICogMzIgLSAxNCkgKyAicHgiOwogIH0KCiAgZnVuY3Rpb24gbW92ZUdob3N0KHgsIHkpIHsKICAgIHBvc2l0aW9uR2hvc3QoeCwg"
        b"eSk7CiAgICBjb25zdCB0YXJnZXQgPSBib2FyZENlbGxBdCh4LCB5KTsKICAgIGlmICh0YXJnZXQgJiYgZHJhZ1N0YXRlKSBzaG93UHJldmlldyh0YXJnZXQu"
        b"cm93LCB0YXJnZXQuY29sLCBkcmFnU3RhdGUuaW5kZXgpOwogICAgZWxzZSBjbGVhclByZXZpZXcoKTsKICB9CgogIGZ1bmN0aW9uIGNsZWFyRHJhZygpIHsK"
        b"ICAgIGRyYWdTdGF0ZSA9IG51bGw7CiAgICByZW1vdmVHaG9zdCgpOwogICAgY2xlYXJQcmV2aWV3KCk7CiAgfQoKICBmdW5jdGlvbiBtYWtlUGllY2UocGll"
        b"Y2UsIGluZGV4LCBzZWxlY3RlZCkgewogICAgY29uc3QgY2FyZCA9IGRvY3VtZW50LmNyZWF0ZUVsZW1lbnQoImRpdiIpOwogICAgY2FyZC5jbGFzc05hbWUg"
        b"PSAicGllY2UtY2FyZCIgKyAoc2VsZWN0ZWQgPT09IGluZGV4ID8gIiBzZWxlY3RlZCIgOiAiIik7CiAgICBjYXJkLnNldEF0dHJpYnV0ZSgicm9sZSIsICJi"
        b"dXR0b24iKTsKICAgIGNhcmQuc2V0QXR0cmlidXRlKCJ0YWJpbmRleCIsICIwIik7CiAgICBjYXJkLnNldEF0dHJpYnV0ZSgiYXJpYS1sYWJlbCIsICJTZWxl"
        b"Y3QgcGllY2UgIiArIChpbmRleCArIDEpICsgIiBvciBkcmFnIGl0IG9udG8gdGhlIGJvYXJkIik7CiAgICBjYXJkLmRyYWdnYWJsZSA9IGZhbHNlOwoKICAg"
        b"IGNhcmQuYWRkRXZlbnRMaXN0ZW5lcigicG9pbnRlcmRvd24iLCBldmVudCA9PiB7CiAgICAgIGlmICghZXZlbnQuaXNQcmltYXJ5IHx8IChldmVudC5wb2lu"
        b"dGVyVHlwZSA9PT0gIm1vdXNlIiAmJiBldmVudC5idXR0b24gIT09IDApKSByZXR1cm47CiAgICAgIGRyYWdTdGF0ZSA9IHsKICAgICAgICBpZDpldmVudC5w"
        b"b2ludGVySWQsIGluZGV4OmluZGV4LCBjYXJkOmNhcmQsCiAgICAgICAgc3RhcnRYOmV2ZW50LmNsaWVudFgsIHN0YXJ0WTpldmVudC5jbGllbnRZLCBkcmFn"
        b"Z2luZzpmYWxzZQogICAgICB9OwogICAgICB0cnkgeyBjYXJkLnNldFBvaW50ZXJDYXB0dXJlKGV2ZW50LnBvaW50ZXJJZCk7IH0gY2F0Y2ggKF8pIHt9CiAg"
        b"ICB9KTsKICAgIGNhcmQuYWRkRXZlbnRMaXN0ZW5lcigicG9pbnRlcm1vdmUiLCBldmVudCA9PiB7CiAgICAgIGlmICghZHJhZ1N0YXRlIHx8IGRyYWdTdGF0"
        b"ZS5pZCAhPT0gZXZlbnQucG9pbnRlcklkKSByZXR1cm47CiAgICAgIGNvbnN0IGRpc3RhbmNlID0gTWF0aC5oeXBvdChldmVudC5jbGllbnRYIC0gZHJhZ1N0"
        b"YXRlLnN0YXJ0WCwKICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgIGV2ZW50LmNsaWVudFkgLSBkcmFnU3RhdGUuc3RhcnRZKTsKICAgICAgaWYg"
        b"KCFkcmFnU3RhdGUuZHJhZ2dpbmcgJiYgZGlzdGFuY2UgPj0gNykgewogICAgICAgIGRyYWdTdGF0ZS5kcmFnZ2luZyA9IHRydWU7CiAgICAgICAgbWFrZUdo"
        b"b3N0KHBpZWNlLCBldmVudC5jbGllbnRYLCBldmVudC5jbGllbnRZKTsKICAgICAgfQogICAgICBpZiAoZHJhZ1N0YXRlLmRyYWdnaW5nKSB7CiAgICAgICAg"
        b"ZXZlbnQucHJldmVudERlZmF1bHQoKTsKICAgICAgICBtb3ZlR2hvc3QoZXZlbnQuY2xpZW50WCwgZXZlbnQuY2xpZW50WSk7CiAgICAgIH0KICAgIH0pOwog"
        b"ICAgY2FyZC5hZGRFdmVudExpc3RlbmVyKCJwb2ludGVydXAiLCBldmVudCA9PiB7CiAgICAgIGlmICghZHJhZ1N0YXRlIHx8IGRyYWdTdGF0ZS5pZCAhPT0g"
        b"ZXZlbnQucG9pbnRlcklkKSByZXR1cm47CiAgICAgIGNvbnN0IHdhc0RyYWdnaW5nID0gZHJhZ1N0YXRlLmRyYWdnaW5nOwogICAgICBjb25zdCBwaWVjZUlu"
        b"ZGV4ID0gZHJhZ1N0YXRlLmluZGV4OwogICAgICBjb25zdCB0YXJnZXQgPSB3YXNEcmFnZ2luZyA/IGJvYXJkQ2VsbEF0KGV2ZW50LmNsaWVudFgsIGV2ZW50"
        b"LmNsaWVudFkpIDogbnVsbDsKICAgICAgaWYgKHdhc0RyYWdnaW5nICYmIHRhcmdldCkgewogICAgICAgIHNlbmQoe2FjdGlvbjoiZHJvcCIsIHBpZWNlOnBp"
        b"ZWNlSW5kZXgsIHJvdzp0YXJnZXQucm93LCBjb2w6dGFyZ2V0LmNvbH0pOwogICAgICB9IGVsc2UgaWYgKCF3YXNEcmFnZ2luZykgewogICAgICAgIHNlbmQo"
        b"e2FjdGlvbjoic2VsZWN0IiwgcGllY2U6cGllY2VJbmRleH0pOwogICAgICB9CiAgICAgIHRyeSB7IGNhcmQucmVsZWFzZVBvaW50ZXJDYXB0dXJlKGV2ZW50"
        b"LnBvaW50ZXJJZCk7IH0gY2F0Y2ggKF8pIHt9CiAgICAgIGNsZWFyRHJhZygpOwogICAgfSk7CiAgICBjYXJkLmFkZEV2ZW50TGlzdGVuZXIoInBvaW50ZXJj"
        b"YW5jZWwiLCBldmVudCA9PiB7CiAgICAgIGlmIChkcmFnU3RhdGUgJiYgZHJhZ1N0YXRlLmlkID09PSBldmVudC5wb2ludGVySWQpIGNsZWFyRHJhZygpOwog"
        b"ICAgfSk7CiAgICBjYXJkLmFkZEV2ZW50TGlzdGVuZXIoImNsaWNrIiwgZXZlbnQgPT4gewogICAgICBpZiAoZXZlbnQuZGV0YWlsID09PSAwKSBzZW5kKHth"
        b"Y3Rpb246InNlbGVjdCIsIHBpZWNlOmluZGV4fSk7CiAgICB9KTsKICAgIGNhcmQuYWRkRXZlbnRMaXN0ZW5lcigia2V5ZG93biIsIGV2ZW50ID0+IHsKICAg"
        b"ICAgaWYgKGV2ZW50LmtleSA9PT0gIkVudGVyIiB8fCBldmVudC5rZXkgPT09ICIgIikgewogICAgICAgIGV2ZW50LnByZXZlbnREZWZhdWx0KCk7CiAgICAg"
        b"ICAgc2VuZCh7YWN0aW9uOiJzZWxlY3QiLCBwaWVjZTppbmRleH0pOwogICAgICB9CiAgICB9KTsKCiAgICBjb25zdCBuYW1lID0gZG9jdW1lbnQuY3JlYXRl"
        b"RWxlbWVudCgiZGl2Iik7CiAgICBuYW1lLmNsYXNzTmFtZSA9ICJwaWVjZS1uYW1lIjsKICAgIG5hbWUudGV4dENvbnRlbnQgPSAiUElFQ0UgIiArIChpbmRl"
        b"eCArIDEpOwogICAgY2FyZC5hcHBlbmRDaGlsZChuYW1lKTsKCiAgICBjb25zdCBzaGFwZSA9IHBpZWNlLnNoYXBlOwogICAgY29uc3Qgd2lkdGggPSBNYXRo"
        b"Lm1heCguLi5zaGFwZS5tYXAoY2VsbCA9PiBjZWxsWzBdKSkgKyAxOwogICAgY29uc3QgaGVpZ2h0ID0gTWF0aC5tYXgoLi4uc2hhcGUubWFwKGNlbGwgPT4g"
        b"Y2VsbFsxXSkpICsgMTsKICAgIGNvbnN0IGZpbGxlZCA9IG5ldyBTZXQoc2hhcGUubWFwKGNlbGwgPT4gY2VsbFswXSArICIsIiArIGNlbGxbMV0pKTsKICAg"
        b"IGNvbnN0IGdyaWQgPSBkb2N1bWVudC5jcmVhdGVFbGVtZW50KCJkaXYiKTsKICAgIGdyaWQuY2xhc3NOYW1lID0gInBpZWNlLXNoYXBlIjsKICAgIGdyaWQu"
        b"c3R5bGUuZ3JpZFRlbXBsYXRlQ29sdW1ucyA9ICJyZXBlYXQoIiArIHdpZHRoICsgIix2YXIoLS1taW5pLWNlbGwtc2l6ZSkpIjsKICAgIGZvciAobGV0IHkg"
        b"PSAwOyB5IDwgaGVpZ2h0OyB5KyspIHsKICAgICAgZm9yIChsZXQgeCA9IDA7IHggPCB3aWR0aDsgeCsrKSB7CiAgICAgICAgY29uc3QgdGlsZSA9IGRvY3Vt"
        b"ZW50LmNyZWF0ZUVsZW1lbnQoInNwYW4iKTsKICAgICAgICBpZiAoZmlsbGVkLmhhcyh4ICsgIiwiICsgeSkpIHsKICAgICAgICAgIHRpbGUuY2xhc3NOYW1l"
        b"ID0gIm1pbmktYmxvY2siOwogICAgICAgICAgdGlsZS5zdHlsZS5iYWNrZ3JvdW5kID0gcGllY2UuY29sb3I7CiAgICAgICAgfSBlbHNlIHsKICAgICAgICAg"
        b"IHRpbGUuY2xhc3NOYW1lID0gIm1pbmktZW1wdHkiOwogICAgICAgIH0KICAgICAgICBncmlkLmFwcGVuZENoaWxkKHRpbGUpOwogICAgICB9CiAgICB9CiAg"
        b"ICBjYXJkLmFwcGVuZENoaWxkKGdyaWQpOwogICAgcmV0dXJuIGNhcmQ7CiAgfQoKICBmdW5jdGlvbiB1cGRhdGVSZXNwb25zaXZlQm9hcmRTaXplKCkgewog"
        b"ICAgbGV0IHZpZXdwb3J0V2lkdGggPSB3aW5kb3cuaW5uZXJXaWR0aCB8fCAxMDI0OwogICAgbGV0IHZpZXdwb3J0SGVpZ2h0ID0gKHdpbmRvdy5zY3JlZW4g"
        b"JiYgd2luZG93LnNjcmVlbi5oZWlnaHQpIHx8IDkwMDsKICAgIHRyeSB7CiAgICAgIGNvbnN0IHBhZ2UgPSB3aW5kb3cucGFyZW50OwogICAgICBpZiAocGFn"
        b"ZS5pbm5lcldpZHRoID4gMCkgdmlld3BvcnRXaWR0aCA9IHBhZ2UuaW5uZXJXaWR0aDsKICAgICAgaWYgKHBhZ2UuaW5uZXJIZWlnaHQgPiAwKSB2aWV3cG9y"
        b"dEhlaWdodCA9IHBhZ2UuaW5uZXJIZWlnaHQ7CiAgICB9IGNhdGNoIChfKSB7fQogICAgY29uc3QgY29tcGFjdCA9IHZpZXdwb3J0V2lkdGggPD0gODIwOwog"
        b"ICAgY29uc3Qgc2hvcnRMYXlvdXQgPSB2aWV3cG9ydEhlaWdodCA8PSA1NjAgJiYgdmlld3BvcnRXaWR0aCA+IDYwMDsKICAgIGNvbnN0IHJlc2VydmUgPSBj"
        b"b21wYWN0ID8gMzUwIDogNDgwOwogICAgY29uc3QgbWF4U2l6ZSA9IGNvbXBhY3QgPyA1NDAgOiA2MjA7CiAgICBjb25zdCBtaW5TaXplID0gc2hvcnRMYXlv"
        b"dXQgPyAxODAgOiAoY29tcGFjdCA/IDIxMCA6IDI2MCk7CiAgICBjb25zdCBib2FyZFNpemUgPSBNYXRoLm1heChtaW5TaXplLCBNYXRoLm1pbihtYXhTaXpl"
        b"LCB2aWV3cG9ydEhlaWdodCAtIHJlc2VydmUpKTsKICAgIGRvY3VtZW50LmRvY3VtZW50RWxlbWVudC5zdHlsZS5zZXRQcm9wZXJ0eSgiLS1iYi1ib2FyZC1s"
        b"aW1pdCIsIGJvYXJkU2l6ZSArICJweCIpOwogICAgZG9jdW1lbnQuZG9jdW1lbnRFbGVtZW50LmNsYXNzTGlzdC50b2dnbGUoInNob3J0LWxheW91dCIsIHNo"
        b"b3J0TGF5b3V0KTsKICB9CgogIGZ1bmN0aW9uIHNldEZyYW1lSGVpZ2h0KCkgewogICAgdXBkYXRlUmVzcG9uc2l2ZUJvYXJkU2l6ZSgpOwogICAgY29uc3Qg"
        b"aGVpZ2h0ID0gTWF0aC5jZWlsKGxheW91dC5nZXRCb3VuZGluZ0NsaWVudFJlY3QoKS5oZWlnaHQgKyA0KTsKICAgIGlmIChoZWlnaHQgPiAwICYmIGhlaWdo"
        b"dCAhPT0gbGFzdEZyYW1lSGVpZ2h0KSB7CiAgICAgIGxhc3RGcmFtZUhlaWdodCA9IGhlaWdodDsKICAgICAgd2luZG93LnBhcmVudC5wb3N0TWVzc2FnZSh7"
        b"CiAgICAgICAgaXNTdHJlYW1saXRNZXNzYWdlOnRydWUsIHR5cGU6InN0cmVhbWxpdDpzZXRGcmFtZUhlaWdodCIsIGhlaWdodDpoZWlnaHQKICAgICAgfSwg"
        b"IioiKTsKICAgIH0KICB9CgogIGZ1bmN0aW9uIHJlbmRlcihhcmdzKSB7CiAgICByZW5kZXJBcmdzID0gYXJncyB8fCB7fTsKICAgIGRvY3VtZW50LmRvY3Vt"
        b"ZW50RWxlbWVudC5jbGFzc0xpc3QudG9nZ2xlKCJnb2xkLXRoZW1lIiwgQm9vbGVhbihyZW5kZXJBcmdzLmdvbGRfdGhlbWUpKTsKICAgIHJvb3RQaWVjZXMu"
        b"aW5uZXJIVE1MID0gIiI7CiAgICByb290Qm9hcmQuaW5uZXJIVE1MID0gIiI7CiAgICBjbGVhckRyYWcoKTsKCiAgICBjb25zdCBwaWVjZXMgPSByZW5kZXJB"
        b"cmdzLnBpZWNlcyB8fCBbXTsKICAgIHBpZWNlcy5mb3JFYWNoKChwaWVjZSwgaW5kZXgpID0+IHsKICAgICAgaWYgKHBpZWNlKSB7CiAgICAgICAgcm9vdFBp"
        b"ZWNlcy5hcHBlbmRDaGlsZChtYWtlUGllY2UocGllY2UsIGluZGV4LCByZW5kZXJBcmdzLnNlbGVjdGVkKSk7CiAgICAgIH0gZWxzZSB7CiAgICAgICAgY29u"
        b"c3QgdXNlZCA9IGRvY3VtZW50LmNyZWF0ZUVsZW1lbnQoImRpdiIpOwogICAgICAgIHVzZWQuY2xhc3NOYW1lID0gInBpZWNlLWNhcmQgdXNlZCI7CiAgICAg"
        b"ICAgdXNlZC5pbm5lckhUTUwgPSAnPGRpdiBjbGFzcz0icGllY2UtbmFtZSI+VVNFRDwvZGl2Pic7CiAgICAgICAgcm9vdFBpZWNlcy5hcHBlbmRDaGlsZCh1"
        b"c2VkKTsKICAgICAgfQogICAgfSk7CgogICAgY29uc3QgYm9hcmQgPSByZW5kZXJBcmdzLmJvYXJkIHx8IFtdOwogICAgY29uc3QgZ2VtcyA9IG5ldyBTZXQo"
        b"KHJlbmRlckFyZ3MuZ2VtcyB8fCBbXSkubWFwKGNlbGwgPT4gY2VsbFswXSArICIsIiArIGNlbGxbMV0pKTsKICAgIGNvbnN0IHpvbmVzID0gbmV3IFNldCgo"
        b"cmVuZGVyQXJncy56b25lX2NlbGxzIHx8IFtdKS5tYXAoY2VsbCA9PiBjZWxsWzBdICsgIiwiICsgY2VsbFsxXSkpOwogICAgY29uc3QgYnJlYWtNYXAgPSBu"
        b"ZXcgTWFwKChyZW5kZXJBcmdzLmJyZWFrX2Z4IHx8IFtdKS5tYXAoY2VsbCA9PiBbCiAgICAgIGNlbGwuciArICIsIiArIGNlbGwuYywgY2VsbAogICAgXSkp"
        b"OwoKICAgIGZvciAobGV0IHJvdyA9IDA7IHJvdyA8IDg7IHJvdysrKSB7CiAgICAgIGZvciAobGV0IGNvbCA9IDA7IGNvbCA8IDg7IGNvbCsrKSB7CiAgICAg"
        b"ICAgY29uc3Qga2V5ID0gcm93ICsgIiwiICsgY29sOwogICAgICAgIGNvbnN0IHZhbHVlID0gYm9hcmRbcm93XSA/IGJvYXJkW3Jvd11bY29sXSA6IG51bGw7"
        b"CiAgICAgICAgY29uc3QgY2VsbCA9IGRvY3VtZW50LmNyZWF0ZUVsZW1lbnQoImJ1dHRvbiIpOwogICAgICAgIGNlbGwudHlwZSA9ICJidXR0b24iOwogICAg"
        b"ICAgIGNlbGwuY2xhc3NOYW1lID0gImNlbGwiICsgKHZhbHVlID8gIiIgOiAiIGVtcHR5IikgKwogICAgICAgICAgKHpvbmVzLmhhcyhrZXkpID8gIiB6b25l"
        b"IiA6ICIiKTsKICAgICAgICBjZWxsLmRhdGFzZXQucm93ID0gU3RyaW5nKHJvdyk7CiAgICAgICAgY2VsbC5kYXRhc2V0LmNvbCA9IFN0cmluZyhjb2wpOwog"
        b"ICAgICAgIGNlbGwuc2V0QXR0cmlidXRlKCJhcmlhLWxhYmVsIiwgIlJvdyAiICsgKHJvdyArIDEpICsgIiwgY29sdW1uICIgKyAoY29sICsgMSkpOwogICAg"
        b"ICAgIGlmICh2YWx1ZSkgewogICAgICAgICAgY29uc3QgYmxvY2sgPSBkb2N1bWVudC5jcmVhdGVFbGVtZW50KCJzcGFuIik7CiAgICAgICAgICBibG9jay5j"
        b"bGFzc05hbWUgPSAiYmxvY2siOwogICAgICAgICAgYmxvY2suc3R5bGUuc2V0UHJvcGVydHkoIi0tYmxvY2siLCB2YWx1ZSk7CiAgICAgICAgICBjZWxsLmFw"
        b"cGVuZENoaWxkKGJsb2NrKTsKICAgICAgICB9CiAgICAgICAgaWYgKGdlbXMuaGFzKGtleSkpIHsKICAgICAgICAgIGNvbnN0IGdlbSA9IGRvY3VtZW50LmNy"
        b"ZWF0ZUVsZW1lbnQoInNwYW4iKTsKICAgICAgICAgIGdlbS5jbGFzc05hbWUgPSAiZ2VtIjsKICAgICAgICAgIGdlbS50ZXh0Q29udGVudCA9ICLil4YiOwog"
        b"ICAgICAgICAgY2VsbC5hcHBlbmRDaGlsZChnZW0pOwogICAgICAgIH0KCiAgICAgICAgY29uc3QgYnJva2VuID0gYnJlYWtNYXAuZ2V0KGtleSk7CiAgICAg"
        b"ICAgaWYgKGJyb2tlbikgewogICAgICAgICAgY29uc3QgZnJhZ21lbnQgPSBkb2N1bWVudC5jcmVhdGVFbGVtZW50KCJzcGFuIik7CiAgICAgICAgICBmcmFn"
        b"bWVudC5jbGFzc05hbWUgPSAiYnJlYWstZnJhZ21lbnQiOwogICAgICAgICAgZnJhZ21lbnQuc3R5bGUuc2V0UHJvcGVydHkoIi0tYmxvY2siLCBicm9rZW4u"
        b"Y29sb3IpOwogICAgICAgICAgY2VsbC5hcHBlbmRDaGlsZChmcmFnbWVudCk7CiAgICAgICAgICBmb3IgKGNvbnN0IGxldHRlciBvZiBbImEiLCAiYiIsICJj"
        b"Il0pIHsKICAgICAgICAgICAgY29uc3Qgc3BhcmsgPSBkb2N1bWVudC5jcmVhdGVFbGVtZW50KCJpIik7CiAgICAgICAgICAgIHNwYXJrLmNsYXNzTmFtZSA9"
        b"ICJzcGFyayAiICsgbGV0dGVyOwogICAgICAgICAgICBjZWxsLmFwcGVuZENoaWxkKHNwYXJrKTsKICAgICAgICAgIH0KICAgICAgICB9CgogICAgICAgIGNl"
        b"bGwuYWRkRXZlbnRMaXN0ZW5lcigicG9pbnRlcmVudGVyIiwgKCkgPT4gewogICAgICAgICAgaWYgKHJlbmRlckFyZ3Muc2VsZWN0ZWQgIT09IG51bGwgJiYg"
        b"cmVuZGVyQXJncy5zZWxlY3RlZCAhPT0gdW5kZWZpbmVkKSB7CiAgICAgICAgICAgIHNob3dQcmV2aWV3KHJvdywgY29sLCByZW5kZXJBcmdzLnNlbGVjdGVk"
        b"KTsKICAgICAgICAgIH0KICAgICAgICB9KTsKICAgICAgICBjZWxsLmFkZEV2ZW50TGlzdGVuZXIoInBvaW50ZXJkb3duIiwgKCkgPT4gewogICAgICAgICAg"
        b"aWYgKHJlbmRlckFyZ3Muc2VsZWN0ZWQgIT09IG51bGwgJiYgcmVuZGVyQXJncy5zZWxlY3RlZCAhPT0gdW5kZWZpbmVkKSB7CiAgICAgICAgICAgIHNob3dQ"
        b"cmV2aWV3KHJvdywgY29sLCByZW5kZXJBcmdzLnNlbGVjdGVkKTsKICAgICAgICAgIH0KICAgICAgICB9KTsKICAgICAgICBjZWxsLmFkZEV2ZW50TGlzdGVu"
        b"ZXIoImNsaWNrIiwgZXZlbnQgPT4gewogICAgICAgICAgaWYgKGV2ZW50LmRldGFpbCA9PT0gMCB8fCBldmVudC5kZXRhaWwgPiAwKSB7CiAgICAgICAgICAg"
        b"IGNsZWFyUHJldmlldygpOwogICAgICAgICAgICBzZW5kKHthY3Rpb246InBsYWNlIiwgcm93OnJvdywgY29sOmNvbH0pOwogICAgICAgICAgfQogICAgICAg"
        b"IH0pOwogICAgICAgIHJvb3RCb2FyZC5hcHBlbmRDaGlsZChjZWxsKTsKICAgICAgfQogICAgfQoKICAgIHJlcXVlc3RBbmltYXRpb25GcmFtZSgoKSA9PiB7"
        b"CiAgICAgIHNldEZyYW1lSGVpZ2h0KCk7CiAgICAgIHJlc3RvcmVQYWdlU2Nyb2xsKCk7CiAgICB9KTsKICB9CgogIHJvb3RCb2FyZC5hZGRFdmVudExpc3Rl"
        b"bmVyKCJwb2ludGVybGVhdmUiLCAoKSA9PiB7CiAgICBpZiAoIWRyYWdTdGF0ZSB8fCAhZHJhZ1N0YXRlLmRyYWdnaW5nKSBjbGVhclByZXZpZXcoKTsKICB9"
        b"KTsKICBpZiAoIlJlc2l6ZU9ic2VydmVyIiBpbiB3aW5kb3cpIHsKICAgIG5ldyBSZXNpemVPYnNlcnZlcihzZXRGcmFtZUhlaWdodCkub2JzZXJ2ZShsYXlv"
        b"dXQpOwogIH0KICB3aW5kb3cuYWRkRXZlbnRMaXN0ZW5lcigicmVzaXplIiwgc2V0RnJhbWVIZWlnaHQpOwogIHRyeSB7IHdpbmRvdy5wYXJlbnQuYWRkRXZl"
        b"bnRMaXN0ZW5lcigicmVzaXplIiwgc2V0RnJhbWVIZWlnaHQpOyB9IGNhdGNoIChfKSB7fQogIHdpbmRvdy5hZGRFdmVudExpc3RlbmVyKCJtZXNzYWdlIiwg"
        b"ZXZlbnQgPT4gewogICAgaWYgKGV2ZW50LmRhdGEgJiYgZXZlbnQuZGF0YS50eXBlID09PSAic3RyZWFtbGl0OnJlbmRlciIpIHsKICAgICAgcmVuZGVyKGV2"
        b"ZW50LmRhdGEuYXJncyB8fCB7fSk7CiAgICB9CiAgfSk7CgogIHdpbmRvdy5wYXJlbnQucG9zdE1lc3NhZ2UoewogICAgaXNTdHJlYW1saXRNZXNzYWdlOnRy"
        b"dWUsCiAgICB0eXBlOiJzdHJlYW1saXQ6Y29tcG9uZW50UmVhZHkiLAogICAgYXBpVmVyc2lvbjoxCiAgfSwgIioiKTsKfSkoKTsKPC9zY3JpcHQ+CjwvYm9k"
        b"eT4KPC9odG1sPgoK"
    )
)
COMPONENT_DIR = Path(tempfile.gettempdir()) / (
    "blockblast_ui_" + hashlib.sha256(_COMPONENT_HTML).hexdigest()[:12]
)
COMPONENT_DIR.mkdir(parents=True, exist_ok=True)
_COMPONENT_INDEX = COMPONENT_DIR / "index.html"
if not _COMPONENT_INDEX.is_file():
    _COMPONENT_INDEX.write_bytes(_COMPONENT_HTML)

BLOCK_UI = components.declare_component(
    "block_blast_game_ui",
    path=str(COMPONENT_DIR),
)

CAMPAIGNS = [
    "Neon Garden", "Crystal Caverns", "Solar Foundry", "Moonlit Circuit",
    "Ember Archives", "Aurora Vault", "Quantum Reef", "Starfall Citadel",
    "Obsidian Orbit", "Prism Nexus", "Singularity Crown",
]
SHAPES = [
    [(0,0),(1,0),(2,0),(3,0)], [(0,0),(0,1),(0,2),(1,2)],
    [(0,0),(1,0),(0,1),(1,1)], [(0,0),(1,0),(2,0),(1,1)],
    [(1,0),(2,0),(0,1),(1,1)], [(1,0),(0,1),(1,1),(2,1),(1,2)],
    [(0,0),(1,0),(2,0),(2,1),(2,2)], [(0,0),(0,1),(0,2)],
    [(0,0),(1,0),(2,0),(0,1),(0,2)], [(0,0),(1,0),(1,1),(2,1)],
]
COLORS = ["#38bdf8","#f472b6","#a78bfa","#34d399",
          "#fb923c","#facc15","#60a5fa","#fb7185"]
ICONS = dict(zip(COLORS, ["🟦","🩷","🟪","🟩","🟧","🟨","🔹","🟥"]))
OBJECTIVES = ["SCORE SPRINT","GEM HUNT","ZONE BREAK",
              "LINE QUOTA","TREASURE RUN","COMBO CHALLENGE"]
ZONES = [(0,4,0,4,"NORTHWEST"),(0,4,4,8,"NORTHEAST"),
         (4,8,0,4,"SOUTHWEST"),(4,8,4,8,"SOUTHEAST")]

st.markdown("""
<style>
.stApp {
  background:radial-gradient(circle at 12% 2%,#172849 0,transparent 28%),
             linear-gradient(145deg,#080d19,#101a2e 58%,#0b1020);
  color:#f1f5f9;
}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1180px;padding-top:1rem}
@media (max-width:820px){
  .block-container{max-width:100%;padding:.3rem .4rem .35rem}
  .hero{padding:.25rem 0}
  .game-stats{display:none}
  .panel{padding:.6rem .7rem;margin:.2rem 0 .45rem;border-radius:14px}
  .goal-title{font-size:.78rem}
  .goal-copy,.hint{font-size:.82rem}
  .fx{margin:.1rem 0 .4rem;padding:.4rem .75rem}
  [data-testid="stMetricLabel"]{font-size:.72rem}
  [data-testid="stMetricValue"]{font-size:1.05rem}
  div[data-testid="stButton"]>button{min-height:2.3rem;padding:.3rem .5rem}
}
@media (max-width:380px){
  .block-container{padding-left:.3rem;padding-right:.3rem}
  .goal-copy,.hint{font-size:.76rem}
  [data-testid="stMetricLabel"]{font-size:.66rem}
  [data-testid="stMetricValue"]{font-size:.92rem}
}
@media (min-width:900px){
  .block-container{max-width:1280px;padding-top:1.2rem}
}
@media (max-height:560px){
  .block-container{padding:.1rem .35rem .25rem}
  .hero,.game-stats{display:none}
  .panel{padding:.35rem .55rem;margin:0 0 .3rem}
  .goal-copy,.hint{font-size:.72rem;line-height:1.15}
}
div[data-testid="stButton"]>button{
  border:1px solid #31425f;border-radius:14px;color:#f1f5f9;
  background:linear-gradient(145deg,#18253d,#111b2d);
  min-height:2.55rem;font-weight:700;transition:.12s ease;
}
div[data-testid="stButton"]>button:hover{
  border-color:#38bdf8;color:white;transform:translateY(-1px)
}
div[data-testid="stButton"]>button[kind="primary"]{
  background:linear-gradient(135deg,#2563eb,#0e7490);border-color:#38bdf8
}
.hero{text-align:center;padding:.65rem 0 .25rem}
.eyebrow{color:#38bdf8;text-transform:uppercase;font-size:.77rem;
  font-weight:850;letter-spacing:.18em}
.subtitle,.hint{color:#94a3b8}
.panel{padding:.85rem 1rem;border-radius:17px;border:1px solid #273752;
  background:rgba(17,26,45,.94);margin:.35rem 0 .7rem}
.game-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.5rem;
  width:min(100%,760px);margin:0 auto .5rem}
.game-stat{padding:.45rem .7rem;border:1px solid #263650;border-radius:13px;
  background:rgba(17,26,45,.9);text-align:center;min-width:0}
.game-stat span{display:block;color:#94a3b8;font-size:.7rem;font-weight:750;
  text-transform:uppercase;letter-spacing:.08em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.game-stat strong{display:block;color:#f1f5f9;font-size:1rem;margin-top:.12rem;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.menu-art{display:grid;grid-template-columns:repeat(3,54px);
  grid-template-rows:repeat(3,54px);gap:8px;justify-content:center;
  margin:1rem auto 1.4rem}
.menu-block{border-radius:13px;box-shadow:inset 0 3px 0 #ffffff55,0 6px 14px #0006}
.code-display{display:flex;justify-content:center;gap:14px;margin:.5rem auto 1rem}
.code-dot{width:18px;height:18px;border-radius:50%;border:2px solid #64748b;
  background:#111827;box-shadow:0 3px 8px #02061777}
.code-dot.filled{background:#facc15;border-color:#fde68a;box-shadow:0 0 16px #facc1580}
.dev-message{width:min(100%,560px);margin:2rem auto 1rem;padding:1.5rem;
  border:1px solid #b58a2b;border-radius:22px;text-align:center;
  background:radial-gradient(circle at 50% 0,#59430f,#221907 72%);
  box-shadow:0 18px 46px #02061788}
.dev-symbol{width:54px;height:54px;margin:0 auto .8rem;border-radius:50%;
  display:grid;place-items:center;border:1px solid #facc15;color:#facc15;
  background:#facc151a;font-size:1.7rem;font-weight:900}
.dev-title{color:#fff0b3;font-size:1.35rem;font-weight:900;letter-spacing:.04em}
.dev-copy{color:#e4d3a2;margin-top:.4rem}
.dev-success{border-color:#eab308;box-shadow:0 0 32px #eab3082a,0 18px 46px #02061788}
@media (max-width:820px){
  .menu-art{grid-template-columns:repeat(3,38px);grid-template-rows:repeat(3,38px);
    gap:5px;margin:.35rem auto .55rem}
  .menu-block{border-radius:9px}
}
@media (max-height:560px){
  .dev-message{margin:.4rem auto;padding:.8rem}
  .dev-symbol{width:40px;height:40px;margin-bottom:.4rem}
}
@media (max-width:820px){
  .game-stats{display:none}
}
.goal-title{color:#f1f5f9;font-size:.87rem;font-weight:850;letter-spacing:.06em}
.goal-copy{color:#c3cee0;font-size:.92rem;margin-top:.25rem}
.fx{display:inline-block;padding:.5rem 1rem;margin:.15rem 0 .6rem;
  border:1px solid #3b82f6;border-radius:999px;color:#e0f2fe;
  background:#14233d;animation:pop .46s cubic-bezier(.2,.8,.2,1)}
@keyframes pop{
  0%{opacity:0;transform:scale(.7) translateY(8px)}
  65%{opacity:1;transform:scale(1.09) translateY(-2px)}
  100%{opacity:1;transform:scale(1) translateY(0)}
}
.board-wrap{width:min(100%,590px);margin:.4rem auto 1rem}
.board{
  display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:5px;
  padding:9px;border:1px solid #2c3c58;border-radius:21px;
  background:linear-gradient(145deg,#121c30,#0d1729);
  box-shadow:0 18px 50px #02061788;
}
.cell{
  aspect-ratio:1;position:relative;display:flex;align-items:center;
  justify-content:center;box-sizing:border-box;overflow:hidden;
  border-radius:9px;text-decoration:none;color:#dbeafe;
  background:#1a263b;border:1px solid #25344c;
  transition:transform .12s ease,border-color .12s ease,filter .12s ease;
  font-size:clamp(.8rem,2vw,1.25rem);font-weight:800;
}
.cell:hover{transform:scale(1.04);border-color:#7dd3fc;filter:brightness(1.12)}
.cell.filled{
  background:linear-gradient(145deg,color-mix(in srgb,var(--block) 86%,white),
                                      var(--block) 68%,color-mix(in srgb,var(--block) 72%,#101827));
  border:1px solid #ffffff38;
  box-shadow:inset 0 2px 0 #ffffff55,inset 0 -4px 0 #07101b44,0 3px 7px #02061766;
}
.cell.zone{outline:1px dashed #a3e635;outline-offset:-3px}
.gem{position:absolute;right:3px;top:1px;font-size:.75rem;
  color:#fde047;text-shadow:0 1px 5px #facc15}
.break-fragment{
  position:absolute;inset:1px;border-radius:8px;background:var(--block);
  box-shadow:inset 0 2px 0 #ffffff66;
  animation:shatter .48s ease-out forwards;pointer-events:none
}
@keyframes shatter{
  0%{opacity:1;transform:scale(1) rotate(0)}
  30%{opacity:1;transform:scale(1.08) rotate(-3deg)}
  100%{opacity:0;transform:scale(.16) rotate(18deg)}
}
.spark{
  position:absolute;width:7px;height:7px;border-radius:50%;
  background:#e0f2fe;pointer-events:none;animation:spark .48s ease-out forwards
}
.spark.s1{left:18%;top:20%;--dx:-15px;--dy:-16px}
.spark.s2{right:15%;top:25%;--dx:17px;--dy:-14px;background:#facc15}
.spark.s3{left:55%;bottom:12%;--dx:8px;--dy:18px;background:#f472b6}
@keyframes spark{
  0%{opacity:1;transform:translate(0,0) scale(1)}
  100%{opacity:0;transform:translate(var(--dx),var(--dy)) scale(.1)}
}
.pieces{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));
  gap:12px;max-width:760px;margin:.4rem auto 1rem}
.piece-card{
  min-height:118px;display:flex;flex-direction:column;align-items:center;
  justify-content:center;gap:9px;padding:10px;border-radius:16px;
  border:1px solid #2b3c58;background:linear-gradient(145deg,#131f34,#0e1728);
  color:#e2e8f0;text-decoration:none;cursor:grab;user-select:none;
  box-shadow:0 8px 22px #02061755
}
.piece-card-link{display:block;color:inherit;text-decoration:none}
.piece-card:hover{border-color:#38bdf8;transform:translateY(-2px)}
.piece-card.selected{border:2px solid #38bdf8;box-shadow:0 0 18px #0ea5e955}
.piece-card.used{opacity:.38;cursor:default}
.piece-name{font-size:.7rem;letter-spacing:.13em;color:#94a3b8;font-weight:800}
.piece-shape{display:grid;gap:3px}
.mini-block{width:19px;height:19px;border-radius:5px;
  box-shadow:inset 0 2px 0 #ffffff66,0 2px 4px #0005}
.mini-empty{width:19px;height:19px}
.menu-art{display:grid;grid-template-columns:repeat(3,54px);
  grid-template-rows:repeat(3,54px);gap:8px;justify-content:center;
  margin:1rem auto 1.4rem}
.menu-block{border-radius:13px;box-shadow:inset 0 3px 0 #ffffff55,0 6px 14px #0006}
.statbox{padding:.8rem;border:1px solid #263650;border-radius:15px;
  background:#111a2d}
</style>
""", unsafe_allow_html=True)


def default_state():
    return {
        "screen":"menu","mode":None,"high_score":0,"total_gems":0,
        "unlocked_campaign":1,"progress_campaign":1,"progress_level":1,
        "all_campaigns_complete":False,"resume_run":None,"effect":None,
        "dev_unlocked":False,"dev_code":"",
        "last_nonce":None,
    }


if "block_blast" not in st.session_state:
    st.session_state.block_blast = default_state()
g = st.session_state.block_blast

if g.get("dev_unlocked"):
    st.markdown("""
    <style>
    .stApp{background:radial-gradient(circle at 18% 4%,#5b4510 0,transparent 30%),
      linear-gradient(145deg,#120e06,#241a08 58%,#100c05)!important}
    section[data-testid="stSidebar"]{background:linear-gradient(160deg,#2c2108,#100c05)!important}
    div[data-testid="stButton"]>button{border-color:#9c741e!important;
      color:#fff2bd!important;background:linear-gradient(145deg,#4a370c,#271c07)!important}
    div[data-testid="stButton"]>button:hover{border-color:#facc15!important;
      color:#fff8dc!important}
    .panel,.game-stat{border-color:#8b681d!important;
      background:rgba(42,31,9,.94)!important}
    h1,h2,h3,.goal-title,.eyebrow{color:#facc15!important}
    .subtitle,.hint{color:#d7bd74!important}
    .fx{border-color:#facc15!important;color:#fff2bd!important;background:#392a0b!important}
    </style>
    """,unsafe_allow_html=True)


def make_spec(campaign, level):
    n = (campaign-1)*100 + level
    d = n-1
    kind = ("score","gems","zone","lines","hybrid","combo")[(level-1)%6]
    objective_name = OBJECTIVES[(level-1)%6]
    s = {"kind":kind,"moves":max(12,20-d//16),
         "objective_name":objective_name,"name":objective_name}
    if kind == "score":
        s["score_goal"] = 55+min(145,int(d*1.15))
    elif kind == "gems":
        s["gem_goal"] = 2+min(6,d//18)
    elif kind == "zone":
        s["zone_goal"] = 6+min(22,d//5)
        s["zone"] = ZONES[(n-1)%4]
    elif kind == "lines":
        s["line_goal"] = 2+min(8,d//14)
    elif kind == "hybrid":
        s["score_goal"] = 35+min(95,d)
        s["gem_goal"] = 1+min(4,d//25)
    else:
        s["combo_goal"] = 2+min(1,d//45)
    return s


def deal_pieces():
    return [{"shape":random.choice(SHAPES),"color":random.choice(COLORS)}
            for _ in range(3)]


def checkpoint():
    if g.get("screen") != "game" or g.get("mode") != "campaign":
        return
    g["resume_run"] = {
        "campaign":g["campaign"],"level":g["level"],
        "board":g["board"],"pieces":g["pieces"],"score":g["score"],
        "moves_used":g["moves_used"],"gems":[list(p) for p in g["gems"]],
        "gems_collected":g["gems_collected"],
        "zone_progress":g["zone_progress"],
        "lines_cleared":g["lines_cleared"],"best_combo":g["best_combo"],
        "selected":g["selected"],"status":g["status"],
    }
    g["progress_campaign"],g["progress_level"] = g["campaign"],g["level"]


def start_game(mode,campaign=None,level=None,resume=None):
    c = campaign or g["progress_campaign"]
    lv = level or g["progress_level"]
    g.update({
        "screen":"game","mode":mode,"score":0,
        "board":[[None]*8 for _ in range(8)],"pieces":deal_pieces(),
        "selected":None,"status":"Select a piece, then place it on the board.",
        "effect":None,"break_fx":[],"moves_used":0,"lines_cleared":0,
        "best_combo":0,"gems_collected":0,"zone_progress":0,
        "gems":set(),"zone":None,"zone_cells":set(),"result_kind":None,
    })
    if mode == "endless":
        g["campaign"],g["level"],g["spec"] = None,None,None
        return

    g["campaign"],g["level"],g["spec"] = c,lv,make_spec(c,lv)
    spec = g["spec"]
    if spec["kind"] in ("gems","hybrid"):
        count = min(12,spec["gem_goal"]+2)
        rng = random.Random(c*100003+lv*8731+41)
        g["gems"] = set(rng.sample([(r,col) for r in range(8)
                                    for col in range(8)],count))
    if spec["kind"] == "zone":
        g["zone"] = spec["zone"]
        r0,r1,c0,c1,_ = g["zone"]
        g["zone_cells"] = {(r,col) for r in range(r0,r1)
                           for col in range(c0,c1)}

    if resume:
        try:
            board,pieces = resume["board"],resume["pieces"]
            if len(board)!=8 or any(len(row)!=8 for row in board) or len(pieces)!=3:
                raise ValueError("Invalid saved board")
            g["board"],g["pieces"] = board,pieces
            g["score"] = max(0,int(resume.get("score",0)))
            g["moves_used"] = max(0,int(resume.get("moves_used",0)))
            g["gems"] = {tuple(p) for p in resume.get("gems",[])}
            g["gems_collected"] = max(0,int(resume.get("gems_collected",0)))
            g["zone_progress"] = max(0,int(resume.get("zone_progress",0)))
            g["lines_cleared"] = max(0,int(resume.get("lines_cleared",0)))
            g["best_combo"] = max(0,int(resume.get("best_combo",0)))
            i = resume.get("selected")
            if i in (0,1,2) and g["pieces"][i]:
                g["selected"] = i
            g["status"] = resume.get("status","Progress restored.")
        except (KeyError,TypeError,ValueError,IndexError):
            g["board"],g["pieces"] = [[None]*8 for _ in range(8)],deal_pieces()
            g["selected"],g["score"],g["moves_used"] = None,0,0
            g["status"] = "Save couldn't be restored; this level restarted."
    else:
        g["resume_run"] = None
        if g["all_campaigns_complete"]:
            g["all_campaigns_complete"] = False

    g["progress_campaign"],g["progress_level"] = c,lv
    checkpoint()


def can_place(shape,row,col):
    for dx,dy in shape:
        r,c = row+dy,col+dx
        if not (0<=r<8 and 0<=c<8) or g["board"][r][c] is not None:
            return False
    return True


def award_points(points):
    multiplier = 10 if g.get("dev_unlocked",False) else 1
    g["score"] += int(points) * multiplier


def piece_anchor(shape):
    """Choose the occupied tile nearest the piece's visual center."""
    center_x = sum(dx for dx, _ in shape) / len(shape)
    center_y = sum(dy for _, dy in shape) / len(shape)
    return min(
        shape,
        key=lambda cell: (
            (cell[0] - center_x) ** 2 + (cell[1] - center_y) ** 2,
            cell[1], cell[0],
        ),
    )


def has_any_move():
    return any(can_place(p["shape"],r,c)
               for p in g["pieces"] if p is not None
               for r in range(8) for c in range(8))


def objective_complete():
    if g["mode"] != "campaign":
        return False
    s,k = g["spec"],g["spec"]["kind"]
    if k == "score": return g["score"] >= s["score_goal"]
    if k == "gems": return g["gems_collected"] >= s["gem_goal"]
    if k == "zone": return g["zone_progress"] >= s["zone_goal"]
    if k == "lines": return g["lines_cleared"] >= s["line_goal"]
    if k == "hybrid":
        return g["score"] >= s["score_goal"] and g["gems_collected"] >= s["gem_goal"]
    return g["best_combo"] >= s["combo_goal"]


def finish_level():
    g["screen"] = "result"
    g["completed_campaign"],g["completed_level"] = g["campaign"],g["level"]
    g["total_gems"] += 2+g["level"]//10
    g["resume_run"] = None
    if g["level"] < 100:
        g["progress_campaign"],g["progress_level"] = g["campaign"],g["level"]+1
        g["result_kind"] = "win"
    elif g["campaign"] < 11:
        g["progress_campaign"],g["progress_level"] = g["campaign"]+1,1
        g["unlocked_campaign"] = max(g["unlocked_campaign"],g["campaign"]+1)
        g["result_kind"] = "win"
    else:
        g["progress_campaign"],g["progress_level"] = 11,100
        g["unlocked_campaign"],g["all_campaigns_complete"] = 11,True
        g["result_kind"] = "complete"


def advance_turn():
    if all(p is None for p in g["pieces"]):
        g["pieces"] = deal_pieces()
        g["status"] = "New pieces — keep going!"
    if g["mode"] == "campaign":
        if objective_complete():
            finish_level()
        elif g["moves_used"] >= g["spec"]["moves"]:
            g.update(screen="result",result_kind="loss",
                     status="Out of moves.",resume_run=None)
        elif not has_any_move():
            g.update(screen="result",result_kind="loss",
                     status="No pieces fit.",resume_run=None)
        else:
            checkpoint()
    elif not has_any_move():
        g.update(screen="result",result_kind="endless_over",
                 status="No pieces fit.")


def place_piece(row,col,piece_index=None):
    i = g["selected"] if piece_index is None else piece_index
    if i not in (0,1,2) or g["pieces"][i] is None:
        g["status"] = "Choose an available piece first."
        return
    p = g["pieces"][i]
    anchor_x, anchor_y = piece_anchor(p["shape"])
    row -= anchor_y
    col -= anchor_x
    if not can_place(p["shape"],row,col):
        g["status"] = "That piece doesn't fit there."
        return

    placed = [(row+dy,col+dx,p["color"]) for dx,dy in p["shape"]]
    for rr,cc,color in placed:
        g["board"][rr][cc] = color
    award_points(len(p["shape"]))
    g["pieces"][i],g["selected"] = None,None
    if g["mode"] == "campaign":
        g["moves_used"] += 1

    rows = [r for r in range(8)
            if all(g["board"][r][c] is not None for c in range(8))]
    cols = [c for c in range(8)
            if all(g["board"][r][c] is not None for r in range(8))]
    if rows or cols:
        cells = {(r,c) for r in rows for c in range(8)}
        cells.update((r,c) for c in cols for r in range(8))
        gems_found = len(g["gems"] & cells)
        zone_hits = len(g["zone_cells"] & cells)
        clear_colors = {
            (r,c,g["board"][r][c]) for r,c in cells
            if g["board"][r][c] is not None
        }
        g["break_fx"] = [
            {"r":r,"c":c,"color":color,"gem":(r,c) in g["gems"]}
            for r,c,color in clear_colors
        ]
        lines = len(rows)+len(cols)
        for r in rows:
            for c in range(8): g["board"][r][c] = None
        for c in cols:
            for r in range(8): g["board"][r][c] = None
        g["gems"].difference_update(cells)
        g["gems_collected"] += gems_found
        g["total_gems"] += gems_found
        g["zone_progress"] += zone_hits
        g["lines_cleared"] += lines
        g["best_combo"] = max(g["best_combo"],lines)
        award_points(lines*10)
        g["effect"] = {"kind":"clear","lines":lines,"gems":gems_found}
        g["status"] = f"Cleared {lines} line(s)!"
    else:
        g["break_fx"] = []
        g["effect"] = {"kind":"place"}
        g["status"] = "Piece placed. Keep building."

    g["high_score"] = max(g["high_score"],g["score"])
    advance_turn()


def continue_campaign():
    if g["all_campaigns_complete"]:
        start_game("campaign",11,1)
    elif isinstance(g.get("resume_run"),dict):
        snap = g["resume_run"]
        start_game("campaign",g["progress_campaign"],g["progress_level"],snap)
    else:
        start_game("campaign",g["progress_campaign"],g["progress_level"])


def process_query_action():
    action = st.query_params.get("bb_action")
    if not action:
        return
    nonce = st.query_params.get("bb_nonce")
    if nonce != g.get("last_nonce"):
        g["last_nonce"] = nonce
        if action == "select":
            try:
                i = int(st.query_params.get("piece","-1"))
                if i in (0,1,2) and g.get("pieces") and g["pieces"][i]:
                    g["selected"] = i
                    g["status"] = "Click a board cell or drop this piece onto it."
                    checkpoint()
            except (TypeError,ValueError):
                pass
        elif action in ("place","drop") and g.get("screen") == "game":
            try:
                r,c = int(st.query_params["row"]),int(st.query_params["col"])
                pi = int(st.query_params.get("piece","-1")) if action=="drop" else None
                if pi in (0,1,2):
                    g["selected"] = pi
                if 0<=r<8 and 0<=c<8:
                    place_piece(r,c,pi if pi in (0,1,2) else None)
            except (KeyError,TypeError,ValueError):
                pass
    st.query_params.clear()


def board_html():
    stamp = time.time_ns()
    fx = {(x["r"],x["c"]):x for x in g.get("break_fx",[])}
    out = ['<div class="board-wrap"><div class="board">']
    for r in range(8):
        for c in range(8):
            value = g["board"][r][c]
            gem = (r,c) in g["gems"]
            zone = (r,c) in g["zone_cells"]
            classes = ["cell"]
            style = ""
            label = ""
            if value is not None:
                classes.append("filled")
                style = f"--block:{value};"
                label = "■"
            if zone:
                classes.append("zone")
            href = f"?bb_action=place&row={r}&col={c}&bb_nonce={stamp+r*8+c}"
            drop = (
                "ondragover=\"event.preventDefault()\" "
                "ondrop=\"event.preventDefault();"
                "const p=event.dataTransfer.getData('text/plain');"
                f"window.location.href='?bb_action=drop&piece='+p+'&row={r}&col={c}"
                "&bb_nonce='+Date.now()\""
            )
            out.append(
                f'<a class="{" ".join(classes)}" style="{style}" '
                f'href="{href}" aria-label="Board row {r+1}, column {c+1}" '
                f'{drop}>{label}'
            )
            if gem:
                out.append('<span class="gem">◆</span>')
            broken = fx.get((r,c))
            if broken:
                out.append(
                    f'<span class="break-fragment" '
                    f'style="--block:{broken["color"]}"></span>'
                    '<i class="spark s1"></i><i class="spark s2"></i>'
                    '<i class="spark s3"></i>'
                )
            out.append("</a>")
    out.append("</div></div>")
    g["break_fx"] = []
    return "".join(out)


def piece_cards_html():
    stamp = time.time_ns()
    out = ['<div class="pieces">']
    for i,p in enumerate(g["pieces"]):
        if p is None:
            out.append('<div class="piece-card used"><div class="piece-name">USED</div></div>')
            continue
        shape = p["shape"]
        width = max(x for x,_ in shape)+1
        height = max(y for _,y in shape)+1
        cells = {tuple(x) for x in shape}
        selected = " selected" if g["selected"] == i else ""
        out.append(
            f'<div class="piece-card{selected}" draggable="true" '
            f'ondragstart="event.dataTransfer.setData(\'text/plain\',\'{i}\')">'
            f'<div class="piece-name">PIECE {i+1}</div>'
            f'<a class="piece-card-link" href="?bb_action=select&piece={i}'
            f'&bb_nonce={stamp+i}"><div class="piece-shape" '
            f'style="grid-template-columns:repeat({width},19px)">'
        )
        for y in range(height):
            for x in range(width):
                if (x,y) in cells:
                    out.append(f'<span class="mini-block" style="background:{p["color"]}"></span>')
                else:
                    out.append('<span class="mini-empty"></span>')
        out.append("</div></a></div>")
    out.append("</div>")
    return "".join(out)


def backup_data():
    checkpoint()
    keys = ("high_score","total_gems","unlocked_campaign","progress_campaign",
            "progress_level","all_campaigns_complete","resume_run",
            "dev_unlocked")
    return {"format":"block-blast-save-v1",
            "progress":{k:g.get(k) for k in keys}}


def load_backup(data):
    p = data.get("progress",{})
    for key in ("high_score","total_gems","unlocked_campaign",
                "progress_campaign","progress_level"):
        if key in p: g[key] = int(p[key])
    g["unlocked_campaign"] = min(11,max(1,g["unlocked_campaign"]))
    g["progress_campaign"] = min(11,max(1,g["progress_campaign"]))
    g["progress_level"] = min(100,max(1,g["progress_level"]))
    g["all_campaigns_complete"] = bool(p.get("all_campaigns_complete",False))
    g["resume_run"] = p.get("resume_run")
    g["dev_unlocked"] = bool(p.get("dev_unlocked",False))
    g["screen"],g["effect"] = "menu",None


def render_menu():
    st.markdown(
        "<div class='hero'><div class='eyebrow'>ENDLESS ARCADE</div>"
        "<h1>BLOCK BLAST</h1><div class='subtitle'>"
        "Place · Clear · Keep going</div></div>",
        unsafe_allow_html=True,
    )
    art = (
        '<div class="menu-art">'
        '<div class="menu-block" style="background:#38bdf8"></div>'
        '<div class="menu-block" style="background:#a78bfa"></div>'
        '<div class="menu-block" style="background:#34d399"></div>'
        '<div class="menu-block" style="background:#fb923c"></div>'
        '<div></div><div class="menu-block" style="background:#f472b6"></div>'
        '<div class="menu-block" style="background:#60a5fa"></div>'
        '<div class="menu-block" style="background:#facc15"></div>'
        '<div class="menu-block" style="background:#38bdf8"></div></div>'
    )
    st.markdown(art,unsafe_allow_html=True)
    if g["all_campaigns_complete"]:
        progress = "All 11 campaigns complete"
    else:
        progress = (f"Campaign {g['progress_campaign']}/11 · "
                    f"Level {g['progress_level']}/100 · "
                    f"{CAMPAIGNS[g['progress_campaign']-1]}")
    st.markdown(
        "<div class='game-stats'>"
        f"<div class='game-stat'><span>Personal best</span><strong>{g['high_score']}</strong></div>"
        f"<div class='game-stat'><span>Gems banked</span><strong>{g['total_gems']}</strong></div>"
        f"<div class='game-stat'><span>Progress</span><strong>{progress}</strong></div>"
        "</div>",
        unsafe_allow_html=True,
    )
    campaign_button,endless_button,dev_button = st.columns(3)
    with campaign_button:
        if st.button("▶ Continue",type="primary",
                     use_container_width=True,key="continue_campaign"):
            continue_campaign()
            st.rerun()
    with endless_button:
        if st.button("∞ Endless",use_container_width=True,key="endless_mode"):
            start_game("endless")
            st.rerun()
    with dev_button:
        if st.button("🔐 Dev Mode",use_container_width=True,key="dev_mode"):
            g["dev_code"] = ""
            g["screen"] = "dev_login"
            st.rerun()
    st.markdown(
        "<div class='panel'><div class='goal-title'>11 CAMPAIGNS · "
        "100 LEVELS EACH</div><div class='goal-copy'>Score targets, gem "
        "hunts, zone breaks, line quotas, treasure runs, and combo challenges."
        "</div></div>",unsafe_allow_html=True)


def render_dev_login():
    st.markdown(
        "<div class='hero'><div class='eyebrow'>DEVELOPER ACCESS</div>"
        "<h1>Enter Code</h1><div class='subtitle'>Tap the four digits</div></div>",
        unsafe_allow_html=True,
    )
    code = g.get("dev_code","")
    indicators = "".join(
        "<span class='code-dot filled'></span>" if i < len(code)
        else "<span class='code-dot'></span>"
        for i in range(4)
    )
    st.markdown(f"<div class='code-display'>{indicators}</div>",unsafe_allow_html=True)

    def enter_digit(digit):
        value = (g.get("dev_code","") + str(digit))[:4]
        g["dev_code"] = value
        if len(value) == 4:
            if value == "0189":
                g["dev_unlocked"] = True
                g["dev_code"] = ""
                g["screen"] = "dev_congrats"
            else:
                g["dev_code"] = ""
                g["screen"] = "dev_wrong"

    pad_column = st.columns([1,2,1])[1]
    with pad_column:
        for row in ((1,2,3),(4,5,6),(7,8,9)):
            columns = st.columns(3)
            for column,digit in zip(columns,row):
                with column:
                    if st.button(str(digit),key=f"dev_digit_{digit}",
                                 use_container_width=True):
                        enter_digit(digit)
                        st.rerun()
        clear_column,zero_column,delete_column = st.columns(3)
        with clear_column:
            if st.button("Clear",key="dev_clear",use_container_width=True):
                g["dev_code"] = ""
                st.rerun()
        with zero_column:
            if st.button("0",key="dev_digit_0",use_container_width=True):
                enter_digit(0)
                st.rerun()
        with delete_column:
            if st.button("⌫",key="dev_backspace",use_container_width=True):
                g["dev_code"] = g.get("dev_code","")[:-1]
                st.rerun()
    if st.button("← Main menu",key="dev_back_menu"):
        g["dev_code"] = ""
        g["screen"] = "menu"
        st.rerun()


def render_dev_wrong():
    st.error("WRONG")
    st.markdown(
        "<div class='dev-message'><div class='dev-symbol'>!</div>"
        "<div class='dev-title'>WRONG CODE</div>"
        "<div class='dev-copy'>That code didn’t match. Try again?</div></div>",
        unsafe_allow_html=True,
    )
    retry,menu = st.columns(2)
    with retry:
        if st.button("Try again",type="primary",use_container_width=True,
                     key="dev_retry"):
            g["dev_code"] = ""
            g["screen"] = "dev_login"
            st.rerun()
    with menu:
        if st.button("Main menu",use_container_width=True,key="dev_wrong_menu"):
            g["dev_code"] = ""
            g["screen"] = "menu"
            st.rerun()


def render_dev_congrats():
    st.markdown(
        "<div class='dev-message dev-success'><div class='dev-symbol'>★</div>"
        "<div class='dev-title'>Congratulations!</div>"
        "<div class='dev-copy'>Developer Mode is unlocked. Points are now 10×, "
        "and the game has a gold theme.</div></div>",
        unsafe_allow_html=True,
    )
    if st.button("Continue",type="primary",use_container_width=True,
                 key="dev_congrats_continue"):
        g["screen"] = "menu"
        st.rerun()


def render_game():
    left,title = st.columns([1,4])
    with left:
        if st.button("← Menu",key="return_main",use_container_width=True):
            checkpoint()
            g["screen"] = "menu"
            st.rerun()
    with title:
        st.markdown(
            "<div class='hero'><div class='eyebrow'>BLOCK BLAST</div></div>",
            unsafe_allow_html=True,
        )

    if g["mode"] == "campaign":
        name = CAMPAIGNS[g["campaign"]-1]
        stats_label = f"Campaign {g['campaign']}"
        stats_value = f"{name} · Level {g['level']}"
        s,k = g["spec"],g["spec"]["kind"]
        moves = s["moves"]-g["moves_used"]
        if k=="score": detail=f"Score {g['score']} / {s['score_goal']} · Moves left {moves}"
        elif k=="gems": detail=f"Score {g['score']} · Gems {g['gems_collected']} / {s['gem_goal']} · Moves left {moves}"
        elif k=="zone": detail=f"Score {g['score']} · {g['zone'][4].title()} blocks {g['zone_progress']} / {s['zone_goal']} · Moves {moves}"
        elif k=="lines": detail=f"Score {g['score']} · Lines {g['lines_cleared']} / {s['line_goal']} · Moves {moves}"
        elif k=="hybrid": detail=f"Score {g['score']}/{s['score_goal']} · Gems {g['gems_collected']}/{s['gem_goal']} · Moves {moves}"
        else: detail=f"Score {g['score']} · Best multi-line clear {g['best_combo']} / {s['combo_goal']} · Moves {moves}"
        title_text=(f"LEVEL {g['level']} · "
                    f"{s.get('objective_name', s.get('name', 'CHALLENGE'))}")
    else:
        stats_label,stats_value="Mode","Endless"
        title_text,detail="ENDLESS · SURVIVE AS LONG AS YOU CAN",f"Score {g['score']} · No move limit"

    st.markdown(
        "<div class='game-stats'>"
        f"<div class='game-stat'><span>Score</span><strong>{g['score']}</strong></div>"
        f"<div class='game-stat'><span>Personal best</span><strong>{g['high_score']}</strong></div>"
        f"<div class='game-stat'><span>{stats_label}</span><strong>{stats_value}</strong></div>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div class='panel'><div class='goal-title'>{title_text}</div>"
        f"<div class='goal-copy'>{detail}</div>"
        f"<div class='hint'>{g['status']}</div></div>",
        unsafe_allow_html=True,
    )
    effect = g.get("effect")
    if effect:
        if effect["kind"]=="clear":
            msg=f"💥 {effect['lines']} line(s) cleared!"
            if effect["gems"]: msg += f" &nbsp; ✨ 💎 +{effect['gems']} gem(s)"
        else:
            msg="🧱 Block placed"
        st.markdown(f"<div class='fx'>{msg}</div>",unsafe_allow_html=True)
        g["effect"] = None

    event = BLOCK_UI(
        board=g["board"],
        pieces=g["pieces"],
        gems=[list(cell) for cell in g["gems"]],
        zone_cells=[list(cell) for cell in g["zone_cells"]],
        selected=g["selected"],
        break_fx=g.get("break_fx", []),
        gold_theme=bool(g.get("dev_unlocked",False)),
        key="block_blast_game_ui",
        default=None,
    )
    g["break_fx"] = []

    if isinstance(event, dict):
        event_id = event.get("id")
        if event_id and event_id != g.get("last_component_event"):
            g["last_component_event"] = event_id
            action = event.get("action")
            if action == "select":
                try:
                    index = int(event.get("piece", -1))
                    if index in (0, 1, 2) and g["pieces"][index] is not None:
                        g["selected"] = index
                        g["status"] = (
                            "Click a board cell or drag the piece onto it."
                        )
                        checkpoint()
                except (TypeError, ValueError):
                    pass
            elif action in ("place", "drop"):
                try:
                    row, col = int(event["row"]), int(event["col"])
                    piece_index = None
                    if action == "drop":
                        piece_index = int(event["piece"])
                    if 0 <= row < 8 and 0 <= col < 8:
                        place_piece(row, col, piece_index)
                except (KeyError, TypeError, ValueError):
                    pass
            st.rerun()


def render_result():
    result = g["result_kind"]
    if result == "win":
        st.success(f"Level complete — Campaign {g['completed_campaign']}, "
                   f"Level {g['completed_level']}.")
        st.metric("Level score",g["score"])
        a,c = st.columns(2)
        with a:
            if st.button("Next level",type="primary",use_container_width=True):
                start_game("campaign",g["progress_campaign"],g["progress_level"])
                st.rerun()
        with c:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()
    elif result == "complete":
        st.success("You cleared all 1,100 campaign levels!")
        if st.button("Replay Campaign 11",type="primary",use_container_width=True):
            start_game("campaign",11,1); st.rerun()
        if st.button("Main menu",use_container_width=True):
            g["screen"]="menu"; st.rerun()
    elif result == "loss":
        st.warning(f"Level ended: {g['status']}")
        a,b = st.columns(2)
        with a:
            if st.button("Try again",type="primary",use_container_width=True):
                start_game("campaign",g["campaign"],g["level"]); st.rerun()
        with b:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()
    else:
        st.info(f"Endless run complete. Final score: {g['score']}")
        a,b = st.columns(2)
        with a:
            if st.button("Play again",type="primary",use_container_width=True):
                start_game("endless"); st.rerun()
        with b:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()


# A checkpoint is kept for the sidebar backup and Main menu action.
if g.get("screen") == "game" and g.get("mode") == "campaign":
    checkpoint()

with st.sidebar:
    st.markdown("## 🧱 Block Blast")
    st.caption("11 campaigns · 100 levels each")
    st.markdown("### Progress backup")
    st.caption("Download a save file to keep progress between sessions.")
    st.download_button(
        "Download progress",
        data=json.dumps({
            "format":"block-blast-save-v1",
            "progress":{
                key:g.get(key) for key in (
                    "high_score","total_gems","unlocked_campaign",
                    "progress_campaign","progress_level",
                    "all_campaigns_complete","resume_run","dev_unlocked")
            }
        },indent=2),
        file_name="block_blast_progress.json",
        mime="application/json",
        use_container_width=True,
    )
    uploaded = st.file_uploader("Load a progress file",type=["json"])
    if st.button("Load backup",disabled=uploaded is None,
                 use_container_width=True,key="load_backup"):
        try:
            data = json.loads(uploaded.getvalue().decode("utf-8"))["progress"]
            for key in ("high_score","total_gems","unlocked_campaign",
                        "progress_campaign","progress_level"):
                if key in data: g[key] = int(data[key])
            g["unlocked_campaign"] = min(11,max(1,g["unlocked_campaign"]))
            g["progress_campaign"] = min(11,max(1,g["progress_campaign"]))
            g["progress_level"] = min(100,max(1,g["progress_level"]))
            g["all_campaigns_complete"] = bool(
                data.get("all_campaigns_complete",False))
            g["resume_run"] = data.get("resume_run")
            g["dev_unlocked"] = bool(data.get("dev_unlocked",False))
            g["screen"],g["effect"] = "menu",None
            st.rerun()
        except (ValueError,TypeError,KeyError,json.JSONDecodeError):
            st.error("That save file couldn't be loaded.")
    st.markdown("---")
    st.markdown("### How to play")
    st.markdown("Select then click a board cell, or drag a piece onto the board. "
                "Clear full rows and columns. Gem markers are collected when "
                "their row or column clears.")

if g["screen"] == "menu":
    render_menu()
elif g["screen"] == "game":
    render_game()
elif g["screen"] == "dev_login":
    render_dev_login()
elif g["screen"] == "dev_wrong":
    render_dev_wrong()
elif g["screen"] == "dev_congrats":
    render_dev_congrats()
else:
    render_result()

