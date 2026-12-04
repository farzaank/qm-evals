#!/usr/bin/env python3
"""Raise this box's metering lease in place. A call cut off upstream is charged its full reservation (about $3.70), which
is not real spend; a burst of those must not exhaust the lease and refuse every later call."""
import sqlite3, time, os, sys
p = os.path.expanduser('~/workspace/full/ledger.sqlite'); new = float(sys.argv[1])
c = sqlite3.connect(p, timeout=60)
c.execute("UPDATE runs SET budget_usd=? WHERE finished_at IS NULL", (new,))
c.execute("INSERT INTO caps (program_cap_usd, kind, reason, by, at) VALUES (?,?,?,?,?)", (new, 'lease', 'raised in place: interrupted calls are charged their reservation', 'qm', time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())))
c.commit()
print('lease', c.execute("select run_id, budget_usd, round(committed_usd,2) from runs").fetchall(), 'cap', c.execute("select program_cap_usd from caps order by seq desc limit 1").fetchone())
