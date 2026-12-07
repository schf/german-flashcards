#!/usr/bin/env python3
"""--check command of the runner: a reply is kept when every item of the
message has at least one line that starts with its id."""
import os
import sys

reply = open(os.environ["AGENT_REPLY"]).read()
starts = {line.split("\t")[0].strip() for line in reply.splitlines()}
items = os.path.splitext(os.environ["AGENT_MESSAGE"])[0] + ".items"
want = [x.strip() for x in open(items) if x.strip()]
missing = [x for x in want if x not in starts]
sys.exit(1 if missing else 0)
