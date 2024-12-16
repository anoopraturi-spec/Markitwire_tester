<?xml version="1.0"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
	<xsl:output method="html" encoding="UTF-8"/>
	<xsl:template match="/">
		<html>
			<head>
				<title>Regulatory Report History Checks</title>
			</head>
			<body style="font-family: Arial, Helvetica, sans-serif;">
				<h1>Comparison Result - Code(
					<xsl:for-each select="reportComparison/result">
						<xsl:value-of select="code"/>
					</xsl:for-each>
					)
				</h1>
				<xsl:for-each select="reportComparison/result">
					<a style="color: darkblue;font-size: 12px;"><xsl:attribute name="href"><xsl:value-of select="filePath" /></xsl:attribute><xsl:value-of select="filePath" /></a>
				</xsl:for-each>
				<xsl:if test="reportComparison/result/csv1ExcessReports">
					<h3>
						<xsl:for-each select="reportComparison/result/csv1ExcessReports">
							<xsl:value-of select="reason"/>
						</xsl:for-each>
					</h3>
					<table width="100%" border="1">
						<THEAD>
							<TR style="color: white;background-color: #165788;font-size: 12px;">
								<TD width="10%">
									<B>TransactionMode</B>
								</TD>
								<TD width="10%">
									<B>Type</B>
								</TD>
								<TD width="10%">
									<B>Status</B>
								</TD>
								<TD width="10%">
									<B>AssetClass</B>
								</TD>
								<TD width="10%">
									<B>Venue</B>
								</TD>
								<TD width="10%">
									<B>Facet</B>
								</TD>
								<TD width="10%">
									<B>MsgType</B>
								</TD>
								<TD width="10%">
									<B>Verification</B>
								</TD>
								<TD width="10%">
									<B>Error</B>
								</TD>
								<TD width="10%">
									<B>Regulator</B>
								</TD>
								<TD width="10%">
									<B>TransactionType</B>
								</TD>
								<TD width="10%">
									<B>EventID</B>
								</TD>
								<TD width="10%">
									<B>MajorVersion</B>
								</TD>
								<TD width="10%">
									<B>IDContext</B>
								</TD>
								<TD width="10%">
									<B>Regime</B>
								</TD>
							</TR>
						</THEAD>
						<TBODY>
							<xsl:for-each select="reportComparison/result/csv1ExcessReports/report">
								<TR style="background-color: #c3d3df;font-size: 12px;">
									<TD width="10%">
										<xsl:value-of select="TransactionMode"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Type"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Status"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="AssetClass"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Venue"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Facet"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="MsgType"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Verification"/>
									</TD>
									<xsl:if test="string-length(Error) &gt; 0">
										<TD width="10%" style="background-color: red;">
											<xsl:value-of select="Error"/>
										</TD>
									</xsl:if>
									<xsl:if test="string-length(Error) = 0">
										<TD width="10%">
											<xsl:value-of select="Error"/>
										</TD>
									</xsl:if>
									<TD width="10%">
										<xsl:value-of select="Regulator"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="TransactionType"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="EventID"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="MajorVersion"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="IDContext"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Regime"/>
									</TD>
								</TR>
							</xsl:for-each>
						</TBODY>
					</table>
				</xsl:if>
				<xsl:if test="reportComparison/result/csv2ExcessReports">
					<h3>
						<xsl:for-each select="reportComparison/result/csv2ExcessReports">
							<xsl:value-of select="reason"/>
						</xsl:for-each>
					</h3>
					<table width="100%" border="1">
						<THEAD>
							<TR style="color: white;background-color: #165788;font-size: 12px;">
								<TD width="10%">
									<B>TransactionMode</B>
								</TD>
								<TD width="10%">
									<B>Type</B>
								</TD>
								<TD width="10%">
									<B>Status</B>
								</TD>
								<TD width="10%">
									<B>AssetClass</B>
								</TD>
								<TD width="10%">
									<B>Venue</B>
								</TD>
								<TD width="10%">
									<B>Facet</B>
								</TD>
								<TD width="10%">
									<B>MsgType</B>
								</TD>
								<TD width="10%">
									<B>Verification</B>
								</TD>
								<TD width="10%">
									<B>Error</B>
								</TD>
								<TD width="10%">
									<B>Regulator</B>
								</TD>
								<TD width="10%">
									<B>TransactionType</B>
								</TD>
								<TD width="10%">
									<B>EventID</B>
								</TD>
								<TD width="10%">
									<B>MajorVersion</B>
								</TD>
								<TD width="10%">
									<B>IDContext</B>
								</TD>
								<TD width="10%">
									<B>Regime</B>
								</TD>
							</TR>
						</THEAD>
						<TBODY>
							<xsl:for-each select="reportComparison/result/csv2ExcessReports/report">
								<TR style="background-color: #c3d3df;font-size: 12px;">
									<TD width="10%">
										<xsl:value-of select="TransactionMode"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Type"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Status"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="AssetClass"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Venue"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Facet"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="MsgType"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Verification"/>
									</TD>
									<xsl:if test="string-length(Error) &gt; 0">
										<TD width="10%" style="background-color: red;">
											<xsl:value-of select="Error"/>
										</TD>
									</xsl:if>
									<xsl:if test="string-length(Error) = 0">
										<TD width="10%">
											<xsl:value-of select="Error"/>
										</TD>
									</xsl:if>
									<TD width="10%">
										<xsl:value-of select="Regulator"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="TransactionType"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="EventID"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="MajorVersion"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="IDContext"/>
									</TD>
									<TD width="10%">
										<xsl:value-of select="Regime"/>
									</TD>
								</TR>
							</xsl:for-each>
						</TBODY>
					</table>
				</xsl:if>
				<h1>Baseline File (CSV1)</h1>
				<xsl:for-each select="reportComparison/csv1">
					<a style="color: darkblue;font-size: 12px;"><xsl:attribute name="href"><xsl:value-of select="filePath" /></xsl:attribute><xsl:value-of select="filePath" /></a>
				</xsl:for-each>
				<table width="100%" border="1">
					<THEAD>
						<TR style="color: white;background-color: #165788;font-size: 12px;">
							<TD width="10%">
								<B>TransactionMode</B>
							</TD>
							<TD width="10%">
								<B>Type</B>
							</TD>
							<TD width="10%">
								<B>Status</B>
							</TD>
							<TD width="10%">
								<B>AssetClass</B>
							</TD>
							<TD width="10%">
								<B>Venue</B>
							</TD>
							<TD width="10%">
								<B>Facet</B>
							</TD>
							<TD width="10%">
								<B>MsgType</B>
							</TD>
							<TD width="10%">
								<B>Verification</B>
							</TD>
							<TD width="10%">
								<B>Error</B>
							</TD>
							<TD width="10%">
								<B>Regulator</B>
							</TD>
							<TD width="10%">
								<B>TransactionType</B>
							</TD>
							<TD width="10%">
								<B>EventID</B>
							</TD>
							<TD width="10%">
								<B>MajorVersion</B>
							</TD>
							<TD width="10%">
								<B>IDContext</B>
							</TD>
							<TD width="10%">
								<B>Regime</B>
							</TD>
						</TR>
					</THEAD>
					<TBODY>
						<xsl:for-each select="reportComparison/csv1/reports/report">
							<TR style="background-color: #c3d3df;font-size: 12px;">
								<TD width="10%">
									<xsl:value-of select="TransactionMode"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Type"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Status"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="AssetClass"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Venue"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Facet"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="MsgType"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Verification"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Error"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Regulator"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="TransactionType"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="EventID"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="MajorVersion"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="IDContext"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Regime"/>
								</TD>
							</TR>
						</xsl:for-each>
						<xsl:for-each select="reportComparison/result/csv1FilteredReports/csv1/reports/report">
							<TR style="background-color: #555555;font-size: 12px;">
								<TD width="10%">
									<xsl:value-of select="TransactionMode"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Type"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Status"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="AssetClass"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Venue"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Facet"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="MsgType"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Verification"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Error"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Regulator"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="TransactionType"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="EventID"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="MajorVersion"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="IDContext"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Regime"/>
								</TD>
							</TR>
						</xsl:for-each>
					</TBODY>
				</table>
				<h1>Actual Result File (CSV2)</h1>
				<xsl:for-each select="reportComparison/csv2">
					<a style="color: darkblue;font-size: 12px;"><xsl:attribute name="href"><xsl:value-of select="filePath" /></xsl:attribute><xsl:value-of select="filePath" /></a>
				</xsl:for-each>
				<table width="100%" border="1">
					<THEAD>
						<TR style="color: white; background-color: #165788; font-size: 12px;">
							<TD width="10%">
								<B>TransactionMode</B>
							</TD>
							<TD width="10%">
								<B>Type</B>
							</TD>
							<TD width="10%">
								<B>Status</B>
							</TD>
							<TD width="10%">
								<B>AssetClass</B>
							</TD>
							<TD width="10%">
								<B>Venue</B>
							</TD>
							<TD width="10%">
								<B>Facet</B>
							</TD>
							<TD width="10%">
								<B>MsgType</B>
							</TD>
							<TD width="10%">
								<B>Verification</B>
							</TD>
							<TD width="10%">
								<B>Error</B>
							</TD>
							<TD width="10%">
								<B>Regulator</B>
							</TD>
							<TD width="10%">
								<B>TransactionType</B>
							</TD>
							<TD width="10%">
								<B>EventID</B>
							</TD>
							<TD width="10%">
								<B>MajorVersion</B>
							</TD>
							<TD width="10%">
								<B>IDContext</B>
							</TD>
							<TD width="10%">
								<B>Regime</B>
							</TD>
						</TR>
					</THEAD>
					<TBODY>
						<xsl:for-each select="reportComparison/csv2/reports/report">
							<TR style="background-color: #c3d3df;font-size: 12px;">
								<TD width="10%">
									<xsl:value-of select="TransactionMode"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Type"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Status"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="AssetClass"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Venue"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Facet"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="MsgType"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Verification"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Error"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Regulator"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="TransactionType"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="EventID"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="MajorVersion"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="IDContext"/>
								</TD>
								<TD width="10%">
									<xsl:value-of select="Regime"/>
								</TD>
							</TR>
						</xsl:for-each>
					</TBODY>
				</table>
			</body>
		</html>
	</xsl:template>
</xsl:stylesheet>
