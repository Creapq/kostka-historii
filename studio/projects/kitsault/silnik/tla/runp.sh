for n in "$@"; do /tmp/k/v/bin/python plates.py $n $P $S > pl/$n.log 2>&1 || echo FAIL $n; grep -hE "RENDER|^Z|Error" pl/$n.log | sed "s/^/$n /"; done
