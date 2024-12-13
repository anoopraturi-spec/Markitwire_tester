include $(header)

dtd_srcs := \
    AddressList.dtd \
    AddressListQuery.dtd \
    BrokerClearingStatusQuery.dtd \
    BrokerUpdate.dtd \
    CancellationFee.dtd \
    clearingstatus.dtd \
    DealInfoQuery.dtd \
    dealListXML.dtd \
	EndedDealInfoQuery.dtd \
    InterestGroups.dtd \
    LegalEntityListQuery.dtd \
    MCAMappingQuery.dtd \
    multipartdealid.dtd \
    ParticipantQuery.dtd \
    PrivateData.dtd \
    Recipient_bl.dtd \
    Recipient_da.dtd \
    Recipients.dtd \
    ReportingStatusQuery.dtd \
    ReportingStatusUpdate.dtd \
    sinkquery.dtd \
    sinkupdate.dtd \
    SubmissionQuery.dtd \
    swbml-reporting-1-0.dtd \
    Swbml.dtd \
    Swbml_3-0.dtd \
    swdml-reporting-df-ird-1-0.dtd \
    Swdml.dtd \
    swml-reporting-1-0.dtd \
    TradeDispute.dtd \
    TransferRecipient.dtd

xsd_add_v_files := $(wildcard $(module)/sw*.xsd $(module)/PositionChange*.xsd)

xsd_srcs := $(patsubst $(module)/%,%,$(wildcard $(module)/*.xsd))
xsl_srcs := $(patsubst $(module)/%,%,$(wildcard $(module)/*.xsl))

xml_srcs := swbml-validation-com-lookups-4-6.xml

cp_srcs := \
     $(addprefix $(module)/, \
         APIControl.xml \
         MatchCSVHeaders.txt \
         SwdmlCSVHeaders.txt \
         strip-namespace.xsl)

#
# Code to validate the stylesheets that produce SWDMLTrade XML and
# Trade XML. Specifically these are the extract stylesheets and
# csv2swdml-trade.xsl
#
# We generate an empty dummy SW?ML file and process it through the
# extract. This should produce valid trade XML. We then validate that
# against the appropriate XSD.
#
# Mapping from the various SW?ML versions to namespace URIs necessary
# for validation against XML Schemas.
#
4-0.ns = xmlns:fpml="http://www.fpml.org/2003/FpML-4-0"
4-1.ns = xmlns:fpml="http://www.fpml.org/2004/FpML-4-1"
4-2.ns = xmlns:fpml="http://www.fpml.org/2005/FpML-4-2"
4-4.ns = xmlns:fpml="http://www.fpml.org/2007/FpML-4-4"
4-5.ns = xmlns:fpml="http://www.fpml.org/2008/FpML-4-5"
4-6.ns = xmlns:fpml="http://www.fpml.org/2009/FpML-4-6"
4-7.ns = xmlns:fpml="http://www.fpml.org/2009/FpML-4-7"
4-9.ns = xmlns:fpml="http://www.fpml.org/2010/FpML-4-9"
#5-3.ns = xmlns:fpml="http://www.fpml.org/FpML-5/recordkeeping"
5-3.ns = xmlns:fpml="http://www.markitserv.com/swml"
#
# Work out the version from the filename. Note I've slightly future
# proofed this pattern.
#
extract_version = $(shell expr $* : ".*\([45]-[0-9]\)\.xsl")
#
# Templates for dummy input for the extract transformations.
#
$(blddir)swbml-%.xsl.extract_valid: extract_dummy = \
   <fpml:SWBML $($(extract_version).ns)><fpml:swbHeader><fpml:swbRecipient/></fpml:swbHeader></fpml:SWBML>

$(blddir)swdml-%.xsl.extract_valid: extract_dummy = \
  <fpml:SWDML $($(extract_version).ns)/>
#
# For GP the envelope is in a different namespace from the FpML.
#
#$(blddir)api/files/swdml-extract-gp-5-3.xsl.extract_valid: extract_dummy = \
#  <SWDML xmlns="http://www.markitserv.com/swml"/>



$(blddir)csv2swdml-trade.xsl.extract_valid: extract_dummy = \
  <SWGenericXML><data name="Trade"/><data name="Allocation"/><data name="AdditionalPayment"/></SWGenericXML>

#
# The command to do the validation. Pipe the dummy XML though the
# style sheet and validate this against the appropriate XSD.
#
validate_xsl_to_xsd_cmd = \
  echo '$(extract_dummy)' | \
  $(tgt_xsltproc) $< - | tee $@_trade.xml | \
  $(tgt_xmllint) --noout --schema $(<.xsd) - || \
  { echo "$<: 0: Output generated from $< does not match $(<.xsd)"; \
  false; }
#
# All the extract stylesheets found by wildcard.
#
extract_files = \
  $(wildcard $(module)/sw?ml*-extract-*[0-9]-[0-9].xsl) \
  $(module)/csv2swdml-trade.xsl

extract_valid = $(extract_files:%=$(bldroot)%.extract_valid)

#
# Make the appropriate extract validations depend on the appropriate
# trade XML schemata.
#
$(filter $(blddir)swdml-%,$(extract_valid)): $(module)/SWDMLTrade.xsd
$(blddir)csv2swdml-trade.xsl.extract_valid:  $(module)/SWDMLTrade.xsd
$(filter $(blddir)swbml-%,$(extract_valid)): $(module)/Trade.xsd
#
# Add top level target to validate.
#
.PHONY: $(module)_extract_valid
validate $(module)_extract_valid: $(extract_valid)
#
# The ok file depends on the stylesheet itself and the XSD file
# calculated based on the input file by late expansion. Also since the
# dummy XML input is defined in this file depend on it too.
#
$(blddir)%.extract_valid: $(module)/% $(module)/rules.mk $(this_makefile) | $(mkdir)
	$(QUIETEN) $(xml_xsl_deps_cmd)
	$(QUIETEN) $(validate_xsl_to_xsd_cmd)
	$(QUIETEN) $(tgt_touch) $@
#
# Stuff to optimise the XSLs.
#
extracts := $(wildcard $(module)/*-extract*.xsl)
#
# Set this here for use in prerequisites for sample_trades (for
# comparing the optimised with original).
#
optimised_extracts := $(extracts:%=$(bldroot)%)
extract_paths: $(extracts:%.xsl=$(bldroot)%-paths.xml)
.PHONY: optimised_extracts
optimised_extracts: $(optimised_extracts)

#
# Generate path information from stylesheet.
#
$(bldroot)%-paths.xml: %.xsl tools/xsl/get_paths.xsl | $(mkdir)
	$(QUIETEN) $(tgt_xsltproc) tools/xsl/get_paths.xsl $< > $@
#
# Use generated path information to substitute out long repeated expressions.
#
$(optimised_extracts): $(bldroot)%.xsl: %.xsl $(bldroot)%-paths.xml tools/xsl/subst_paths.xsl | $(mkdir)
	$(QUIETEN) $(tgt_xsltproc) --stringparam pathsFile $(bldroot)$*-paths.xml \
	  tools/xsl/subst_paths.xsl $< > $@

include $(footer)

-include $(blddir)*.d /dev/null

da_importers := csv2cancellationFee.xsl csv2exercise.xsl csv2privateData.xsl csv2recipient.xsl csv2swdml-trade.xsl
da_imports := key.xsl swdate.xsl split.xsl

include $(sub_rules)
