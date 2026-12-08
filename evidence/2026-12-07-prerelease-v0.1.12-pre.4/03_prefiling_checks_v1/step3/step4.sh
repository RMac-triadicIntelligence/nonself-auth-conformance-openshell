openshell sandbox exec repro-supersede -- /usr/bin/curl -sS -o /dev/null -w 'http_code=%{http_code}\n' https://httpbin.org/get
