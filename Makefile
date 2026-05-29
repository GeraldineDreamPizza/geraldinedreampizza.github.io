help:
	@echo You just called "make help". Incase that helps.
	@echo
	@echo - "make all": Build every language version of the website, and put in production.
	@echo - "make en": Build the english version of the website, and put in production.

all: en

en:
	./template.py src/ en/ index.html