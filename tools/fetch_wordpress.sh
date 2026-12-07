#!/bin/bash
# Saves the old WordPress pages (and Divi's per-page CSS) into design-src/wordpress/ for tools/import_wordpress.py.
# Only works while ywamindia.org still points at the WordPress site (Hostinger).
set -e
cd "$(dirname "$0")/../design-src/wordpress"
mkdir -p pages css api
while read u; do
  f=$(echo "$u" | sed 's#^/##; s#/$##; s#/#--#g'); [ -z "$f" ] && f=home
  curl -sL "https://ywamindia.org$u" -o "pages/$f.html"; echo "saved $u"
done < urls.txt
grep -oh "https://ywamindia.org/wp-content/et-cache/[^\"']*\.css[^\"']*" pages/*.html | sort -u > css/list.txt
while read u; do curl -s "$u" -o "css/$(echo "$u" | sed 's#.*/et-cache/##; s#[/?=]#_#g')"; done < css/list.txt
for t in pages project media; do curl -s "https://ywamindia.org/wp-json/wp/v2/$t?per_page=100" -o api/$t.json; done
