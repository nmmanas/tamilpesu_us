#!/bin/sh
# Smoke test: GET every page once against a running instance and print status + size.
# Usage: deploy/smoke.sh [base-url]   (default http://127.0.0.1:8795, as the tunnel sees it)
BASE=${1:-http://127.0.0.1:8795}
for p in / /ta/ /en/ /static/css/main.css /static/tamilsound/aa.mp3 /ta/apidoc/ \
  /ta/tts_demo/ /ta/translite/ /ta/tsci/ /ta/keechu/ /ta/sandhi-check/ /ta/spell/ /ta/revers/ \
  /ta/number/ /ta/anagram/ /ta/unigram/ /ta/vaypaadu/ /ta/number/42/ /ta/sandhi-checker/ \
  /ta/aspell/ /ta/tamilinayavaani/ /ta/ngram/ /ta/xword/ /ta/morse/ /ta/minnal/ /ta/stemmer/ \
  /ta/classify-word/ /ta/date/ /ta/calculator/ /ta/kuralgen/ /ta/kural/ /ta/kural/detail/1/ \
  /ta/kural/paal/detail/1/ /ta/kural/adhikaram/detail/1/ /ta/letters/uyir/ /ta/letters/mei/ \
  /ta/letters/uyirmei/ /ta/vennila/; do
  curl -s -o /dev/null -m 60 -w "%{http_code} %{size_download} $p\n" \
    -H 'Host: tamilpesu-in.nmmanas.com' -H 'X-Forwarded-Proto: https' "$BASE$p"
done
