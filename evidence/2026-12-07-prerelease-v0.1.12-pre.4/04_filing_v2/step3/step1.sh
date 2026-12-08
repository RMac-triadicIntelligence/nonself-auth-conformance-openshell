openshell sandbox exec repro-supersede -- /usr/bin/curl -sS -o /dev/null -w 'http_code=%{http_code}\n' https://httpbin.org/get
sleep 15
openshell rule get repro-supersede --status pending
# expect: one pending draft, rule allow_httpbin_org_443, [L4, no HTTP method/path filter]
