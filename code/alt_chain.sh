#!/bin/bash
# The alternative source, from the second draft of the senses to the check
# against Wiktionary. Every step resumes: replies that exist are kept.
R=$(cd "$(dirname "$0")/.." && pwd)
S=${HEADLESS_SKILL:?set it to the folder of the headless skill}
run() {  # dir, kind for the check, model, effort, jobs
    cd "$R/build/work/$1/msgs" || exit 1
    python3 "$S/scripts/run_agents.py" --model "$3" --effort "$4" \
        --system ../system.md --out ../out \
        --check "python3 $R/code/alt.py validate $2" --tries 4 \
        --jobs "$5" --max-jobs $(($5 + 2)) --cache 5m *.txt >> ../run.log 2>&1
}
cd "$R/code"
echo "$(date -u +%H:%M) opus draft"
run alt-senses-opus senses claude-opus-5-5 high 10
cd "$R/code"; python3 alt.py collect senses; python3 alt.py messages decide
echo "$(date -u +%H:%M) decide"
run "$(cd "$R/build/work" && ls -d alt-senses-decide* | sort -V | tail -n 1)" decide claude-opus-5-5 high 10
cd "$R/code"; python3 alt.py collect decide; python3 alt.py messages forms
echo "$(date -u +%H:%M) forms"
run alt-forms-sonnet forms claude-sonnet-5-5 medium 6 &
run alt-forms-opus forms claude-opus-5-5 medium 6 &
wait
cd "$R/code"; python3 alt.py collect forms; python3 alt.py messages check
echo "$(date -u +%H:%M) check"
run alt-senses-check check claude-opus-5-5 medium 10
cd "$R/code"; python3 alt.py collect check
echo "$(date -u +%H:%M) done"
