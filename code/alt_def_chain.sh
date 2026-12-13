#!/bin/bash
# The unattended part of the definitions (D7) on the alternative source:
# round 1, two rounds on the mechanical problems, the three reader checks,
# one round on their findings and one more on the mechanical problems.
# Every step can be repeated: the runner skips replies that exist, and the
# messages of a round are written only once.
# Usage: nohup bash code/alt_def_chain.sh [PID to wait for] \
#            > build/work/alt-def-chain.log 2>&1 &
ROOT=$(cd "$(dirname "$0")/.." && pwd)
S=${HEADLESS_SKILL:?set it to the folder of the headless skill}
RUN="python3 $S/scripts/run_agents.py --tries 4 --jobs 4 --max-jobs 6 --cache 5m"
cd $ROOT

round() {            # round N: write the messages once, run the writer
    n=$1
    if [ ! -d build/work/alt-def/r$n/msgs ]; then
        python3 code/definitions.py messages $n || return 1
    fi
    ls build/work/alt-def/r$n/msgs/*.txt > /dev/null 2>&1 || return 0
    (cd build/work/alt-def/r$n/msgs && $RUN --model claude-opus-5-5 \
        --effort high --system ../../write.md --out ../out \
        --check "python3 $ROOT/code/definitions.py validate" *.txt)
    python3 code/definitions.py problems
}

check() {            # check KIND MODEL EFFORT
    if [ ! -d build/work/alt-def-$1/msgs ]; then
        python3 code/definition_checks.py messages $1 || return 1
    fi
    (cd build/work/alt-def-$1/msgs && $RUN --model $2 --effort $3 \
        --system ../system.md --out ../out \
        --check "python3 $ROOT/code/definition_checks.py validate $1" *.txt)
}

if [ -n "$1" ]; then     # a runner of round 1 that is still at work
    while kill -0 $1 2>/dev/null; do sleep 30; done
fi
date -u; echo "== round 1"; round 1
date -u; echo "== round 2"; round 2
date -u; echo "== round 3"; round 3
date -u; echo "== check german"; check german claude-opus-5-5 high
date -u; echo "== check guess"; check guess claude-sonnet-5-5 medium
date -u; echo "== check match"; check match claude-opus-5-5 medium
python3 code/definition_checks.py collect
date -u; echo "== round 4"; round 4
date -u; echo "== round 5"; round 5
date -u; echo "== chain done"
