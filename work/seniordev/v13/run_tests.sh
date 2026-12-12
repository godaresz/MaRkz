#!/bin/bash
# usage: run_tests.sh  (mock tests; prints key lines per scenario for v12 vs v13)
cd /home/claude/out/seniordev/v13
V12=/home/claude/out/seniordev/v12/leg_2_C441_v12.js; V13=/home/claude/out/seniordev/v13/leg_2_C441_v13.js
run() { echo "=== $1 | $2 | mode=$3 env: $4"; env $4 WM=30000 node harness_v13.js $2 $3 2>&1 | grep -E 'confirms sent|"done"|"orderId"|ms_orderId|subRetry|cUrl|pollStats|"pick0"|"fail0"|retrying|submit \[|hedge keys' | cut -c1-260; }
for m in okfirst failthenok slowfail slowok; do for v in $V12 $V13; do run $(basename $v) $v $m "LAT=300"; done; done
echo "######## extra scenarios"
run v12 $V12 failthenok "LAT=300 LATQ=300"; run v13 $V13 failthenok "LAT=300 LATQ=300"
run v12 $V12 okfirst "LAT=600 WAITOK=4"; run v13 $V13 okfirst "LAT=600 WAITOK=4"
run v12-busy-submit $V12 okfirst "LAT=100 SUBBUSY=1"; run v13-busy-submit $V13 okfirst "LAT=100 SUBBUSY=1"
run v13-net-msg $V13 okfirst "LAT=100 SUBBUSY=1 SUBMSG=网络可能存在问题，请您重试一下！"
run v12-net-msg $V12 okfirst "LAT=100 SUBBUSY=1 SUBMSG=网络可能存在问题，请您重试一下！"
run v13-submit-busy-twice $V13 okfirst "LAT=100 SUBBUSY=2"
run v12-qc-busy $V12 okfirst "LAT=100 QCBUSY=1"; run v13-qc-busy $V13 okfirst "LAT=100 QCBUSY=1"
run v12-curl $V12 okfirst "LAT=100 CURL=1"; run v13-curl $V13 okfirst "LAT=100 CURL=1"
run v12-qslow $V12 okfirst "LAT=100 QSLOW=6"; run v13-qslow-tmo3000 $V13 okfirst "LAT=100 QSLOW=6"
