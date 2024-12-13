/*
 * Created by SharpDevelop.
 * User: robot
 * Date: 01/09/2010
 * Time: 13:21
 * 
 * To change this template use Tools | Options | Coding | Edit Standard Headers.
 */
namespace EGUSEnvSetup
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
			this.serverVersionComboBox = new System.Windows.Forms.ComboBox();
			this.platformComboBox = new System.Windows.Forms.ComboBox();
			this.egusUIAddressTextBox = new System.Windows.Forms.TextBox();
			this.egusUIAddressLabel = new System.Windows.Forms.Label();
			this.browserComboBox = new System.Windows.Forms.ComboBox();
			this.label15 = new System.Windows.Forms.Label();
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
			this.okButton.Location = new System.Drawing.Point(128, 278);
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
			this.cancelButton.Location = new System.Drawing.Point(239, 279);
			this.cancelButton.Name = "cancelButton";
			this.cancelButton.Size = new System.Drawing.Size(111, 23);
			this.cancelButton.TabIndex = 2;
			this.cancelButton.Text = "Cancel";
			this.cancelButton.UseVisualStyleBackColor = true;
			this.cancelButton.Click += new System.EventHandler(this.btn_Cancel);
			// 
			// groupBox1
			// 
			this.groupBox1.Controls.Add(this.serverVersionComboBox);
			this.groupBox1.Controls.Add(this.platformComboBox);
			this.groupBox1.Location = new System.Drawing.Point(4, 1);
			this.groupBox1.Name = "groupBox1";
			this.groupBox1.Size = new System.Drawing.Size(644, 62);
			this.groupBox1.TabIndex = 100;
			this.groupBox1.TabStop = false;
			this.groupBox1.Text = "Environment Configuration";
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
			// egusUIAddressTextBox
			// 
			this.egusUIAddressTextBox.Location = new System.Drawing.Point(158, 19);
			this.egusUIAddressTextBox.Name = "egusUIAddressTextBox";
			this.egusUIAddressTextBox.Size = new System.Drawing.Size(427, 20);
			this.egusUIAddressTextBox.TabIndex = 0;
			// 
			// egusUIAddressLabel
			// 
			this.egusUIAddressLabel.Location = new System.Drawing.Point(37, 23);
			this.egusUIAddressLabel.Name = "egusUIAddressLabel";
			this.egusUIAddressLabel.Size = new System.Drawing.Size(100, 16);
			this.egusUIAddressLabel.TabIndex = 23;
			this.egusUIAddressLabel.Text = "EGUS UI Address:";
			// 
			// browserComboBox
			// 
			this.browserComboBox.FormattingEnabled = true;
			this.browserComboBox.Location = new System.Drawing.Point(159, 133);
			this.browserComboBox.Name = "browserComboBox";
			this.browserComboBox.Size = new System.Drawing.Size(218, 21);
			this.browserComboBox.TabIndex = 303;
			this.browserComboBox.TextChanged += new System.EventHandler(this.SelectBrowserCombo);
			// 
			// label15
			// 
			this.label15.Location = new System.Drawing.Point(38, 136);
			this.label15.Name = "label15";
			this.label15.Size = new System.Drawing.Size(100, 16);
			this.label15.TabIndex = 19;
			this.label15.Text = "Browser:";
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
			this.Paths.Controls.Add(this.egusUIAddressLabel);
			this.Paths.Controls.Add(this.egusUIAddressTextBox);
			this.Paths.Location = new System.Drawing.Point(4, 69);
			this.Paths.Name = "Paths";
			this.Paths.Size = new System.Drawing.Size(644, 194);
			this.Paths.TabIndex = 400;
			this.Paths.TabStop = false;
			this.Paths.Text = "Test Configuration";
			// 
			// testAreaComboBox
			// 
			this.testAreaComboBox.ForeColor = System.Drawing.SystemColors.WindowText;
			this.testAreaComboBox.FormattingEnabled = true;
			this.testAreaComboBox.Location = new System.Drawing.Point(158, 49);
			this.testAreaComboBox.Name = "testAreaComboBox";
			this.testAreaComboBox.Size = new System.Drawing.Size(187, 21);
			this.testAreaComboBox.TabIndex = 401;
			this.testAreaComboBox.TextChanged += new System.EventHandler(this.SelectTestAreaCombo);
			// 
			// label3
			// 
			this.label3.Location = new System.Drawing.Point(37, 52);
			this.label3.Name = "label3";
			this.label3.Size = new System.Drawing.Size(100, 16);
			this.label3.TabIndex = 28;
			this.label3.Text = "Test Environment:";
			// 
			// button1
			// 
			this.button1.Location = new System.Drawing.Point(420, 159);
			this.button1.Name = "button1";
			this.button1.Size = new System.Drawing.Size(128, 23);
			this.button1.TabIndex = 406;
			this.button1.Text = "Get Current PC Name";
			this.button1.UseVisualStyleBackColor = true;
			this.button1.Click += new System.EventHandler(this.btn_GetCurrentPCName);
			// 
			// pcNameTextBox
			// 
			this.pcNameTextBox.Location = new System.Drawing.Point(159, 161);
			this.pcNameTextBox.Name = "pcNameTextBox";
			this.pcNameTextBox.Size = new System.Drawing.Size(187, 20);
			this.pcNameTextBox.TabIndex = 405;
			this.pcNameTextBox.TextChanged += new System.EventHandler(this.StopCountdown);
			// 
			// PCNameLabel
			// 
			this.PCNameLabel.Location = new System.Drawing.Point(38, 163);
			this.PCNameLabel.Name = "PCNameLabel";
			this.PCNameLabel.Size = new System.Drawing.Size(100, 16);
			this.PCNameLabel.TabIndex = 23;
			this.PCNameLabel.Text = "PC Name:";
			// 
			// TestSuiteComboBox
			// 
			this.TestSuiteComboBox.FormattingEnabled = true;
			this.TestSuiteComboBox.Location = new System.Drawing.Point(158, 106);
			this.TestSuiteComboBox.Name = "TestSuiteComboBox";
			this.TestSuiteComboBox.Size = new System.Drawing.Size(427, 21);
			this.TestSuiteComboBox.TabIndex = 404;
			this.TestSuiteComboBox.TextChanged += new System.EventHandler(this.reload_TestSuiteName);
			// 
			// TestSuiteNameLabel
			// 
			this.TestSuiteNameLabel.Location = new System.Drawing.Point(38, 109);
			this.TestSuiteNameLabel.Name = "TestSuiteNameLabel";
			this.TestSuiteNameLabel.Size = new System.Drawing.Size(100, 16);
			this.TestSuiteNameLabel.TabIndex = 21;
			this.TestSuiteNameLabel.Text = "Test Suite:";
			// 
			// pathsBasePathLabel
			// 
			this.pathsBasePathLabel.Location = new System.Drawing.Point(37, 79);
			this.pathsBasePathLabel.Name = "pathsBasePathLabel";
			this.pathsBasePathLabel.Size = new System.Drawing.Size(100, 16);
			this.pathsBasePathLabel.TabIndex = 1;
			this.pathsBasePathLabel.Text = "Test Base Path:";
			// 
			// dbgLogPathTextBox
			// 
			this.dbgLogPathTextBox.Location = new System.Drawing.Point(158, 77);
			this.dbgLogPathTextBox.Name = "dbgLogPathTextBox";
			this.dbgLogPathTextBox.Size = new System.Drawing.Size(427, 20);
			this.dbgLogPathTextBox.TabIndex = 402;
			this.dbgLogPathTextBox.TextChanged += new System.EventHandler(this.reload_TestBasePath);
			// 
			// stopButton
			// 
			this.stopButton.Location = new System.Drawing.Point(424, 278);
			this.stopButton.Name = "stopButton";
			this.stopButton.Size = new System.Drawing.Size(128, 23);
			this.stopButton.TabIndex = 0;
			this.stopButton.Text = "Stop Countdown";
			this.stopButton.UseVisualStyleBackColor = true;
			this.stopButton.Click += new System.EventHandler(this.btn_Stop);
			// 
			// iniFilePath
			// 
			this.iniFilePath.Location = new System.Drawing.Point(4, 316);
			this.iniFilePath.Name = "iniFilePath";
			this.iniFilePath.Size = new System.Drawing.Size(293, 18);
			this.iniFilePath.TabIndex = 6;
			// 
			// localInifilePath
			// 
			this.localInifilePath.Location = new System.Drawing.Point(350, 316);
			this.localInifilePath.Name = "localInifilePath";
			this.localInifilePath.RightToLeft = System.Windows.Forms.RightToLeft.Yes;
			this.localInifilePath.Size = new System.Drawing.Size(293, 18);
			this.localInifilePath.TabIndex = 7;
			// 
			// MainForm
			// 
			this.AutoScaleDimensions = new System.Drawing.SizeF(6F, 13F);
			this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
			this.ClientSize = new System.Drawing.Size(655, 341);
			this.ControlBox = false;
			this.Controls.Add(this.localInifilePath);
			this.Controls.Add(this.iniFilePath);
			this.Controls.Add(this.stopButton);
			this.Controls.Add(this.Paths);
			this.Controls.Add(this.groupBox1);
			this.Controls.Add(this.cancelButton);
			this.Controls.Add(this.okButton);
			this.FormBorderStyle = System.Windows.Forms.FormBorderStyle.FixedDialog;
			this.MaximizeBox = false;
			this.MinimizeBox = false;
			this.Name = "MainForm";
			this.Text = "EGUSEnvSetup";
			this.groupBox1.ResumeLayout(false);
			this.Paths.ResumeLayout(false);
			this.Paths.PerformLayout();
			this.ResumeLayout(false);
		}
		private System.Windows.Forms.TextBox egusUIAddressTextBox;
		private System.Windows.Forms.Label egusUIAddressLabel;
		private System.Windows.Forms.Label label15;
		private System.Windows.Forms.ComboBox browserComboBox;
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
	}
}
