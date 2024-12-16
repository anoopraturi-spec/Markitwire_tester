/*
 * Created by SharpDevelop.
 * User: SSwannell
 * Date: 12/12/2010
 * Time: 23:31
 * 
 * To change this template use Tools | Options | Coding | Edit Standard Headers.
 */
namespace QTP_ORBuilder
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
			this.groupBox1 = new System.Windows.Forms.GroupBox();
			this.label6 = new System.Windows.Forms.Label();
			this.DriveValue = new System.Windows.Forms.ComboBox();
			this.label5 = new System.Windows.Forms.Label();
			this.label2 = new System.Windows.Forms.Label();
			this.label1 = new System.Windows.Forms.Label();
			this.perforcePath = new System.Windows.Forms.TextBox();
			this.AddToPerforce = new System.Windows.Forms.CheckBox();
			this.GenerateQTPORFiles = new System.Windows.Forms.CheckBox();
			this.GenerateXMLFiles = new System.Windows.Forms.CheckBox();
			this.ExcelFileLocation = new System.Windows.Forms.TextBox();
			this.ImportTemplateFiles = new System.Windows.Forms.CheckBox();
			this.templateFileLocation = new System.Windows.Forms.TextBox();
			this.ExtractTemplateFiles = new System.Windows.Forms.CheckBox();
			this.ServerBuild = new System.Windows.Forms.TextBox();
			this.label4 = new System.Windows.Forms.Label();
			this.ServerVersionValue = new System.Windows.Forms.ComboBox();
			this.ORFileLocationValue = new System.Windows.Forms.TextBox();
			this.XMLFileLocationValue = new System.Windows.Forms.TextBox();
			this.label3 = new System.Windows.Forms.Label();
			this.okbutton = new System.Windows.Forms.Button();
			this.cancelbutton = new System.Windows.Forms.Button();
			this.groupBox1.SuspendLayout();
			this.SuspendLayout();
			// 
			// groupBox1
			// 
			this.groupBox1.Controls.Add(this.label6);
			this.groupBox1.Controls.Add(this.DriveValue);
			this.groupBox1.Controls.Add(this.label5);
			this.groupBox1.Controls.Add(this.label2);
			this.groupBox1.Controls.Add(this.label1);
			this.groupBox1.Controls.Add(this.perforcePath);
			this.groupBox1.Controls.Add(this.AddToPerforce);
			this.groupBox1.Controls.Add(this.GenerateQTPORFiles);
			this.groupBox1.Controls.Add(this.GenerateXMLFiles);
			this.groupBox1.Controls.Add(this.ExcelFileLocation);
			this.groupBox1.Controls.Add(this.ImportTemplateFiles);
			this.groupBox1.Controls.Add(this.templateFileLocation);
			this.groupBox1.Controls.Add(this.ExtractTemplateFiles);
			this.groupBox1.Controls.Add(this.ServerBuild);
			this.groupBox1.Controls.Add(this.label4);
			this.groupBox1.Controls.Add(this.ServerVersionValue);
			this.groupBox1.Controls.Add(this.ORFileLocationValue);
			this.groupBox1.Controls.Add(this.XMLFileLocationValue);
			this.groupBox1.Controls.Add(this.label3);
			this.groupBox1.Location = new System.Drawing.Point(2, 2);
			this.groupBox1.Name = "groupBox1";
			this.groupBox1.Size = new System.Drawing.Size(680, 229);
			this.groupBox1.TabIndex = 0;
			this.groupBox1.TabStop = false;
			this.groupBox1.Text = "Object Repository Details";
			// 
			// label6
			// 
			this.label6.Location = new System.Drawing.Point(634, 25);
			this.label6.Name = "label6";
			this.label6.Size = new System.Drawing.Size(37, 18);
			this.label6.TabIndex = 20;
			this.label6.Text = "Drive";
			// 
			// DriveValue
			// 
			this.DriveValue.FormattingEnabled = true;
			this.DriveValue.Location = new System.Drawing.Point(587, 21);
			this.DriveValue.Name = "DriveValue";
			this.DriveValue.Size = new System.Drawing.Size(41, 21);
			this.DriveValue.TabIndex = 19;
			this.DriveValue.TextChanged += new System.EventHandler(this.DriveChanged);
			// 
			// label5
			// 
			this.label5.Location = new System.Drawing.Point(526, 25);
			this.label5.Name = "label5";
			this.label5.Size = new System.Drawing.Size(55, 18);
			this.label5.TabIndex = 18;
			this.label5.Text = "Location:";
			// 
			// label2
			// 
			this.label2.Location = new System.Drawing.Point(236, 24);
			this.label2.Name = "label2";
			this.label2.Size = new System.Drawing.Size(50, 16);
			this.label2.TabIndex = 17;
			this.label2.Text = "E.g. 8_0";
			// 
			// label1
			// 
			this.label1.Location = new System.Drawing.Point(356, 50);
			this.label1.Name = "label1";
			this.label1.Size = new System.Drawing.Size(115, 16);
			this.label1.TabIndex = 16;
			this.label1.Text = "E.g. SW_8_0_103638";
			// 
			// perforcePath
			// 
			this.perforcePath.Enabled = false;
			this.perforcePath.Location = new System.Drawing.Point(185, 197);
			this.perforcePath.Name = "perforcePath";
			this.perforcePath.Size = new System.Drawing.Size(486, 20);
			this.perforcePath.TabIndex = 12;
			// 
			// AddToPerforce
			// 
			this.AddToPerforce.Enabled = false;
			this.AddToPerforce.Location = new System.Drawing.Point(6, 195);
			this.AddToPerforce.Name = "AddToPerforce";
			this.AddToPerforce.Size = new System.Drawing.Size(173, 24);
			this.AddToPerforce.TabIndex = 11;
			this.AddToPerforce.Text = "Add files to Perforce:";
			this.AddToPerforce.UseVisualStyleBackColor = true;
			// 
			// GenerateQTPORFiles
			// 
			this.GenerateQTPORFiles.Location = new System.Drawing.Point(6, 165);
			this.GenerateQTPORFiles.Name = "GenerateQTPORFiles";
			this.GenerateQTPORFiles.Size = new System.Drawing.Size(173, 24);
			this.GenerateQTPORFiles.TabIndex = 9;
			this.GenerateQTPORFiles.Text = "Generate QTP OR files in:";
			this.GenerateQTPORFiles.UseVisualStyleBackColor = true;
			this.GenerateQTPORFiles.VisibleChanged += new System.EventHandler(this.EnableORFileDirectory);
			this.GenerateQTPORFiles.CheckStateChanged += new System.EventHandler(this.EnableORFileDirectory);
			this.GenerateQTPORFiles.CheckedChanged += new System.EventHandler(this.EnableORFileDirectory);
			// 
			// GenerateXMLFiles
			// 
			this.GenerateXMLFiles.Location = new System.Drawing.Point(6, 135);
			this.GenerateXMLFiles.Name = "GenerateXMLFiles";
			this.GenerateXMLFiles.Size = new System.Drawing.Size(173, 24);
			this.GenerateXMLFiles.TabIndex = 7;
			this.GenerateXMLFiles.Text = "Generate XML source files in:";
			this.GenerateXMLFiles.UseVisualStyleBackColor = true;
			this.GenerateXMLFiles.VisibleChanged += new System.EventHandler(this.EnableXMLFileDirectory);
			this.GenerateXMLFiles.CheckStateChanged += new System.EventHandler(this.EnableXMLFileDirectory);
			this.GenerateXMLFiles.CheckedChanged += new System.EventHandler(this.EnableXMLFileDirectory);
			// 
			// ExcelFileLocation
			// 
			this.ExcelFileLocation.Location = new System.Drawing.Point(185, 107);
			this.ExcelFileLocation.Name = "ExcelFileLocation";
			this.ExcelFileLocation.Size = new System.Drawing.Size(486, 20);
			this.ExcelFileLocation.TabIndex = 6;
			// 
			// ImportTemplateFiles
			// 
			this.ImportTemplateFiles.Location = new System.Drawing.Point(6, 105);
			this.ImportTemplateFiles.Name = "ImportTemplateFiles";
			this.ImportTemplateFiles.Size = new System.Drawing.Size(183, 24);
			this.ImportTemplateFiles.TabIndex = 5;
			this.ImportTemplateFiles.Text = "Import template files to Excel file:";
			this.ImportTemplateFiles.UseVisualStyleBackColor = true;
			this.ImportTemplateFiles.VisibleChanged += new System.EventHandler(this.EnableExcelFileDirectory);
			this.ImportTemplateFiles.CheckStateChanged += new System.EventHandler(this.EnableExcelFileDirectory);
			this.ImportTemplateFiles.CheckedChanged += new System.EventHandler(this.EnableExcelFileDirectory);
			// 
			// templateFileLocation
			// 
			this.templateFileLocation.Location = new System.Drawing.Point(185, 77);
			this.templateFileLocation.Name = "templateFileLocation";
			this.templateFileLocation.Size = new System.Drawing.Size(486, 20);
			this.templateFileLocation.TabIndex = 4;
			// 
			// ExtractTemplateFiles
			// 
			this.ExtractTemplateFiles.Location = new System.Drawing.Point(6, 75);
			this.ExtractTemplateFiles.Name = "ExtractTemplateFiles";
			this.ExtractTemplateFiles.Size = new System.Drawing.Size(159, 24);
			this.ExtractTemplateFiles.TabIndex = 3;
			this.ExtractTemplateFiles.Text = "Extract template files to:";
			this.ExtractTemplateFiles.UseVisualStyleBackColor = true;
			this.ExtractTemplateFiles.VisibleChanged += new System.EventHandler(this.EnableTemplateDirectory);
			this.ExtractTemplateFiles.CheckStateChanged += new System.EventHandler(this.EnableTemplateDirectory);
			this.ExtractTemplateFiles.CheckedChanged += new System.EventHandler(this.EnableTemplateDirectory);
			// 
			// ServerBuild
			// 
			this.ServerBuild.Location = new System.Drawing.Point(109, 49);
			this.ServerBuild.Name = "ServerBuild";
			this.ServerBuild.Size = new System.Drawing.Size(241, 20);
			this.ServerBuild.TabIndex = 2;
			this.ServerBuild.TextChanged += new System.EventHandler(this.ServerBuildChanged);
			// 
			// label4
			// 
			this.label4.Location = new System.Drawing.Point(11, 52);
			this.label4.Name = "label4";
			this.label4.Size = new System.Drawing.Size(77, 16);
			this.label4.TabIndex = 6;
			this.label4.Text = "Server Build:";
			// 
			// ServerVersionValue
			// 
			this.ServerVersionValue.FormattingEnabled = true;
			this.ServerVersionValue.Location = new System.Drawing.Point(109, 22);
			this.ServerVersionValue.Name = "ServerVersionValue";
			this.ServerVersionValue.Size = new System.Drawing.Size(121, 21);
			this.ServerVersionValue.TabIndex = 1;
			this.ServerVersionValue.TextChanged += new System.EventHandler(this.ServerVersionChanged);
			// 
			// ORFileLocationValue
			// 
			this.ORFileLocationValue.Location = new System.Drawing.Point(185, 167);
			this.ORFileLocationValue.Name = "ORFileLocationValue";
			this.ORFileLocationValue.Size = new System.Drawing.Size(486, 20);
			this.ORFileLocationValue.TabIndex = 10;
			// 
			// XMLFileLocationValue
			// 
			this.XMLFileLocationValue.Location = new System.Drawing.Point(185, 137);
			this.XMLFileLocationValue.Name = "XMLFileLocationValue";
			this.XMLFileLocationValue.Size = new System.Drawing.Size(486, 20);
			this.XMLFileLocationValue.TabIndex = 8;
			// 
			// label3
			// 
			this.label3.Location = new System.Drawing.Point(10, 25);
			this.label3.Name = "label3";
			this.label3.Size = new System.Drawing.Size(100, 16);
			this.label3.TabIndex = 2;
			this.label3.Text = "Server Version:";
			// 
			// okbutton
			// 
			this.okbutton.Location = new System.Drawing.Point(258, 237);
			this.okbutton.Name = "okbutton";
			this.okbutton.Size = new System.Drawing.Size(75, 23);
			this.okbutton.TabIndex = 13;
			this.okbutton.Text = "OK";
			this.okbutton.UseVisualStyleBackColor = true;
			this.okbutton.Click += new System.EventHandler(this.btn_OK);
			// 
			// cancelbutton
			// 
			this.cancelbutton.Location = new System.Drawing.Point(349, 237);
			this.cancelbutton.Name = "cancelbutton";
			this.cancelbutton.Size = new System.Drawing.Size(75, 23);
			this.cancelbutton.TabIndex = 14;
			this.cancelbutton.Text = "Cancel";
			this.cancelbutton.UseVisualStyleBackColor = true;
			this.cancelbutton.Click += new System.EventHandler(this.btn_Cancel);
			// 
			// MainForm
			// 
			this.AutoScaleDimensions = new System.Drawing.SizeF(6F, 13F);
			this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
			this.ClientSize = new System.Drawing.Size(685, 265);
			this.ControlBox = false;
			this.Controls.Add(this.cancelbutton);
			this.Controls.Add(this.okbutton);
			this.Controls.Add(this.groupBox1);
			this.Name = "MainForm";
			this.Text = "QTP_ORBuilder";
			this.groupBox1.ResumeLayout(false);
			this.groupBox1.PerformLayout();
			this.ResumeLayout(false);
		}
		private System.Windows.Forms.Label label6;
		private System.Windows.Forms.Label label5;
		private System.Windows.Forms.ComboBox DriveValue;
		private System.Windows.Forms.Label label1;
		private System.Windows.Forms.Label label2;
		private System.Windows.Forms.TextBox perforcePath;
		private System.Windows.Forms.CheckBox AddToPerforce;
		private System.Windows.Forms.CheckBox ExtractTemplateFiles;
		private System.Windows.Forms.TextBox templateFileLocation;
		private System.Windows.Forms.CheckBox ImportTemplateFiles;
		private System.Windows.Forms.TextBox ExcelFileLocation;
		private System.Windows.Forms.CheckBox GenerateXMLFiles;
		private System.Windows.Forms.CheckBox GenerateQTPORFiles;
		private System.Windows.Forms.Label label4;
		private System.Windows.Forms.TextBox ServerBuild;
		private System.Windows.Forms.Button okbutton;
		private System.Windows.Forms.Button cancelbutton;
		private System.Windows.Forms.Label label3;
		private System.Windows.Forms.TextBox XMLFileLocationValue;
		private System.Windows.Forms.TextBox ORFileLocationValue;
		private System.Windows.Forms.ComboBox ServerVersionValue;
		private System.Windows.Forms.GroupBox groupBox1;
		
	}
}
