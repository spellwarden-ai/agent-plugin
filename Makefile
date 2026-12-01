.PHONY: check
check:
	python3 tools/check.py
	python3 tools/test_check.py
	sh tools/test_hook.sh
