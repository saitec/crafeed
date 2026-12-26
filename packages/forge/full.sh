# every machine at full quality, packed as soon as it is done; skips what is newer than its scene.  bash full.sh a b c
cd "$(dirname "$0")"
for n in "$@"; do
  if [ -f out/$n/done ] && [ out/$n/done -nt out/$n/scene.json ]; then continue; fi
  case $n in creative|strategy|sales|loupe|mark|coin|advert) R=768;; mac|sorter) R=640;; chai|calendar|flame|frame) R=640;; *) R=512;; esac
  what=body,parts,shadow,mask; [ -n "$(find out/$n -name 'l_shadow*.png' -newer out/$n/scene.json)" ] && what=mask
  for try in 1 2 3; do # a machine short of memory can lose one halfway; the second try only repeats the cheap part
    RES=$R python3 render.py out/$n ${SPP:-28} $what 2>&1 | grep -E "Error" | grep -v CUEW; python3 pack.py $n 2>&1 | tail -1; [ "${PIPESTATUS[0]}" = 0 ] && touch out/$n/done && break
    [ -n "$(find out/$n -name "l_shadow*.png" -newer out/$n/scene.json)" ] && what=mask
  done
done; echo DONE
