sed -n 1,16p ../n14/base.js > pre.js
{ cat lib.js pre.js; grep -h '^const EV=\|^const D3=\|^let G=\|^const vis=\|^const FC=\|^const step=\|^const bob=\|^const walk=\|^const C=\|^const pass=' ../n14/act.js; cat chars15.js base15.js act15.js; } > tail.js; bash b.sh && bash pv.sh "$@"
