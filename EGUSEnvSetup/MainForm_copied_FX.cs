/*
 * Created by SharpDevelop.
 * User: robot
 * Date: 01/09/2010
 * Time: 13:21
 * 
 * To change this template use Tools | Options | Coding | Edit Standard Headers.
 */
namespace FXEnvSetup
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
			this.okButton = new System.Windows.Forms.Button();
			this.cancelButton = new System.Windows.Forms.Button();
			this.groupBox1 = new System.Windows.Forms.GroupBox();
			this.Database = new System.Windows.Forms.Label();
			this.DatabaseTextBox = new System.Windows.Forms.TextBox();
			this.fxstandardFIXAddressTextBox = new System.Windows.Forms.TextBox();
			this.fxstandardFIXAddress = new System.Windows.Forms.Label();
			this.fxserviceComboBox = new System.Windows.Forms.ComboBox();
			this.fxoeAPIAddressTextBox = new System.Windows.Forms.TextBox();
			this.fxoeUIAddressTextBox = new System.Windows.Forms.TextBox();
			this.fxoeServerAddressTextBox = new System.Windows.Forms.TextBox();
			this.fxoeAPIAddress = new System.Windows.Forms.Label();
			this.fxoeUIAddress = new System.Windows.Forms.Label();
			this.fxoeServerAddress = new System.Windows.Forms.Label();
			this.fxbaServerAddressTextBox = new System.Windows.Forms.TextBox();
			this.fxbaServerAddress = new System.Windows.Forms.Label();
			this.mqSetupFileTextBox = new System.Windows.Forms.TextBox();
			this.label4 = new System.Windows.Forms.Label();
			this.fxbaAPIAddressTextBox = new System.Windows.Forms.TextBox();
			this.fxbaAPIAddress = new System.Windows.Forms.Label();
			this.fxbaUIAddress = new System.Windows.Forms.Label();
			this.fxbaUIAddressTextBox = new System.Windows.Forms.TextBox();
			this.serverVersionComboBox = new System.Windows.Forms.ComboBox();
			this.platformComboBox = new System.Windows.Forms.ComboBox();
			this.browserComboBox = new System.Windows.Forms.ComboBox();
			this.label15 = new System.Windows.Forms.Label();
			this.isCustomerFacingCheckbox = new System.Windows.Forms.CheckBox();
			this.Paths = new System.Windows.Forms.GroupBox();
			this.testAreaComboBox = new System.Windows.Forms.ComboBox();
			this.label3 = new System.Windows.Forms.Label();
			this.button1 = new System.Windows.Forms.Button();
			this.pcNameTextBox = new System.Windows.Forms.TextBox();
			this.PCNameLabel = new System.Windows.Forms.Label();
			this.TestSuiteComboBox = new System.Windows.Forms.ComboBox();
			this.TestSuiteNameLabel = new System.Windows.Forms.Label();
			this.pathsBasePathLabel = new System.Windows.Forms.Label();
			this.dbgLogPathTextBox = new System.Windows.Forms.TextBox();
			this.stopButton = new System.Windows.Forms.Button();
			this.iniFilePath = new System.Windows.Forms.Label();
			this.localInifilePath = new System.Windows.Forms.Label();
			this.groupBox1.SuspendLayout();
			this.Paths.SuspendLayout();
			this.SuspendLayout();
			// 
			// okButton
			// 
			this.okButton.DialogResult = System.Windows.Forms.DialogResult.OK;
			this.okButton.Location = new System.Drawing.Point(128, 499);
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
			this.cancelButton.Location = new System.Drawing.Point(239, 499);
			this.cancelButton.Name = "cancelButton";
			this.cancelButton.Size = new System.Drawing.Size(111, 23);
			this.cancelButton.TabIndex = 2;
			this.cancelButton.Text = "Cancel";
			this.cancelButton.UseVisualStyleBackColor = true;
			this.cancelButton.Click += new System.EventHandler(this.btn_Cancel);
			// 
			// groupBox1
			// 
			this.groupBox1.Controls.Add(this.Database);
			this.groupBox1.Controls.Add(this.DatabaseTextBox);
			this.groupBox1.Controls.Add(this.fxstandardFIXAddressTextBox);
			this.groupBox1.Controls.Add(this.fxstandardFIXAddress);
			this.groupBox1.Controls.Add(this.fxserviceComboBox);
			this.groupBox1.Controls.Add(this.fxoeAPIAddressTextBox);
			this.groupBox1.Controls.Add(this.fxoeUIAddressTextBox);
			this.groupBox1.Controls.Add(this.fxoeServerAddressTextBox);
			this.groupBox1.Controls.Add(this.fxoeAPIAddress);
			this.groupBox1.Controls.Add(this.fxoeUIAddress);
			this.groupBox1.Controls.Add(this.fxoeServerAddress);
			this.groupBox1.Controls.Add(this.fxbaServerAddressTextBox);
			this.groupBox1.Controls.Add(this.fxbaServerAddress);
			this.groupBox1.Controls.Add(this.mqSetupFileTextBox);
			this.groupBox1.Controls.Add(this.label4);
			this.groupBox1.Controls.Add(this.fxbaAPIAddressTextBox);
			this.groupBox1.Controls.Add(this.fxbaAPIAddress);
			this.groupBox1.Controls.Add(this.fxbaUIAddress);
			this.groupBox1.Controls.Add(this.fxbaUIAddressTextBox);
			this.groupBox1.Controls.Add(this.serverVersionComboBox);
			this.groupBox1.Controls.Add(this.platformComboBox);
			this.groupBox1.Location = new System.Drawing.Point(4, 1);
			this.groupBox1.Name = "groupBox1";
			this.groupBox1.Size = new System.Drawing.Size(644, 294);
			this.groupBox1.TabIndex = 100;
			this.groupBox1.TabStop = false;
			this.groupBox1.Text = "Environment Configuration";
			// 
			// Database
			// 
			this.Database.Location = new System.Drawing.Point(38, 256);
			this.Database.Name = "Database";
			this.Database.Size = new System.Drawing.Size(105, 18);
			this.Database.TabIndex = 322;
			this.Database.Text = "Database:";
			// 
			// DatabaseTextBox
			// 
			this.DatabaseTextBox.Location = new System.Drawing.Point(159, 256);
			this.DatabaseTextBox.Name = "DatabaseTextBox";
			this.DatabaseTextBox.Size = new System.Drawing.Size(427, 20);
			this.DatabaseTextBox.TabIndex = 321;
			this.DatabaseTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// fxstandardFIXAddressTextBox
			// 
			this.fxstandardFIXAddressTextBox.Location = new System.Drawing.Point(159, 204);
			this.fxstandardFIXAddressTextBox.Name = "fxstandardFIXAddressTextBox";
			this.fxstandardFIXAddressTextBox.Size = new System.Drawing.Size(427, 20);
			this.fxstandardFIXAddressTextBox.TabIndex = 320;
			this.fxstandardFIXAddressTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// fxstandardFIXAddress
			// 
			this.fxstandardFIXAddress.Location = new System.Drawing.Point(38, 204);
			this.fxstandardFIXAddress.Name = "fxstandardFIXAddress";
			this.fxstandardFIXAddress.Size = new System.Drawing.Size(113, 18);
			this.fxstandardFIXAddress.TabIndex = 319;
			this.fxstandardFIXAddress.Text = "FX-FIX Address:";
			// 
			// fxserviceComboBox
			// 
			this.fxserviceComboBox.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
			this.fxserviceComboBox.FormattingEnabled = true;
			this.fxserviceComboBox.Location = new System.Drawing.Point(394, 19);
			this.fxserviceComboBox.Name = "fxserviceComboBox";
			this.fxserviceComboBox.Size = new System.Drawing.Size(121, 21);
			this.fxserviceComboBox.TabIndex = 318;
			this.fxserviceComboBox.TextChanged += new System.EventHandler(this.SelectFXServiceCombo);
			// 
			// fxoeAPIAddressTextBox
			// 
			this.fxoeAPIAddressTextBox.Location = new System.Drawing.Point(159, 178);
			this.fxoeAPIAddressTextBox.Name = "fxoeAPIAddressTextBox";
			this.fxoeAPIAddressTextBox.Size = new System.Drawing.Size(427, 20);
			this.fxoeAPIAddressTextBox.TabIndex = 317;
			this.fxoeAPIAddressTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// fxoeUIAddressTextBox
			// 
			this.fxoeUIAddressTextBox.Location = new System.Drawing.Point(159, 152);
			this.fxoeUIAddressTextBox.Name = "fxoeUIAddressTextBox";
			this.fxoeUIAddressTextBox.Size = new System.Drawing.Size(427, 20);
			this.fxoeUIAddressTextBox.TabIndex = 316;
			this.fxoeUIAddressTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// fxoeServerAddressTextBox
			// 
			this.fxoeServerAddressTextBox.Location = new System.Drawing.Point(159, 126);
			this.fxoeServerAddressTextBox.Name = "fxoeServerAddressTextBox";
			this.fxoeServerAddressTextBox.Size = new System.Drawing.Size(427, 20);
			this.fxoeServerAddressTextBox.TabIndex = 315;
			this.fxoeServerAddressTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// fxoeAPIAddress
			// 
			this.fxoeAPIAddress.Location = new System.Drawing.Point(37, 181);
			this.fxoeAPIAddress.Name = "fxoeAPIAddress";
			this.fxoeAPIAddress.Size = new System.Drawing.Size(114, 18);
			this.fxoeAPIAddress.TabIndex = 314;
			this.fxoeAPIAddress.Text = "FX-OE API Address:";
			// 
			// fxoeUIAddress
			// 
			this.fxoeUIAddress.Location = new System.Drawing.Point(37, 155);
			this.fxoeUIAddress.Name = "fxoeUIAddress";
			this.fxoeUIAddress.Size = new System.Drawing.Size(119, 17);
			this.fxoeUIAddress.TabIndex = 313;
			this.fxoeUIAddress.Text = "FX-OE UI Address:";
			// 
			// fxoeServerAddress
			// 
			this.fxoeServerAddress.Location = new System.Drawing.Point(37, 129);
			this.fxoeServerAddress.Name = "fxoeServerAddress";
			this.fxoeServerAddress.Size = new System.Drawing.Size(119, 17);
			this.fxoeServerAddress.TabIndex = 312;
			this.fxoeServerAddress.Text = "FX-OE Server Address:";
			this.fxoeServerAddress.Click += new System.EventHandler(this.FxoeServerAddressClick);
			// 
			// fxbaServerAddressTextBox
			// 
			this.fxbaServerAddressTextBox.Location = new System.Drawing.Point(157, 48);
			this.fxbaServerAddressTextBox.Name = "fxbaServerAddressTextBox";
			this.fxbaServerAddressTextBox.Size = new System.Drawing.Size(427, 20);
			this.fxbaServerAddressTextBox.TabIndex = 311;
			this.fxbaServerAddressTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// fxbaServerAddress
			// 
			this.fxbaServerAddress.Location = new System.Drawing.Point(37, 51);
			this.fxbaServerAddress.Name = "fxbaServerAddress";
			this.fxbaServerAddress.Size = new System.Drawing.Size(119, 17);
			this.fxbaServerAddress.TabIndex = 310;
			this.fxbaServerAddress.Text = "FX-BA Server Address:";
			// 
			// mqSetupFileTextBox
			// 
			this.mqSetupFileTextBox.Location = new System.Drawing.Point(159, 230);
			this.mqSetupFileTextBox.Name = "mqSetupFileTextBox";
			this.mqSetupFileTextBox.Size = new System.Drawing.Size(427, 20);
			this.mqSetupFileTextBox.TabIndex = 309;
			this.mqSetupFileTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// label4
			// 
			this.label4.Location = new System.Drawing.Point(38, 230);
			this.label4.Name = "label4";
			this.label4.Size = new System.Drawing.Size(105, 18);
			this.label4.TabIndex = 308;
			this.label4.Text = "MQ Setup File:";
			// 
			// fxbaAPIAddressTextBox
			// 
			this.fxbaAPIAddressTextBox.Location = new System.Drawing.Point(158, 100);
			this.fxbaAPIAddressTextBox.Name = "fxbaAPIAddressTextBox";
			this.fxbaAPIAddressTextBox.Size = new System.Drawing.Size(427, 20);
			this.fxbaAPIAddressTextBox.TabIndex = 305;
			this.fxbaAPIAddressTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// fxbaAPIAddress
			// 
			this.fxbaAPIAddress.Location = new System.Drawing.Point(37, 103);
			this.fxbaAPIAddress.Name = "fxbaAPIAddress";
			this.fxbaAPIAddress.Size = new System.Drawing.Size(114, 18);
			this.fxbaAPIAddress.TabIndex = 304;
			this.fxbaAPIAddress.Text = "FX-BA API Address:";
			// 
			// fxbaUIAddress
			// 
			this.fxbaUIAddress.Location = new System.Drawing.Point(37, 77);
			this.fxbaUIAddress.Name = "fxbaUIAddress";
			this.fxbaUIAddress.Size = new System.Drawing.Size(119, 17);
			this.fxbaUIAddress.TabIndex = 126;
			this.fxbaUIAddress.Text = "FX-BA UI Address:";
			// 
			// fxbaUIAddressTextBox
			// 
			this.fxbaUIAddressTextBox.Location = new System.Drawing.Point(158, 74);
			this.fxbaUIAddressTextBox.Name = "fxbaUIAddressTextBox";
			this.fxbaUIAddressTextBox.Size = new System.Drawing.Size(427, 20);
			this.fxbaUIAddressTextBox.TabIndex = 127;
			this.fxbaUIAddressTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// serverVersionComboBox
			// 
			this.serverVersionComboBox.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
			this.serverVersionComboBox.FormattingEnabled = true;
			this.serverVersionComboBox.Location = new System.Drawing.Point(255, 19);
			this.serverVersionComboBox.Name = "serverVersionComboBox";
			this.serverVersionComboBox.Size = new System.Drawing.Size(121, 21);
			this.serverVersionComboBox.TabIndex = 102;
			this.serverVersionComboBox.TextChanged += new System.EventHandler(this.SelectServerVersionCombo);
			// 
			// platformComboBox
			// 
			this.platformComboBox.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
			this.platformComboBox.FormattingEnabled = true;
			this.platformComboBox.Location = new System.Drawing.Point(38, 19);
			this.platformComboBox.Name = "platformComboBox";
			this.platformComboBox.Size = new System.Drawing.Size(197, 21);
			this.platformComboBox.TabIndex = 101;
			this.platformComboBox.TextChanged += new System.EventHandler(this.SelectPlatformCombo);
			// 
			// browserComboBox
			// 
			this.browserComboBox.FormattingEnabled = true;
			this.browserComboBox.Location = new System.Drawing.Point(159, 101);
			this.browserComboBox.Name = "browserComboBox";
			this.browserComboBox.Size = new System.Drawing.Size(218, 21);
			this.browserComboBox.TabIndex = 303;
			this.browserComboBox.TextChanged += new System.EventHandler(this.SelectBrowserCombo);
			// 
			// label15
			// 
			this.label15.Location = new System.Drawing.Point(38, 104);
			this.label15.Name = "label15";
			this.label15.Size = new System.Drawing.Size(100, 16);
			this.label15.TabIndex = 19;
			this.label15.Text = "Browser:";
			// 
			// isCustomerFacingCheckbox
			// 
			this.isCustomerFacingCheckbox.Location = new System.Drawing.Point(382, 499);
			this.isCustomerFacingCheckbox.Name = "isCustomerFacingCheckbox";
			this.isCustomerFacingCheckbox.Size = new System.Drawing.Size(16, 20);
			this.isCustomerFacingCheckbox.TabIndex = 113;
			this.isCustomerFacingCheckbox.TabStop = false;
			this.isCustomerFacingCheckbox.UseVisualStyleBackColor = true;
			this.isCustomerFacingCheckbox.Visible = false;
			// 
			// Paths
			// 
			this.Paths.Controls.Add(this.testAreaComboBox);
			this.Paths.Controls.Add(this.label3);
			this.Paths.Controls.Add(this.button1);
			this.Paths.Controls.Add(this.pcNameTextBox);
			this.Paths.Controls.Add(this.browserComboBox);
			this.Paths.Controls.Add(this.PCNameLabel);
			this.Paths.Controls.Add(this.TestSuiteComboBox);
			this.Paths.Controls.Add(this.label15);
			this.Paths.Controls.Add(this.TestSuiteNameLabel);
			this.Paths.Controls.Add(this.pathsBasePathLabel);
			this.Paths.Controls.Add(this.dbgLogPathTextBox);
			this.Paths.Location = new System.Drawing.Point(4, 331);
			this.Paths.Name = "Paths";
			this.Paths.Size = new System.Drawing.Size(644, 162);
			this.Paths.TabIndex = 400;
			this.Paths.TabStop = false;
			this.Paths.Text = "Test Configuration";
			// 
			// testAreaComboBox
			// 
			this.testAreaComboBox.ForeColor = System.Drawing.SystemColors.WindowText;
			this.testAreaComboBox.FormattingEnabled = true;
			this.testAreaComboBox.Location = new System.Drawing.Point(158, 17);
			this.testAreaComboBox.Name = "testAreaComboBox";
			this.testAreaComboBox.Size = new System.Drawing.Size(187, 21);
			this.testAreaComboBox.TabIndex = 401;
			this.testAreaComboBox.TextChanged += new System.EventHandler(this.SelectTestAreaCombo);
			// 
			// label3
			// 
			this.label3.Location = new System.Drawing.Point(37, 20);
			this.label3.Name = "label3";
			this.label3.Size = new System.Drawing.Size(100, 16);
			this.label3.TabIndex = 28;
			this.label3.Text = "Test Environment:";
			// 
			// button1
			// 
			this.button1.Location = new System.Drawing.Point(420, 127);
			this.button1.Name = "button1";
			this.button1.Size = new System.Drawing.Size(128, 23);
			this.button1.TabIndex = 406;
			this.button1.Text = "Get Current PC Name";
			this.button1.UseVisualStyleBackColor = true;
			this.button1.Click += new System.EventHandler(this.btn_GetCurrentPCName);
			// 
			// pcNameTextBox
			// 
			this.pcNameTextBox.Location = new System.Drawing.Point(159, 129);
			this.pcNameTextBox.Name = "pcNameTextBox";
			this.pcNameTextBox.Size = new System.Drawing.Size(187, 20);
			this.pcNameTextBox.TabIndex = 405;
			this.pcNameTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// PCNameLabel
			// 
			this.PCNameLabel.Location = new System.Drawing.Point(38, 131);
			this.PCNameLabel.Name = "PCNameLabel";
			this.PCNameLabel.Size = new System.Drawing.Size(100, 16);
			this.PCNameLabel.TabIndex = 23;
			this.PCNameLabel.Text = "PC Name:";
			// 
			// TestSuiteComboBox
			// 
			this.TestSuiteComboBox.FormattingEnabled = true;
			this.TestSuiteComboBox.Location = new System.Drawing.Point(158, 74);
			this.TestSuiteComboBox.Name = "TestSuiteComboBox";
			this.TestSuiteComboBox.Size = new System.Drawing.Size(427, 21);
			this.TestSuiteComboBox.TabIndex = 404;
			this.TestSuiteComboBox.TextChanged += new System.EventHandler(this.reload_TestSuiteName);
			// 
			// TestSuiteNameLabel
			// 
			this.TestSuiteNameLabel.Location = new System.Drawing.Point(38, 77);
			this.TestSuiteNameLabel.Name = "TestSuiteNameLabel";
			this.TestSuiteNameLabel.Size = new System.Drawing.Size(100, 16);
			this.TestSuiteNameLabel.TabIndex = 21;
			this.TestSuiteNameLabel.Text = "Test Suite:";
			// 
			// pathsBasePathLabel
			// 
			this.pathsBasePathLabel.Location = new System.Drawing.Point(37, 47);
			this.pathsBasePathLabel.Name = "pathsBasePathLabel";
			this.pathsBasePathLabel.Size = new System.Drawing.Size(100, 16);
			this.pathsBasePathLabel.TabIndex = 1;
			this.pathsBasePathLabel.Text = "Test Base Path:";
			// 
			// dbgLogPathTextBox
			// 
			this.dbgLogPathTextBox.Location = new System.Drawing.Point(158, 45);
			this.dbgLogPathTextBox.Name = "dbgLogPathTextBox";
			this.dbgLogPathTextBox.Size = new System.Drawing.Size(427, 20);
			this.dbgLogPathTextBox.TabIndex = 402;
			this.dbgLogPathTextBox.TextChanged += new System.EventHandler(this.reload_TestBasePath);
			// 
			// stopButton
			// 
			this.stopButton.Location = new System.Drawing.Point(424, 499);
			this.stopButton.Name = "stopButton";
			this.stopButton.Size = new System.Drawing.Size(128, 23);
			this.stopButton.TabIndex = 0;
			this.stopButton.Text = "Stop Countdown";
			this.stopButton.UseVisualStyleBackColor = true;
			this.stopButton.Click += new System.EventHandler(this.btn_Stop);
			// 
			// iniFilePath
			// 
			this.iniFilePath.Location = new System.Drawing.Point(4, 525);
			this.iniFilePath.Name = "iniFilePath";
			this.iniFilePath.Size = new System.Drawing.Size(310, 18);
			this.iniFilePath.TabIndex = 6;
			// 
			// localInifilePath
			// 
			this.localInifilePath.Location = new System.Drawing.Point(338, 525);
			this.localInifilePath.Name = "localInifilePath";
			this.localInifilePath.RightToLeft = System.Windows.Forms.RightToLeft.Yes;
			this.localInifilePath.Size = new System.Drawing.Size(310, 18);
			this.localInifilePath.TabIndex = 7;
			// 
			// MainForm
			// 
			this.AutoScaleDimensions = new System.Drawing.SizeF(6F, 13F);
			this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
			this.ClientSize = new System.Drawing.Size(672, 552);
			this.ControlBox = false;
			this.Controls.Add(this.localInifilePath);
			this.Controls.Add(this.iniFilePath);
			this.Controls.Add(this.stopButton);
			this.Controls.Add(this.Paths);
			this.Controls.Add(this.groupBox1);
			this.Controls.Add(this.cancelButton);
			this.Controls.Add(this.okButton);
			this.Controls.Add(this.isCustomerFacingCheckbox);
			this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
			this.MaximizeBox = false;
			this.MinimizeBox = false;
			this.Name = "MainForm";
			this.Text = "FXEnvSetup";
			this.Load += new System.EventHandler(this.MainFormLoad);
			this.groupBox1.ResumeLayout(false);
			this.groupBox1.PerformLayout();
			this.Paths.ResumeLayout(false);
			this.Paths.PerformLayout();
			this.ResumeLayout(false);
		}
		private System.Windows.Forms.Label Database;
		private System.Windows.Forms.TextBox DatabaseTextBox;
		private System.Windows.Forms.Label fxstandardFIXAddress;
		private System.Windows.Forms.TextBox fxstandardFIXAddressTextBox;
		private System.Windows.Forms.ComboBox fxserviceComboBox;
		private System.Windows.Forms.Label fxbaUIAddress;
		private System.Windows.Forms.Label fxbaAPIAddress;
		private System.Windows.Forms.TextBox fxbaUIAddressTextBox;
		private System.Windows.Forms.TextBox fxbaServerAddressTextBox;
		private System.Windows.Forms.Label fxbaServerAddress;
		private System.Windows.Forms.TextBox fxbaAPIAddressTextBox;
		private System.Windows.Forms.Label fxoeServerAddress;
		private System.Windows.Forms.Label fxoeUIAddress;
		private System.Windows.Forms.Label fxoeAPIAddress;
		private System.Windows.Forms.TextBox fxoeServerAddressTextBox;
		private System.Windows.Forms.TextBox fxoeUIAddressTextBox;
		private System.Windows.Forms.TextBox fxoeAPIAddressTextBox;
		private System.Windows.Forms.Label label4;
		private System.Windows.Forms.TextBox mqSetupFileTextBox;
		private System.Windows.Forms.Label label15;
		private System.Windows.Forms.ComboBox browserComboBox;
		
		private System.Windows.Forms.CheckBox isCustomerFacingCheckbox;
		private System.Windows.Forms.ComboBox testAreaComboBox;
		private System.Windows.Forms.Label label3;
		private System.Windows.Forms.Label localInifilePath;
		private System.Windows.Forms.Button button1;
		private System.Windows.Forms.Label PCNameLabel;
		private System.Windows.Forms.TextBox pcNameTextBox;
		private System.Windows.Forms.Label iniFilePath;
		private System.Windows.Forms.Label TestSuiteNameLabel;
		private System.Windows.Forms.ComboBox TestSuiteComboBox;
		private System.Windows.Forms.GroupBox Paths;
		private System.Windows.Forms.Label pathsBasePathLabel;
		private System.Windows.Forms.Button stopButton;
		private System.Windows.Forms.TextBox dbgLogPathTextBox;
		private System.Windows.Forms.Button okButton;
		private System.Windows.Forms.Button cancelButton;
		private System.Windows.Forms.ComboBox platformComboBox;
		private System.Windows.Forms.ComboBox serverVersionComboBox;
		private System.Windows.Forms.GroupBox groupBox1;
		
		void MainFormLoad(object sender, System.EventArgs e)
		{
			
		}
	}
}
