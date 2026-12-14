#!/bin/bash
# The unattended part of the examples (D13): the writer's first round, a
# round on what the program finds, the two checks by workers, and a round
# on their findings and on what the program still finds.
# Every step can be repeated: the runner skips replies that exist, and the
# messages of a round or of a check are written only once.
# Usage: nohup bash code/examples_chain.sh [FIRST STEP] \
#            > build/work/examples-chain.log 2>&1 &
# FIRST STEP is 1 (the default), 2, checks or 3.
ROOT=$(cd "$(dirname "$0")/.." && pwd)
S=${HEADLESS_SKILL:?set it to the folder of the headless skill}
# The writer's prompt is long and the same for every message: it is read
# from the cache. A check's prompt is short beside its message: no cache.
RUN="python3 $S/scripts/run_agents.py --tries 4 --jobs 4 --max-jobs 6"
cd $ROOT

round() {            # round N: write the messages once, run the writer
    n=$1
    if [ ! -d build/work/examples/r$n/msgs ]; then
        python3 code/examples.py messages $n || return 1
    fi
    ls build/work/examples/r$n/msgs/*.txt > /dev/null 2>&1 || return 0
    (cd build/work/examples/r$n/msgs && $RUN --cache 5m \
        --model claude-opus-5-5 --effort medium \
        --system ../../write.md --out ../out \
        --check "python3 $ROOT/code/examples.py validate" *.txt)
    python3 code/examples.py problems
}

check() {            # check KIND MODEL EFFORT
    if [ ! -d build/work/examples-$1/msgs ]; then
        python3 code/example_checks.py messages $1 || return 1
    fi
    ls build/work/examples-$1/msgs/*.txt > /dev/null 2>&1 || return 0
    (cd build/work/examples-$1/msgs && $RUN --cache off \
        --model $2 --effort $3 --system ../system.md --out ../out \
        --check "python3 $ROOT/code/example_checks.py validate $1" *.txt)
}

[ -f build/work/examples/write.md ] || python3 code/examples.py prompt
case "${1:-1}" in
1)  date -u; echo "== round 1"; round 1 ;&
2)  date -u; echo "== round 2"; round 2 ;&
checks)
    date -u; echo "== check german"; check german claude-opus-5-5 high
    date -u; echo "== check match"; check match claude-opus-5-5 medium
    python3 code/example_checks.py collect ;&
3)  date -u; echo "== round 3"; round 3 ;;
esac
date -u; echo "== chain done"
