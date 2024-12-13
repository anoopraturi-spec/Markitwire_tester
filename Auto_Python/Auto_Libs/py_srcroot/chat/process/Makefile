.PHONY: validate

validate:
	xmllint --schema protocol.xsd ~/git/chat/examples/direct/direct.xml

protocol.xsd: protocol.rnc
	@echo $<
	@echo $@
	java -jar trang.jar protocol.rnc protocol.xsd


