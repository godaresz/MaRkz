#!/bin/bash
# usage: run.sh leg env... ; prints compact result
L=$1; shift
env "$@" timeout 120 node /home/claude/out/seniordev/v17/harness_v17.js /home/claude/out/seniordev/v17/$L ${MODE:-okfirst} 2>&1
