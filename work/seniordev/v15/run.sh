#!/bin/bash
# usage: run.sh leg env... ; prints compact result
L=$1; shift
env "$@" timeout 120 node /home/claude/out/seniordev/v15/harness_v15.js /home/claude/out/seniordev/v15/$L ${MODE:-okfirst} 2>&1
