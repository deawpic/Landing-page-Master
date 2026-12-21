PYTHON ?= python

.PHONY: catalog bench perf audit-docs stats

catalog:
	$(PYTHON) -m harness.cli catalog

bench:
	$(PYTHON) evals/eval_benchmarks.py

perf:
	$(PYTHON) evals/run_performance_bench.py

audit-docs:
	$(PYTHON) -m harness.cli audit-doc --path README.md
	$(PYTHON) -m harness.cli audit-doc --path AGENTS.md
	$(PYTHON) -m harness.cli audit-doc --path docs/architecture/landing-page-harness.md
	$(PYTHON) -m harness.cli audit-doc --path docs/policies/unittest-policy.md

stats:
	$(PYTHON) -m harness.cli cache-stats
