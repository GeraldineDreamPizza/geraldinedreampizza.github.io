standardfiles = index.html menu.html css/main.css css/menu.css
testfiles = test/menu.html test/test.css test/test-menu.css
help:
	@echo You just called "make help". Incase that helps.
	@echo
	@echo - "make all": Build every language version of the website, and put in production.
	@echo - "make en": Build the english version of the website, and put in production.
	@echo - "make test": Build the test version of the website, and put in `~/output-test`.

all: en-nz

en-nz:
	python template.py src/ en/ $(standardfiles)

test:
	python template.py src/ output-test/ $(standardfiles) $(testfiles)