.PHONY: check
check:
	javac --module-source-path src -d out $$(find src -name module-info.java)
	java test/Boundaries.java out
