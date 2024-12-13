/*
 * Created by SharpDevelop.
 * User: robot
 * Date: 01/09/2010
 * Time: 13:21
 * 
 * To change this template use Tools | Options | Coding | Edit Standard Headers.
 */
namespace EnvSetup
{
	partial class MainForm
	{
		/// <summary>
		/// Designer variable used to keep track of non-visual components.
		/// </summary>
		private System.ComponentModel.IContainer components = null;
		
		/// <summary>
		/// Disposes resources used by the form.
		/// </summary>
		/// <param name="disposing">true if managed resources should be disposed; otherwise, false.</param>
		protected override void Dispose(bool disposing)
		{
			if (disposing) {
				if (components != null) {
					components.Dispose();
				}
			}
			base.Dispose(disposing);
		}
		
		/// <summary>
		/// This method is required for Windows Forms designer support.
		/// Do not change the method contents inside the source code editor. The Forms designer might
		/// not be able to load this method if it was changed manually.
		/// </summary>
		private void InitializeComponent()
		{
			this.components = new System.ComponentModel.Container();
			this.okButton = new System.Windows.Forms.Button();
			this.cancelButton = new System.Windows.Forms.Button();
			this.groupBox1 = new System.Windows.Forms.GroupBox();
			this.label10 = new System.Windows.Forms.Label();
			this.opsServerTextBox = new System.Windows.Forms.TextBox();
			this.thinApiServerPortTextBox = new System.Windows.Forms.TextBox();
			this.thinApiServerTextBox = new System.Windows.Forms.TextBox();
			this.RigMgrIDTextbox = new System.Windows.Forms.TextBox();
			this.REFEEDLabel = new System.Windows.Forms.Label();
			this.REFEEDtextBox = new System.Windows.Forms.TextBox();
			this.REPOServerLabel = new System.Windows.Forms.Label();
			this.REPOServerTextBox = new System.Windows.Forms.TextBox();
			this.passwordResetURLTextBox = new System.Windows.Forms.TextBox();
			this.ncmServerLabel = new System.Windows.Forms.Label();
			this.dsmServerLabel = new System.Windows.Forms.Label();
			this.NCMServerTextBox = new System.Windows.Forms.TextBox();
			this.DSMServerTextBox = new System.Windows.Forms.TextBox();
			this.isCustomerFacingCheckbox = new System.Windows.Forms.CheckBox();
			this.perforceBranchTextBox = new System.Windows.Forms.TextBox();
			this.perforceBranchLabel = new System.Windows.Forms.Label();
			this.tunnelCertTextBox = new System.Windows.Forms.TextBox();
			this.tmsTunnelServerTextBox = new System.Windows.Forms.TextBox();
			this.webServerTextBox = new System.Windows.Forms.TextBox();
			this.mtmServerTextBox = new System.Windows.Forms.TextBox();
			this.tcWebServerTextBox = new System.Windows.Forms.TextBox();
			this.tmsPortTextBox = new System.Windows.Forms.TextBox();
			this.tmsServerTextBox = new System.Windows.Forms.TextBox();
			this.databaseVersionTextBox = new System.Windows.Forms.TextBox();
			this.tunnelCertLabel = new System.Windows.Forms.Label();
			this.tmsTunnelServerLabel = new System.Windows.Forms.Label();
			this.webServerLabel = new System.Windows.Forms.Label();
			this.mtmServerLabel = new System.Windows.Forms.Label();
			this.TCWebServerLabel = new System.Windows.Forms.Label();
			this.tmsPortLabel = new System.Windows.Forms.Label();
			this.tmsServerLabel = new System.Windows.Forms.Label();
			this.databaseVersionLabel = new System.Windows.Forms.Label();
			this.databaseLabel = new System.Windows.Forms.Label();
			this.databaseTextBox = new System.Windows.Forms.TextBox();
			this.serverVersionComboBox = new System.Windows.Forms.ComboBox();
			this.platformComboBox = new System.Windows.Forms.ComboBox();
			this.groupBox2 = new System.Windows.Forms.GroupBox();
			this.GUIClientVersioncombo = new System.Windows.Forms.ComboBox();
			this.fullGUIClientPath = new System.Windows.Forms.TextBox();
			this.fullGUIClientPathedit = new System.Windows.Forms.Label();
			this.numberBitsGUI = new System.Windows.Forms.Label();
			this.bitsGUICombo = new System.Windows.Forms.ComboBox();
			this.label2 = new System.Windows.Forms.Label();
			this.selectedAPIClientVersionsListBox = new System.Windows.Forms.ListBox();
			this.label1 = new System.Windows.Forms.Label();
			this.SelectedVersions = new System.Windows.Forms.Label();
			this.clientPathGUITextBox = new System.Windows.Forms.TextBox();
			this.Paths = new System.Windows.Forms.GroupBox();
			this.testAreaComboBox = new System.Windows.Forms.ComboBox();
			this.label3 = new System.Windows.Forms.Label();
			this.testResultPathTextBox = new System.Windows.Forms.TextBox();
			this.pathsTestResultLabel = new System.Windows.Forms.Label();
			this.button1 = new System.Windows.Forms.Button();
			this.pcNameTextBox = new System.Windows.Forms.TextBox();
			this.PCNameLabel = new System.Windows.Forms.Label();
			this.TestSuiteComboBox = new System.Windows.Forms.ComboBox();
			this.TestSuiteNameLabel = new System.Windows.Forms.Label();
			this.pathsBasePathLabel = new System.Windows.Forms.Label();
			this.dbgLogPathTextBox = new System.Windows.Forms.TextBox();
			this.testOptionsGroupBox = new System.Windows.Forms.GroupBox();
			this.traceCollectorCheckBox = new System.Windows.Forms.CheckBox();
			this.breakOnExceptionCheckBox = new System.Windows.Forms.CheckBox();
			this.purgeDealsCheckBox = new System.Windows.Forms.CheckBox();
			this.validateSWXMLCheckBox = new System.Windows.Forms.CheckBox();
			this.testNotificationsCheckBox = new System.Windows.Forms.CheckBox();
			this.killClientsCheckBox = new System.Windows.Forms.CheckBox();
			this.stopButton = new System.Windows.Forms.Button();
			this.iniFilePath = new System.Windows.Forms.Label();
			this.localInifilePath = new System.Windows.Forms.Label();
			this.groupBox3 = new System.Windows.Forms.GroupBox();
			this.apiStyleComboBox = new System.Windows.Forms.ComboBox();
			this.label9 = new System.Windows.Forms.Label();
			this.forcePyCOMRefresh = new System.Windows.Forms.CheckBox();
			this.APIClientVersioncombo = new System.Windows.Forms.ComboBox();
			this.fullAPIClientPath = new System.Windows.Forms.TextBox();
			this.label4 = new System.Windows.Forms.Label();
			this.label6 = new System.Windows.Forms.Label();
			this.bitsAPICombo = new System.Windows.Forms.ComboBox();
			this.label5 = new System.Windows.Forms.Label();
			this.listBox1 = new System.Windows.Forms.ListBox();
			this.label7 = new System.Windows.Forms.Label();
			this.label8 = new System.Windows.Forms.Label();
			this.clientPathAPITextBox = new System.Windows.Forms.TextBox();
			this.purgeDealsCheckBoxToolTip = new System.Windows.Forms.ToolTip(this.components);
			this.validateSWXMLCheckBoxToolTip = new System.Windows.Forms.ToolTip(this.components);
			this.testNotificationsCheckBoxToolTip = new System.Windows.Forms.ToolTip(this.components);
			this.updateRigStatusBtn = new System.Windows.Forms.Button();
			this.rigStatusStatic = new System.Windows.Forms.Label();
			this.groupBox4 = new System.Windows.Forms.GroupBox();
			this.browserComboBox = new System.Windows.Forms.ComboBox();
			this.listBox2 = new System.Windows.Forms.ListBox();
			this.label14 = new System.Windows.Forms.Label();
			this.label15 = new System.Windows.Forms.Label();
			this.groupBox1.SuspendLayout();
			this.groupBox2.SuspendLayout();
			this.Paths.SuspendLayout();
			this.testOptionsGroupBox.SuspendLayout();
			this.groupBox3.SuspendLayout();
			this.groupBox4.SuspendLayout();
			this.SuspendLayout();
			// 
			// okButton
			// 
			this.okButton.DialogResult = System.Windows.Forms.DialogResult.OK;
			this.okButton.Location = new System.Drawing.Point(270, 611);
			this.okButton.Name = "okButton";
			this.okButton.Size = new System.Drawing.Size(111, 23);
			this.okButton.TabIndex = 1;
			this.okButton.Text = "OK";
			this.okButton.UseVisualStyleBackColor = true;
			this.okButton.Click += new System.EventHandler(this.btn_OK);
			// 
			// cancelButton
			// 
			this.cancelButton.DialogResult = System.Windows.Forms.DialogResult.Cancel;
			this.cancelButton.Location = new System.Drawing.Point(387, 611);
			this.cancelButton.Name = "cancelButton";
			this.cancelButton.Size = new System.Drawing.Size(111, 23);
			this.cancelButton.TabIndex = 2;
			this.cancelButton.Text = "Cancel";
			this.cancelButton.UseVisualStyleBackColor = true;
			this.cancelButton.Click += new System.EventHandler(this.btn_Cancel);
			// 
			// groupBox1
			// 
			this.groupBox1.Controls.Add(this.label10);
			this.groupBox1.Controls.Add(this.opsServerTextBox);
			this.groupBox1.Controls.Add(this.thinApiServerPortTextBox);
			this.groupBox1.Controls.Add(this.thinApiServerTextBox);
			this.groupBox1.Controls.Add(this.RigMgrIDTextbox);
			this.groupBox1.Controls.Add(this.REFEEDLabel);
			this.groupBox1.Controls.Add(this.REFEEDtextBox);
			this.groupBox1.Controls.Add(this.REPOServerLabel);
			this.groupBox1.Controls.Add(this.REPOServerTextBox);
			this.groupBox1.Controls.Add(this.passwordResetURLTextBox);
			this.groupBox1.Controls.Add(this.ncmServerLabel);
			this.groupBox1.Controls.Add(this.dsmServerLabel);
			this.groupBox1.Controls.Add(this.NCMServerTextBox);
			this.groupBox1.Controls.Add(this.DSMServerTextBox);
			this.groupBox1.Controls.Add(this.isCustomerFacingCheckbox);
			this.groupBox1.Controls.Add(this.perforceBranchTextBox);
			this.groupBox1.Controls.Add(this.perforceBranchLabel);
			this.groupBox1.Controls.Add(this.tunnelCertTextBox);
			this.groupBox1.Controls.Add(this.tmsTunnelServerTextBox);
			this.groupBox1.Controls.Add(this.webServerTextBox);
			this.groupBox1.Controls.Add(this.mtmServerTextBox);
			this.groupBox1.Controls.Add(this.tcWebServerTextBox);
			this.groupBox1.Controls.Add(this.tmsPortTextBox);
			this.groupBox1.Controls.Add(this.tmsServerTextBox);
			this.groupBox1.Controls.Add(this.databaseVersionTextBox);
			this.groupBox1.Controls.Add(this.tunnelCertLabel);
			this.groupBox1.Controls.Add(this.tmsTunnelServerLabel);
			this.groupBox1.Controls.Add(this.webServerLabel);
			this.groupBox1.Controls.Add(this.mtmServerLabel);
			this.groupBox1.Controls.Add(this.TCWebServerLabel);
			this.groupBox1.Controls.Add(this.tmsPortLabel);
			this.groupBox1.Controls.Add(this.tmsServerLabel);
			this.groupBox1.Controls.Add(this.databaseVersionLabel);
			this.groupBox1.Controls.Add(this.databaseLabel);
			this.groupBox1.Controls.Add(this.databaseTextBox);
			this.groupBox1.Controls.Add(this.serverVersionComboBox);
			this.groupBox1.Controls.Add(this.platformComboBox);
			this.groupBox1.Location = new System.Drawing.Point(4, 1);
			this.groupBox1.Name = "groupBox1";
			this.groupBox1.Size = new System.Drawing.Size(340, 444);
			this.groupBox1.TabIndex = 100;
			this.groupBox1.TabStop = false;
			this.groupBox1.Text = "Server";
			// 
			// label10
			// 
			this.label10.Location = new System.Drawing.Point(9, 417);
			this.label10.Name = "label10";
			this.label10.Size = new System.Drawing.Size(100, 17);
			this.label10.TabIndex = 130;
			this.label10.Text = "Ops Wire Server:";
			// 
			// opsServerTextBox
			// 
			this.opsServerTextBox.Location = new System.Drawing.Point(120, 417);
			this.opsServerTextBox.Name = "opsServerTextBox";
			this.opsServerTextBox.Size = new System.Drawing.Size(190, 20);
			this.opsServerTextBox.TabIndex = 129;
			// 
			// thinApiServerPortTextBox
			// 
			this.thinApiServerPortTextBox.Location = new System.Drawing.Point(266, 131);
			this.thinApiServerPortTextBox.Name = "thinApiServerPortTextBox";
			this.thinApiServerPortTextBox.Size = new System.Drawing.Size(44, 20);
			this.thinApiServerPortTextBox.TabIndex = 128;
			// 
			// thinApiServerTextBox
			// 
			this.thinApiServerTextBox.Location = new System.Drawing.Point(120, 131);
			this.thinApiServerTextBox.Name = "thinApiServerTextBox";
			this.thinApiServerTextBox.Size = new System.Drawing.Size(140, 20);
			this.thinApiServerTextBox.TabIndex = 127;
			// 
			// RigMgrIDTextbox
			// 
			this.RigMgrIDTextbox.Location = new System.Drawing.Point(91, 53);
			this.RigMgrIDTextbox.Name = "RigMgrIDTextbox";
			this.RigMgrIDTextbox.Size = new System.Drawing.Size(13, 20);
			this.RigMgrIDTextbox.TabIndex = 122;
			this.RigMgrIDTextbox.Visible = false;
			// 
			// REFEEDLabel
			// 
			this.REFEEDLabel.Location = new System.Drawing.Point(9, 368);
			this.REFEEDLabel.Name = "REFEEDLabel";
			this.REFEEDLabel.Size = new System.Drawing.Size(103, 17);
			this.REFEEDLabel.TabIndex = 124;
			this.REFEEDLabel.Text = "REFEED Server:";
			// 
			// REFEEDtextBox
			// 
			this.REFEEDtextBox.Location = new System.Drawing.Point(120, 365);
			this.REFEEDtextBox.Name = "REFEEDtextBox";
			this.REFEEDtextBox.Size = new System.Drawing.Size(190, 20);
			this.REFEEDtextBox.TabIndex = 123;
			// 
			// REPOServerLabel
			// 
			this.REPOServerLabel.Location = new System.Drawing.Point(9, 342);
			this.REPOServerLabel.Name = "REPOServerLabel";
			this.REPOServerLabel.Size = new System.Drawing.Size(103, 17);
			this.REPOServerLabel.TabIndex = 121;
			this.REPOServerLabel.Text = "REPO Server:";
			// 
			// REPOServerTextBox
			// 
			this.REPOServerTextBox.Location = new System.Drawing.Point(120, 339);
			this.REPOServerTextBox.Name = "REPOServerTextBox";
			this.REPOServerTextBox.Size = new System.Drawing.Size(190, 20);
			this.REPOServerTextBox.TabIndex = 120;
			// 
			// passwordResetURLTextBox
			// 
			this.passwordResetURLTextBox.Location = new System.Drawing.Point(71, 53);
			this.passwordResetURLTextBox.Name = "passwordResetURLTextBox";
			this.passwordResetURLTextBox.Size = new System.Drawing.Size(14, 20);
			this.passwordResetURLTextBox.TabIndex = 118;
			this.passwordResetURLTextBox.Visible = false;
			// 
			// ncmServerLabel
			// 
			this.ncmServerLabel.Location = new System.Drawing.Point(9, 316);
			this.ncmServerLabel.Name = "ncmServerLabel";
			this.ncmServerLabel.Size = new System.Drawing.Size(103, 17);
			this.ncmServerLabel.TabIndex = 117;
			this.ncmServerLabel.Text = "NCM Server:";
			// 
			// dsmServerLabel
			// 
			this.dsmServerLabel.Location = new System.Drawing.Point(9, 290);
			this.dsmServerLabel.Name = "dsmServerLabel";
			this.dsmServerLabel.Size = new System.Drawing.Size(103, 17);
			this.dsmServerLabel.TabIndex = 116;
			this.dsmServerLabel.Text = "DSM Server:";
			// 
			// NCMServerTextBox
			// 
			this.NCMServerTextBox.Location = new System.Drawing.Point(120, 313);
			this.NCMServerTextBox.Name = "NCMServerTextBox";
			this.NCMServerTextBox.Size = new System.Drawing.Size(190, 20);
			this.NCMServerTextBox.TabIndex = 115;
			// 
			// DSMServerTextBox
			// 
			this.DSMServerTextBox.Location = new System.Drawing.Point(120, 287);
			this.DSMServerTextBox.Name = "DSMServerTextBox";
			this.DSMServerTextBox.Size = new System.Drawing.Size(190, 20);
			this.DSMServerTextBox.TabIndex = 114;
			// 
			// isCustomerFacingCheckbox
			// 
			this.isCustomerFacingCheckbox.Location = new System.Drawing.Point(316, 22);
			this.isCustomerFacingCheckbox.Name = "isCustomerFacingCheckbox";
			this.isCustomerFacingCheckbox.Size = new System.Drawing.Size(16, 20);
			this.isCustomerFacingCheckbox.TabIndex = 113;
			this.isCustomerFacingCheckbox.TabStop = false;
			this.isCustomerFacingCheckbox.UseVisualStyleBackColor = true;
			this.isCustomerFacingCheckbox.Visible = false;
			// 
			// perforceBranchTextBox
			// 
			this.perforceBranchTextBox.Location = new System.Drawing.Point(120, 261);
			this.perforceBranchTextBox.Name = "perforceBranchTextBox";
			this.perforceBranchTextBox.Size = new System.Drawing.Size(190, 20);
			this.perforceBranchTextBox.TabIndex = 111;
			// 
			// perforceBranchLabel
			// 
			this.perforceBranchLabel.Location = new System.Drawing.Point(9, 264);
			this.perforceBranchLabel.Name = "perforceBranchLabel";
			this.perforceBranchLabel.Size = new System.Drawing.Size(110, 17);
			this.perforceBranchLabel.TabIndex = 14;
			this.perforceBranchLabel.Text = "Perforce Branch:";
			// 
			// tunnelCertTextBox
			// 
			this.tunnelCertTextBox.Location = new System.Drawing.Point(120, 209);
			this.tunnelCertTextBox.Name = "tunnelCertTextBox";
			this.tunnelCertTextBox.Size = new System.Drawing.Size(190, 20);
			this.tunnelCertTextBox.TabIndex = 109;
			this.tunnelCertTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// tmsTunnelServerTextBox
			// 
			this.tmsTunnelServerTextBox.Location = new System.Drawing.Point(120, 235);
			this.tmsTunnelServerTextBox.Name = "tmsTunnelServerTextBox";
			this.tmsTunnelServerTextBox.Size = new System.Drawing.Size(190, 20);
			this.tmsTunnelServerTextBox.TabIndex = 108;
			this.tmsTunnelServerTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// webServerTextBox
			// 
			this.webServerTextBox.Location = new System.Drawing.Point(120, 157);
			this.webServerTextBox.Name = "webServerTextBox";
			this.webServerTextBox.Size = new System.Drawing.Size(190, 20);
			this.webServerTextBox.TabIndex = 107;
			this.webServerTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// mtmServerTextBox
			// 
			this.mtmServerTextBox.Location = new System.Drawing.Point(120, 183);
			this.mtmServerTextBox.Name = "mtmServerTextBox";
			this.mtmServerTextBox.Size = new System.Drawing.Size(190, 20);
			this.mtmServerTextBox.TabIndex = 19;
			this.mtmServerTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// tcWebServerTextBox
			// 
			this.tcWebServerTextBox.Location = new System.Drawing.Point(120, 391);
			this.tcWebServerTextBox.Name = "tcWebServerTextBox";
			this.tcWebServerTextBox.Size = new System.Drawing.Size(190, 20);
			this.tcWebServerTextBox.TabIndex = 125;
			this.tcWebServerTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// tmsPortTextBox
			// 
			this.tmsPortTextBox.Location = new System.Drawing.Point(266, 105);
			this.tmsPortTextBox.Name = "tmsPortTextBox";
			this.tmsPortTextBox.Size = new System.Drawing.Size(44, 20);
			this.tmsPortTextBox.TabIndex = 106;
			this.tmsPortTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// tmsServerTextBox
			// 
			this.tmsServerTextBox.Location = new System.Drawing.Point(120, 105);
			this.tmsServerTextBox.Name = "tmsServerTextBox";
			this.tmsServerTextBox.Size = new System.Drawing.Size(140, 20);
			this.tmsServerTextBox.TabIndex = 105;
			this.tmsServerTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// databaseVersionTextBox
			// 
			this.databaseVersionTextBox.Location = new System.Drawing.Point(120, 79);
			this.databaseVersionTextBox.Name = "databaseVersionTextBox";
			this.databaseVersionTextBox.Size = new System.Drawing.Size(190, 20);
			this.databaseVersionTextBox.TabIndex = 104;
			this.databaseVersionTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// tunnelCertLabel
			// 
			this.tunnelCertLabel.Location = new System.Drawing.Point(9, 212);
			this.tunnelCertLabel.Name = "tunnelCertLabel";
			this.tunnelCertLabel.Size = new System.Drawing.Size(100, 17);
			this.tunnelCertLabel.TabIndex = 10;
			this.tunnelCertLabel.Text = "Tunnel Cert:";
			// 
			// tmsTunnelServerLabel
			// 
			this.tmsTunnelServerLabel.Location = new System.Drawing.Point(9, 237);
			this.tmsTunnelServerLabel.Name = "tmsTunnelServerLabel";
			this.tmsTunnelServerLabel.Size = new System.Drawing.Size(110, 17);
			this.tmsTunnelServerLabel.TabIndex = 9;
			this.tmsTunnelServerLabel.Text = "TMS Tunnel Server:";
			// 
			// webServerLabel
			// 
			this.webServerLabel.Location = new System.Drawing.Point(9, 160);
			this.webServerLabel.Name = "webServerLabel";
			this.webServerLabel.Size = new System.Drawing.Size(100, 17);
			this.webServerLabel.TabIndex = 8;
			this.webServerLabel.Text = "Web Server:";
			// 
			// mtmServerLabel
			// 
			this.mtmServerLabel.Location = new System.Drawing.Point(9, 186);
			this.mtmServerLabel.Name = "mtmServerLabel";
			this.mtmServerLabel.Size = new System.Drawing.Size(100, 17);
			this.mtmServerLabel.TabIndex = 20;
			this.mtmServerLabel.Text = "MTM Server:";
			// 
			// TCWebServerLabel
			// 
			this.TCWebServerLabel.Location = new System.Drawing.Point(9, 394);
			this.TCWebServerLabel.Name = "TCWebServerLabel";
			this.TCWebServerLabel.Size = new System.Drawing.Size(100, 17);
			this.TCWebServerLabel.TabIndex = 126;
			this.TCWebServerLabel.Text = "TC Web Server:";
			// 
			// tmsPortLabel
			// 
			this.tmsPortLabel.Location = new System.Drawing.Point(9, 134);
			this.tmsPortLabel.Name = "tmsPortLabel";
			this.tmsPortLabel.Size = new System.Drawing.Size(100, 17);
			this.tmsPortLabel.TabIndex = 7;
			this.tmsPortLabel.Text = "Thin API Server:";
			// 
			// tmsServerLabel
			// 
			this.tmsServerLabel.Location = new System.Drawing.Point(9, 108);
			this.tmsServerLabel.Name = "tmsServerLabel";
			this.tmsServerLabel.Size = new System.Drawing.Size(100, 17);
			this.tmsServerLabel.TabIndex = 5;
			this.tmsServerLabel.Text = "TMS Server:";
			// 
			// databaseVersionLabel
			// 
			this.databaseVersionLabel.Location = new System.Drawing.Point(9, 82);
			this.databaseVersionLabel.Name = "databaseVersionLabel";
			this.databaseVersionLabel.Size = new System.Drawing.Size(100, 17);
			this.databaseVersionLabel.TabIndex = 4;
			this.databaseVersionLabel.Text = "Database Version:";
			// 
			// databaseLabel
			// 
			this.databaseLabel.Location = new System.Drawing.Point(9, 56);
			this.databaseLabel.Name = "databaseLabel";
			this.databaseLabel.Size = new System.Drawing.Size(100, 17);
			this.databaseLabel.TabIndex = 3;
			this.databaseLabel.Text = "Database:";
			// 
			// databaseTextBox
			// 
			this.databaseTextBox.Location = new System.Drawing.Point(120, 53);
			this.databaseTextBox.Name = "databaseTextBox";
			this.databaseTextBox.Size = new System.Drawing.Size(190, 20);
			this.databaseTextBox.TabIndex = 103;
			this.databaseTextBox.Tag = "";
			this.databaseTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// serverVersionComboBox
			// 
			this.serverVersionComboBox.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
			this.serverVersionComboBox.FormattingEnabled = true;
			this.serverVersionComboBox.Location = new System.Drawing.Point(189, 20);
			this.serverVersionComboBox.Name = "serverVersionComboBox";
			this.serverVersionComboBox.Size = new System.Drawing.Size(121, 21);
			this.serverVersionComboBox.TabIndex = 102;
			this.serverVersionComboBox.TextChanged += new System.EventHandler(this.SelectServerVersionCombo);
			// 
			// platformComboBox
			// 
			this.platformComboBox.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
			this.platformComboBox.FormattingEnabled = true;
			this.platformComboBox.Location = new System.Drawing.Point(9, 20);
			this.platformComboBox.Name = "platformComboBox";
			this.platformComboBox.Size = new System.Drawing.Size(174, 21);
			this.platformComboBox.TabIndex = 101;
			this.platformComboBox.TextChanged += new System.EventHandler(this.SelectPlatformCombo);
			// 
			// groupBox2
			// 
			this.groupBox2.Controls.Add(this.GUIClientVersioncombo);
			this.groupBox2.Controls.Add(this.fullGUIClientPath);
			this.groupBox2.Controls.Add(this.fullGUIClientPathedit);
			this.groupBox2.Controls.Add(this.numberBitsGUI);
			this.groupBox2.Controls.Add(this.bitsGUICombo);
			this.groupBox2.Controls.Add(this.label2);
			this.groupBox2.Controls.Add(this.selectedAPIClientVersionsListBox);
			this.groupBox2.Controls.Add(this.label1);
			this.groupBox2.Controls.Add(this.SelectedVersions);
			this.groupBox2.Controls.Add(this.clientPathGUITextBox);
			this.groupBox2.Location = new System.Drawing.Point(350, 1);
			this.groupBox2.Name = "groupBox2";
			this.groupBox2.Size = new System.Drawing.Size(298, 135);
			this.groupBox2.TabIndex = 200;
			this.groupBox2.TabStop = false;
			this.groupBox2.Text = "GUI Client";
			// 
			// GUIClientVersioncombo
			// 
			this.GUIClientVersioncombo.FormattingEnabled = true;
			this.GUIClientVersioncombo.Location = new System.Drawing.Point(91, 46);
			this.GUIClientVersioncombo.Name = "GUIClientVersioncombo";
			this.GUIClientVersioncombo.Size = new System.Drawing.Size(200, 21);
			this.GUIClientVersioncombo.TabIndex = 203;
			this.GUIClientVersioncombo.SelectedIndexChanged += new System.EventHandler(this.reload_GUIClientVersioncombo);
			this.GUIClientVersioncombo.TextChanged += new System.EventHandler(this.reload_GUIClientVersioncombo);
			// 
			// fullGUIClientPath
			// 
			this.fullGUIClientPath.Location = new System.Drawing.Point(91, 98);
			this.fullGUIClientPath.Name = "fullGUIClientPath";
			this.fullGUIClientPath.ReadOnly = true;
			this.fullGUIClientPath.Size = new System.Drawing.Size(200, 20);
			this.fullGUIClientPath.TabIndex = 204;
			// 
			// fullGUIClientPathedit
			// 
			this.fullGUIClientPathedit.Location = new System.Drawing.Point(8, 102);
			this.fullGUIClientPathedit.Name = "fullGUIClientPathedit";
			this.fullGUIClientPathedit.Size = new System.Drawing.Size(89, 23);
			this.fullGUIClientPathedit.TabIndex = 33;
			this.fullGUIClientPathedit.Text = "GUI Client Path:";
			// 
			// numberBitsGUI
			// 
			this.numberBitsGUI.Location = new System.Drawing.Point(8, 74);
			this.numberBitsGUI.Name = "numberBitsGUI";
			this.numberBitsGUI.Size = new System.Drawing.Size(81, 18);
			this.numberBitsGUI.TabIndex = 30;
			this.numberBitsGUI.Text = "Number of Bits:";
			// 
			// bitsGUICombo
			// 
			this.bitsGUICombo.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
			this.bitsGUICombo.FormattingEnabled = true;
			this.bitsGUICombo.Items.AddRange(new object[] {
									"32",
									"64"});
			this.bitsGUICombo.Location = new System.Drawing.Point(91, 71);
			this.bitsGUICombo.Name = "bitsGUICombo";
			this.bitsGUICombo.Size = new System.Drawing.Size(45, 21);
			this.bitsGUICombo.TabIndex = 202;
			this.bitsGUICombo.SelectedIndexChanged += new System.EventHandler(this.reload_bitsGUICombo);
			// 
			// label2
			// 
			this.label2.Location = new System.Drawing.Point(8, 23);
			this.label2.Name = "label2";
			this.label2.Size = new System.Drawing.Size(67, 19);
			this.label2.TabIndex = 25;
			this.label2.Text = "Base Path:";
			// 
			// selectedAPIClientVersionsListBox
			// 
			this.selectedAPIClientVersionsListBox.FormattingEnabled = true;
			this.selectedAPIClientVersionsListBox.Location = new System.Drawing.Point(6, 201);
			this.selectedAPIClientVersionsListBox.Name = "selectedAPIClientVersionsListBox";
			this.selectedAPIClientVersionsListBox.Size = new System.Drawing.Size(122, 82);
			this.selectedAPIClientVersionsListBox.TabIndex = 22;
			// 
			// label1
			// 
			this.label1.Location = new System.Drawing.Point(8, 181);
			this.label1.Name = "label1";
			this.label1.Size = new System.Drawing.Size(120, 18);
			this.label1.TabIndex = 21;
			this.label1.Text = "API Version:";
			// 
			// SelectedVersions
			// 
			this.SelectedVersions.Location = new System.Drawing.Point(8, 49);
			this.SelectedVersions.Name = "SelectedVersions";
			this.SelectedVersions.Size = new System.Drawing.Size(77, 18);
			this.SelectedVersions.TabIndex = 19;
			this.SelectedVersions.Text = "Client Version:";
			// 
			// clientPathGUITextBox
			// 
			this.clientPathGUITextBox.Location = new System.Drawing.Point(91, 21);
			this.clientPathGUITextBox.Name = "clientPathGUITextBox";
			this.clientPathGUITextBox.Size = new System.Drawing.Size(201, 20);
			this.clientPathGUITextBox.TabIndex = 201;
			this.clientPathGUITextBox.Text = "C:\\Clients";
			this.clientPathGUITextBox.TextChanged += new System.EventHandler(this.reload_clientPathGUITextBox);
			// 
			// Paths
			// 
			this.Paths.Controls.Add(this.testAreaComboBox);
			this.Paths.Controls.Add(this.label3);
			this.Paths.Controls.Add(this.testResultPathTextBox);
			this.Paths.Controls.Add(this.pathsTestResultLabel);
			this.Paths.Controls.Add(this.button1);
			this.Paths.Controls.Add(this.pcNameTextBox);
			this.Paths.Controls.Add(this.PCNameLabel);
			this.Paths.Controls.Add(this.TestSuiteComboBox);
			this.Paths.Controls.Add(this.TestSuiteNameLabel);
			this.Paths.Controls.Add(this.pathsBasePathLabel);
			this.Paths.Controls.Add(this.dbgLogPathTextBox);
			this.Paths.Location = new System.Drawing.Point(4, 451);
			this.Paths.Name = "Paths";
			this.Paths.Size = new System.Drawing.Size(644, 154);
			this.Paths.TabIndex = 400;
			this.Paths.TabStop = false;
			this.Paths.Text = "Paths";
			// 
			// testAreaComboBox
			// 
			this.testAreaComboBox.ForeColor = System.Drawing.SystemColors.WindowText;
			this.testAreaComboBox.FormattingEnabled = true;
			this.testAreaComboBox.Location = new System.Drawing.Point(146, 14);
			this.testAreaComboBox.Name = "testAreaComboBox";
			this.testAreaComboBox.Size = new System.Drawing.Size(187, 21);
			this.testAreaComboBox.TabIndex = 401;
			this.testAreaComboBox.TextChanged += new System.EventHandler(this.SelectTestAreaCombo);
			// 
			// label3
			// 
			this.label3.Location = new System.Drawing.Point(8, 17);
			this.label3.Name = "label3";
			this.label3.Size = new System.Drawing.Size(100, 16);
			this.label3.TabIndex = 28;
			this.label3.Text = "Test Environment:";
			// 
			// testResultPathTextBox
			// 
			this.testResultPathTextBox.Location = new System.Drawing.Point(146, 68);
			this.testResultPathTextBox.Name = "testResultPathTextBox";
			this.testResultPathTextBox.Size = new System.Drawing.Size(427, 20);
			this.testResultPathTextBox.TabIndex = 403;
			this.testResultPathTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// pathsTestResultLabel
			// 
			this.pathsTestResultLabel.Location = new System.Drawing.Point(8, 71);
			this.pathsTestResultLabel.Name = "pathsTestResultLabel";
			this.pathsTestResultLabel.Size = new System.Drawing.Size(100, 16);
			this.pathsTestResultLabel.TabIndex = 26;
			this.pathsTestResultLabel.Text = "Test Result Path:";
			// 
			// button1
			// 
			this.button1.Location = new System.Drawing.Point(347, 123);
			this.button1.Name = "button1";
			this.button1.Size = new System.Drawing.Size(128, 23);
			this.button1.TabIndex = 406;
			this.button1.Text = "Get Current PC Name";
			this.button1.UseVisualStyleBackColor = true;
			this.button1.Click += new System.EventHandler(this.btn_GetCurrentPCName);
			// 
			// pcNameTextBox
			// 
			this.pcNameTextBox.Location = new System.Drawing.Point(146, 121);
			this.pcNameTextBox.Name = "pcNameTextBox";
			this.pcNameTextBox.Size = new System.Drawing.Size(187, 20);
			this.pcNameTextBox.TabIndex = 405;
			this.pcNameTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// PCNameLabel
			// 
			this.PCNameLabel.Location = new System.Drawing.Point(8, 125);
			this.PCNameLabel.Name = "PCNameLabel";
			this.PCNameLabel.Size = new System.Drawing.Size(160, 23);
			this.PCNameLabel.TabIndex = 23;
			this.PCNameLabel.Text = "Override Community Name:";
			// 
			// TestSuiteComboBox
			// 
			this.TestSuiteComboBox.FormattingEnabled = true;
			this.TestSuiteComboBox.Location = new System.Drawing.Point(146, 94);
			this.TestSuiteComboBox.Name = "TestSuiteComboBox";
			this.TestSuiteComboBox.Size = new System.Drawing.Size(427, 21);
			this.TestSuiteComboBox.TabIndex = 404;
			this.TestSuiteComboBox.TextChanged += new System.EventHandler(this.reload_TestSuiteName);
			// 
			// TestSuiteNameLabel
			// 
			this.TestSuiteNameLabel.Location = new System.Drawing.Point(8, 98);
			this.TestSuiteNameLabel.Name = "TestSuiteNameLabel";
			this.TestSuiteNameLabel.Size = new System.Drawing.Size(100, 16);
			this.TestSuiteNameLabel.TabIndex = 21;
			this.TestSuiteNameLabel.Text = "Test Suite:";
			// 
			// pathsBasePathLabel
			// 
			this.pathsBasePathLabel.Location = new System.Drawing.Point(8, 44);
			this.pathsBasePathLabel.Name = "pathsBasePathLabel";
			this.pathsBasePathLabel.Size = new System.Drawing.Size(100, 16);
			this.pathsBasePathLabel.TabIndex = 1;
			this.pathsBasePathLabel.Text = "Test Base Path:";
			// 
			// dbgLogPathTextBox
			// 
			this.dbgLogPathTextBox.Location = new System.Drawing.Point(146, 42);
			this.dbgLogPathTextBox.Name = "dbgLogPathTextBox";
			this.dbgLogPathTextBox.Size = new System.Drawing.Size(427, 20);
			this.dbgLogPathTextBox.TabIndex = 402;
			this.dbgLogPathTextBox.TextChanged += new System.EventHandler(this.reload_TestBasePath);
			// 
			// testOptionsGroupBox
			// 
			this.testOptionsGroupBox.Controls.Add(this.traceCollectorCheckBox);
			this.testOptionsGroupBox.Controls.Add(this.breakOnExceptionCheckBox);
			this.testOptionsGroupBox.Controls.Add(this.purgeDealsCheckBox);
			this.testOptionsGroupBox.Controls.Add(this.validateSWXMLCheckBox);
			this.testOptionsGroupBox.Controls.Add(this.testNotificationsCheckBox);
			this.testOptionsGroupBox.Controls.Add(this.killClientsCheckBox);
			this.testOptionsGroupBox.Location = new System.Drawing.Point(351, 351);
			this.testOptionsGroupBox.Name = "testOptionsGroupBox";
			this.testOptionsGroupBox.Size = new System.Drawing.Size(298, 94);
			this.testOptionsGroupBox.TabIndex = 500;
			this.testOptionsGroupBox.TabStop = false;
			this.testOptionsGroupBox.Text = "Test Options";
			// 
			// traceCollectorCheckBox
			// 
			this.traceCollectorCheckBox.Checked = true;
			this.traceCollectorCheckBox.CheckState = System.Windows.Forms.CheckState.Checked;
			this.traceCollectorCheckBox.Location = new System.Drawing.Point(10, 60);
			this.traceCollectorCheckBox.Name = "traceCollectorCheckBox";
			this.traceCollectorCheckBox.Size = new System.Drawing.Size(126, 19);
			this.traceCollectorCheckBox.TabIndex = 509;
			this.traceCollectorCheckBox.Text = "Save PyCOM Log";
			this.traceCollectorCheckBox.UseVisualStyleBackColor = true;
			this.traceCollectorCheckBox.CheckedChanged += new System.EventHandler(this.StopCountdown);
			// 
			// breakOnExceptionCheckBox
			// 
			this.breakOnExceptionCheckBox.Location = new System.Drawing.Point(10, 18);
			this.breakOnExceptionCheckBox.Name = "breakOnExceptionCheckBox";
			this.breakOnExceptionCheckBox.Size = new System.Drawing.Size(126, 19);
			this.breakOnExceptionCheckBox.TabIndex = 33;
			this.breakOnExceptionCheckBox.Text = "Break on Exception";
			this.breakOnExceptionCheckBox.UseVisualStyleBackColor = true;
			this.breakOnExceptionCheckBox.CheckedChanged += new System.EventHandler(this.StopCountdown);
			// 
			// purgeDealsCheckBox
			// 
			this.purgeDealsCheckBox.Location = new System.Drawing.Point(142, 60);
			this.purgeDealsCheckBox.Name = "purgeDealsCheckBox";
			this.purgeDealsCheckBox.Size = new System.Drawing.Size(134, 18);
			this.purgeDealsCheckBox.TabIndex = 508;
			this.purgeDealsCheckBox.Text = "Purge Deals (API Only)";
			this.purgeDealsCheckBoxToolTip.SetToolTip(this.purgeDealsCheckBox, "Calls SendTelemetry to purge deal from caches. API Only.");
			this.purgeDealsCheckBox.UseVisualStyleBackColor = true;
			this.purgeDealsCheckBox.CheckedChanged += new System.EventHandler(this.StopCountdown);
			// 
			// validateSWXMLCheckBox
			// 
			this.validateSWXMLCheckBox.Location = new System.Drawing.Point(142, 39);
			this.validateSWXMLCheckBox.Name = "validateSWXMLCheckBox";
			this.validateSWXMLCheckBox.Size = new System.Drawing.Size(126, 19);
			this.validateSWXMLCheckBox.TabIndex = 506;
			this.validateSWXMLCheckBox.Text = "Validate SWxML";
			this.validateSWXMLCheckBoxToolTip.SetToolTip(this.validateSWXMLCheckBox, "Validation of SWxML files will only be performed if ticked.");
			this.validateSWXMLCheckBox.UseVisualStyleBackColor = true;
			this.validateSWXMLCheckBox.CheckedChanged += new System.EventHandler(this.StopCountdown);
			// 
			// testNotificationsCheckBox
			// 
			this.testNotificationsCheckBox.AccessibleDescription = "";
			this.testNotificationsCheckBox.Checked = true;
			this.testNotificationsCheckBox.CheckState = System.Windows.Forms.CheckState.Checked;
			this.testNotificationsCheckBox.Location = new System.Drawing.Point(10, 39);
			this.testNotificationsCheckBox.Name = "testNotificationsCheckBox";
			this.testNotificationsCheckBox.Size = new System.Drawing.Size(126, 19);
			this.testNotificationsCheckBox.TabIndex = 505;
			this.testNotificationsCheckBox.Text = "Test Notifications";
			this.testNotificationsCheckBoxToolTip.SetToolTip(this.testNotificationsCheckBox, "Notifications will only be checked if ticked.");
			this.testNotificationsCheckBox.UseVisualStyleBackColor = true;
			this.testNotificationsCheckBox.CheckedChanged += new System.EventHandler(this.StopCountdown);
			// 
			// killClientsCheckBox
			// 
			this.killClientsCheckBox.Checked = true;
			this.killClientsCheckBox.CheckState = System.Windows.Forms.CheckState.Checked;
			this.killClientsCheckBox.Location = new System.Drawing.Point(142, 18);
			this.killClientsCheckBox.Name = "killClientsCheckBox";
			this.killClientsCheckBox.Size = new System.Drawing.Size(126, 19);
			this.killClientsCheckBox.TabIndex = 504;
			this.killClientsCheckBox.Text = "Force Kill Clients";
			this.killClientsCheckBox.UseVisualStyleBackColor = true;
			this.killClientsCheckBox.CheckedChanged += new System.EventHandler(this.StopCountdown);
			// 
			// stopButton
			// 
			this.stopButton.Location = new System.Drawing.Point(504, 611);
			this.stopButton.Name = "stopButton";
			this.stopButton.Size = new System.Drawing.Size(111, 23);
			this.stopButton.TabIndex = 0;
			this.stopButton.Text = "Stop Countdown";
			this.stopButton.UseVisualStyleBackColor = true;
			this.stopButton.Click += new System.EventHandler(this.btn_Stop);
			// 
			// iniFilePath
			// 
			this.iniFilePath.Location = new System.Drawing.Point(4, 637);
			this.iniFilePath.Name = "iniFilePath";
			this.iniFilePath.Size = new System.Drawing.Size(310, 18);
			this.iniFilePath.TabIndex = 6;
			// 
			// localInifilePath
			// 
			this.localInifilePath.Location = new System.Drawing.Point(338, 637);
			this.localInifilePath.Name = "localInifilePath";
			this.localInifilePath.RightToLeft = System.Windows.Forms.RightToLeft.Yes;
			this.localInifilePath.Size = new System.Drawing.Size(310, 18);
			this.localInifilePath.TabIndex = 7;
			// 
			// groupBox3
			// 
			this.groupBox3.Controls.Add(this.apiStyleComboBox);
			this.groupBox3.Controls.Add(this.label9);
			this.groupBox3.Controls.Add(this.forcePyCOMRefresh);
			this.groupBox3.Controls.Add(this.APIClientVersioncombo);
			this.groupBox3.Controls.Add(this.fullAPIClientPath);
			this.groupBox3.Controls.Add(this.label4);
			this.groupBox3.Controls.Add(this.label6);
			this.groupBox3.Controls.Add(this.bitsAPICombo);
			this.groupBox3.Controls.Add(this.label5);
			this.groupBox3.Controls.Add(this.listBox1);
			this.groupBox3.Controls.Add(this.label7);
			this.groupBox3.Controls.Add(this.label8);
			this.groupBox3.Controls.Add(this.clientPathAPITextBox);
			this.groupBox3.Location = new System.Drawing.Point(350, 140);
			this.groupBox3.Name = "groupBox3";
			this.groupBox3.Size = new System.Drawing.Size(298, 151);
			this.groupBox3.TabIndex = 300;
			this.groupBox3.TabStop = false;
			this.groupBox3.Text = "API Client";
			// 
			// apiStyleComboBox
			// 
			this.apiStyleComboBox.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
			this.apiStyleComboBox.FormattingEnabled = true;
			this.apiStyleComboBox.Items.AddRange(new object[] {
									"Standard",
									"Thin API"});
			this.apiStyleComboBox.Location = new System.Drawing.Point(91, 121);
			this.apiStyleComboBox.Name = "apiStyleComboBox";
			this.apiStyleComboBox.Size = new System.Drawing.Size(199, 21);
			this.apiStyleComboBox.TabIndex = 509;
			// 
			// label9
			// 
			this.label9.Location = new System.Drawing.Point(8, 124);
			this.label9.Name = "label9";
			this.label9.Size = new System.Drawing.Size(89, 23);
			this.label9.TabIndex = 510;
			this.label9.Text = "API Style:";
			// 
			// forcePyCOMRefresh
			// 
			this.forcePyCOMRefresh.Location = new System.Drawing.Point(147, 74);
			this.forcePyCOMRefresh.Name = "forcePyCOMRefresh";
			this.forcePyCOMRefresh.Size = new System.Drawing.Size(134, 19);
			this.forcePyCOMRefresh.TabIndex = 508;
			this.forcePyCOMRefresh.Text = "Force PyCOM refresh";
			this.forcePyCOMRefresh.UseVisualStyleBackColor = true;
			// 
			// APIClientVersioncombo
			// 
			this.APIClientVersioncombo.FormattingEnabled = true;
			this.APIClientVersioncombo.Location = new System.Drawing.Point(91, 46);
			this.APIClientVersioncombo.Name = "APIClientVersioncombo";
			this.APIClientVersioncombo.Size = new System.Drawing.Size(200, 21);
			this.APIClientVersioncombo.TabIndex = 303;
			this.APIClientVersioncombo.SelectedIndexChanged += new System.EventHandler(this.reload_APIClientVersioncombo);
			this.APIClientVersioncombo.TextChanged += new System.EventHandler(this.reload_APIClientVersioncombo);
			// 
			// fullAPIClientPath
			// 
			this.fullAPIClientPath.Location = new System.Drawing.Point(91, 98);
			this.fullAPIClientPath.Name = "fullAPIClientPath";
			this.fullAPIClientPath.ReadOnly = true;
			this.fullAPIClientPath.Size = new System.Drawing.Size(200, 20);
			this.fullAPIClientPath.TabIndex = 304;
			// 
			// label4
			// 
			this.label4.Location = new System.Drawing.Point(8, 102);
			this.label4.Name = "label4";
			this.label4.Size = new System.Drawing.Size(89, 23);
			this.label4.TabIndex = 33;
			this.label4.Text = "API Client Path:";
			// 
			// label6
			// 
			this.label6.Location = new System.Drawing.Point(8, 74);
			this.label6.Name = "label6";
			this.label6.Size = new System.Drawing.Size(81, 18);
			this.label6.TabIndex = 30;
			this.label6.Text = "Number of Bits:";
			// 
			// bitsAPICombo
			// 
			this.bitsAPICombo.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
			this.bitsAPICombo.FormattingEnabled = true;
			this.bitsAPICombo.Items.AddRange(new object[] {
									"32",
									"64"});
			this.bitsAPICombo.Location = new System.Drawing.Point(91, 72);
			this.bitsAPICombo.Name = "bitsAPICombo";
			this.bitsAPICombo.Size = new System.Drawing.Size(45, 21);
			this.bitsAPICombo.TabIndex = 302;
			this.bitsAPICombo.SelectedIndexChanged += new System.EventHandler(this.reload_bitsAPICombo);
			// 
			// label5
			// 
			this.label5.Location = new System.Drawing.Point(8, 23);
			this.label5.Name = "label5";
			this.label5.Size = new System.Drawing.Size(67, 19);
			this.label5.TabIndex = 25;
			this.label5.Text = "Base Path:";
			// 
			// listBox1
			// 
			this.listBox1.FormattingEnabled = true;
			this.listBox1.Location = new System.Drawing.Point(6, 201);
			this.listBox1.Name = "listBox1";
			this.listBox1.Size = new System.Drawing.Size(122, 82);
			this.listBox1.TabIndex = 22;
			// 
			// label7
			// 
			this.label7.Location = new System.Drawing.Point(8, 181);
			this.label7.Name = "label7";
			this.label7.Size = new System.Drawing.Size(120, 18);
			this.label7.TabIndex = 21;
			this.label7.Text = "API Version:";
			// 
			// label8
			// 
			this.label8.Location = new System.Drawing.Point(8, 48);
			this.label8.Name = "label8";
			this.label8.Size = new System.Drawing.Size(77, 18);
			this.label8.TabIndex = 19;
			this.label8.Text = "Client Version:";
			// 
			// clientPathAPITextBox
			// 
			this.clientPathAPITextBox.Location = new System.Drawing.Point(91, 21);
			this.clientPathAPITextBox.Name = "clientPathAPITextBox";
			this.clientPathAPITextBox.Size = new System.Drawing.Size(201, 20);
			this.clientPathAPITextBox.TabIndex = 301;
			this.clientPathAPITextBox.Text = "C:\\Clients";
			this.clientPathAPITextBox.TextChanged += new System.EventHandler(this.reload_clientPathAPITextBox);
			// 
			// updateRigStatusBtn
			// 
			this.updateRigStatusBtn.Location = new System.Drawing.Point(31, 611);
			this.updateRigStatusBtn.Name = "updateRigStatusBtn";
			this.updateRigStatusBtn.Size = new System.Drawing.Size(190, 23);
			this.updateRigStatusBtn.TabIndex = 501;
			this.updateRigStatusBtn.Text = "Update RigStatus";
			this.updateRigStatusBtn.UseVisualStyleBackColor = true;
			this.updateRigStatusBtn.Click += new System.EventHandler(this.rigStatusUpdateTrigger);
			// 
			// rigStatusStatic
			// 
			this.rigStatusStatic.Location = new System.Drawing.Point(4, 660);
			this.rigStatusStatic.Name = "rigStatusStatic";
			this.rigStatusStatic.Size = new System.Drawing.Size(644, 23);
			this.rigStatusStatic.TabIndex = 502;
			this.rigStatusStatic.TextAlign = System.Drawing.ContentAlignment.MiddleCenter;
			// 
			// groupBox4
			// 
			this.groupBox4.Controls.Add(this.browserComboBox);
			this.groupBox4.Controls.Add(this.listBox2);
			this.groupBox4.Controls.Add(this.label14);
			this.groupBox4.Controls.Add(this.label15);
			this.groupBox4.Location = new System.Drawing.Point(350, 297);
			this.groupBox4.Name = "groupBox4";
			this.groupBox4.Size = new System.Drawing.Size(298, 48);
			this.groupBox4.TabIndex = 509;
			this.groupBox4.TabStop = false;
			this.groupBox4.Text = "Web Client";
			// 
			// browserComboBox
			// 
			this.browserComboBox.FormattingEnabled = true;
			this.browserComboBox.Location = new System.Drawing.Point(91, 19);
			this.browserComboBox.Name = "browserComboBox";
			this.browserComboBox.Size = new System.Drawing.Size(199, 21);
			this.browserComboBox.TabIndex = 303;
			// 
			// listBox2
			// 
			this.listBox2.FormattingEnabled = true;
			this.listBox2.Location = new System.Drawing.Point(6, 201);
			this.listBox2.Name = "listBox2";
			this.listBox2.Size = new System.Drawing.Size(122, 82);
			this.listBox2.TabIndex = 22;
			// 
			// label14
			// 
			this.label14.Location = new System.Drawing.Point(8, 181);
			this.label14.Name = "label14";
			this.label14.Size = new System.Drawing.Size(120, 18);
			this.label14.TabIndex = 21;
			this.label14.Text = "API Version:";
			// 
			// label15
			// 
			this.label15.Location = new System.Drawing.Point(7, 21);
			this.label15.Name = "label15";
			this.label15.Size = new System.Drawing.Size(105, 18);
			this.label15.TabIndex = 19;
			this.label15.Text = "Browser:";
			// 
			// MainForm
			// 
			this.AutoScaleDimensions = new System.Drawing.SizeF(6F, 13F);
			this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
			this.ClientSize = new System.Drawing.Size(653, 687);
			this.ControlBox = false;
			this.Controls.Add(this.groupBox4);
			this.Controls.Add(this.rigStatusStatic);
			this.Controls.Add(this.updateRigStatusBtn);
			this.Controls.Add(this.groupBox3);
			this.Controls.Add(this.localInifilePath);
			this.Controls.Add(this.iniFilePath);
			this.Controls.Add(this.stopButton);
			this.Controls.Add(this.testOptionsGroupBox);
			this.Controls.Add(this.Paths);
			this.Controls.Add(this.groupBox2);
			this.Controls.Add(this.groupBox1);
			this.Controls.Add(this.cancelButton);
			this.Controls.Add(this.okButton);
			this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
			this.MaximizeBox = false;
			this.MinimizeBox = false;
			this.Name = "MainForm";
			this.Text = "EnvSetup";
			this.Load += new System.EventHandler(this.MainFormLoad);
			this.groupBox1.ResumeLayout(false);
			this.groupBox1.PerformLayout();
			this.groupBox2.ResumeLayout(false);
			this.groupBox2.PerformLayout();
			this.Paths.ResumeLayout(false);
			this.Paths.PerformLayout();
			this.testOptionsGroupBox.ResumeLayout(false);
			this.groupBox3.ResumeLayout(false);
			this.groupBox3.PerformLayout();
			this.groupBox4.ResumeLayout(false);
			this.ResumeLayout(false);
		}
		private System.Windows.Forms.TextBox opsServerTextBox;
		private System.Windows.Forms.Label label10;
		private System.Windows.Forms.TextBox thinApiServerTextBox;
		private System.Windows.Forms.TextBox thinApiServerPortTextBox;
		private System.Windows.Forms.ComboBox apiStyleComboBox;
		private System.Windows.Forms.Label label15;
		private System.Windows.Forms.Label label14;
		private System.Windows.Forms.ListBox listBox2;
		private System.Windows.Forms.ComboBox browserComboBox;
		private System.Windows.Forms.GroupBox groupBox4;
		private System.Windows.Forms.Label TCWebServerLabel;
		
		private System.Windows.Forms.Label rigStatusStatic;
		private System.Windows.Forms.Button updateRigStatusBtn;
		private System.Windows.Forms.TextBox REPOServerTextBox;
		private System.Windows.Forms.Label REPOServerLabel;
		private System.Windows.Forms.TextBox RigMgrIDTextbox;
		private System.Windows.Forms.TextBox REFEEDtextBox;
		private System.Windows.Forms.Label REFEEDLabel;
		private System.Windows.Forms.TextBox passwordResetURLTextBox;
		private System.Windows.Forms.Label ncmServerLabel;
		private System.Windows.Forms.Label dsmServerLabel;
		private System.Windows.Forms.TextBox DSMServerTextBox;
		private System.Windows.Forms.TextBox NCMServerTextBox;
		private System.Windows.Forms.CheckBox forcePyCOMRefresh;
		private System.Windows.Forms.CheckBox traceCollectorCheckBox;
		private System.Windows.Forms.ToolTip testNotificationsCheckBoxToolTip;
		private System.Windows.Forms.ToolTip validateSWXMLCheckBoxToolTip;
		private System.Windows.Forms.ToolTip purgeDealsCheckBoxToolTip;
		private System.Windows.Forms.Label label9;
		private System.Windows.Forms.TextBox clientPathGUITextBox;
		private System.Windows.Forms.TextBox clientPathAPITextBox;
		private System.Windows.Forms.Label label8;
		private System.Windows.Forms.Label label7;
		private System.Windows.Forms.ListBox listBox1;
		private System.Windows.Forms.Label label6;
		private System.Windows.Forms.Label label5;
		private System.Windows.Forms.ComboBox bitsAPICombo;
		private System.Windows.Forms.Label label4;
		private System.Windows.Forms.TextBox fullAPIClientPath;
		private System.Windows.Forms.ComboBox APIClientVersioncombo;
		private System.Windows.Forms.GroupBox groupBox3;
		private System.Windows.Forms.TextBox fullGUIClientPath;
		private System.Windows.Forms.ComboBox GUIClientVersioncombo;
		private System.Windows.Forms.Label numberBitsGUI;
		private System.Windows.Forms.ComboBox bitsGUICombo;
		private System.Windows.Forms.Label fullGUIClientPathedit;
		private System.Windows.Forms.CheckBox isCustomerFacingCheckbox;
		private System.Windows.Forms.CheckBox breakOnExceptionCheckBox;
		private System.Windows.Forms.CheckBox purgeDealsCheckBox;
		private System.Windows.Forms.ComboBox testAreaComboBox;
		private System.Windows.Forms.Label label3;
		private System.Windows.Forms.Label localInifilePath;
		private System.Windows.Forms.Label pathsTestResultLabel;
		private System.Windows.Forms.TextBox testResultPathTextBox;
		private System.Windows.Forms.Button button1;
		private System.Windows.Forms.Label PCNameLabel;
		private System.Windows.Forms.TextBox pcNameTextBox;
		private System.Windows.Forms.Label label2;
		private System.Windows.Forms.Label iniFilePath;
		private System.Windows.Forms.Label TestSuiteNameLabel;
		private System.Windows.Forms.ComboBox TestSuiteComboBox;
		private System.Windows.Forms.Label label1;
		private System.Windows.Forms.ListBox selectedAPIClientVersionsListBox;
		private System.Windows.Forms.CheckBox testNotificationsCheckBox;
		private System.Windows.Forms.CheckBox validateSWXMLCheckBox;
		private System.Windows.Forms.Label perforceBranchLabel;
		private System.Windows.Forms.TextBox perforceBranchTextBox;
		private System.Windows.Forms.GroupBox Paths;
		private System.Windows.Forms.Label pathsBasePathLabel;
		private System.Windows.Forms.Label SelectedVersions;
		private System.Windows.Forms.Button stopButton;
		private System.Windows.Forms.CheckBox killClientsCheckBox;
		private System.Windows.Forms.GroupBox testOptionsGroupBox;
		private System.Windows.Forms.TextBox dbgLogPathTextBox;
		private System.Windows.Forms.Button okButton;
		private System.Windows.Forms.Button cancelButton;
		private System.Windows.Forms.TextBox tunnelCertTextBox;
		private System.Windows.Forms.TextBox tmsTunnelServerTextBox;
		private System.Windows.Forms.TextBox webServerTextBox;
		private System.Windows.Forms.TextBox mtmServerTextBox;
		private System.Windows.Forms.TextBox tcWebServerTextBox;
		private System.Windows.Forms.TextBox tmsPortTextBox;
		private System.Windows.Forms.TextBox tmsServerTextBox;
		private System.Windows.Forms.TextBox databaseVersionTextBox;
		private System.Windows.Forms.Label tunnelCertLabel;
		private System.Windows.Forms.Label tmsTunnelServerLabel;
		private System.Windows.Forms.Label webServerLabel;
		private System.Windows.Forms.Label mtmServerLabel;
		private System.Windows.Forms.Label tmsPortLabel;
		private System.Windows.Forms.Label tmsServerLabel;
		private System.Windows.Forms.Label databaseVersionLabel;
		private System.Windows.Forms.Label databaseLabel;
		private System.Windows.Forms.TextBox databaseTextBox;
		private System.Windows.Forms.GroupBox groupBox2;
		private System.Windows.Forms.ComboBox platformComboBox;
		private System.Windows.Forms.ComboBox serverVersionComboBox;
		private System.Windows.Forms.GroupBox groupBox1;
		
		void MainFormLoad(object sender, System.EventArgs e)
		{
			
		}
	}
}
