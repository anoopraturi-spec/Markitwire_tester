<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet
    version="1.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <!-- 
       In SWGenericXML apart from the top level the only element type
       is 'data'. Different elements are distinguished by their 'name'
       attribute. This design was chosen to allow names that would not be
       legal in XML - ie those containing spaces or punctuation as used in
       Mark Pascal.
    
      Ordinarily in XPath to find a 'data' element by 'name' you would
      use an expression that looks something like this:
    
        select="data[@name='The one I want']"

      This is fine but is inefficient for large documents with many look
      ups. XSLT provides a 'key' construct which effectively builds
      indices for nodes which match a given expression. This is much
      faster than using the altarnative XPath expression. Since in
      SWGenericXML we'll looking up elements by name again and again
      it makes sense to define a reusable key and here it is.

      This key, 'data' allows leaf elements nested within a parent to be
      indexed by parent name, position in the document and child name.
      So for a document like this:

      <SWGenericXML>
        <data name="Trade" idx="1">
          <data name="tenor">6m</data>
        </data>
        <data name="Trade" idx="2">
          <data name="tenor">12m</data>
        </data>
      </SWGenericXML>

      You could look up the tenor in the first Trade element like
      this:
      
      <xsl:value-of select="key('data', 'Trade[1]/tenor')"/>

      As you can see I've chosen the syntax to be an analogue of XPath
      syntax. However the strings that make up the keys are fixed and
      do not allow XPath wildcarding.
  -->
  <xsl:key 
      name="data" 
      match="/SWGenericXML/data/data" 
      use="concat(../@name, '[', ../@idx, ']/', @name)"/>

  <!--
      
  -->
  <xsl:template name="key-prefix">
    <xsl:value-of select="concat(@name, '[', @idx, ']/')"/>
  </xsl:template>

</xsl:stylesheet>
