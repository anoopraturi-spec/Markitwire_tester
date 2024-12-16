/*
 * Created by SharpDevelop.
 * User: SSwannell
 * Date: 12/12/2010
 * Time: 23:31
 * 
 * To change this template use Tools | Options | Coding | Edit Standard Headers.
 */
using System;
using System.IO;
using System.Collections.Generic;
using System.Drawing;
using System.Windows.Forms;
using System.Configuration;
using System.Collections;
using System.Collections.Specialized;
using System.Xml;
using System.Xml.Linq;

namespace QTP_ORBuilder
{
	/// <summary>
	/// Description of MainForm.
	/// </summary>
	public partial class MainForm : Form
	{
		string configFileName;
			
		public MainForm()
		{
			var arguments = Environment.GetCommandLineArgs();
				
			configFileName = arguments[1];
			
			//
			// The InitializeComponent() call is required for Windows Forms designer support.
			//
			InitializeComponent();
			
			// Populate dialog controls
			DisableOKButton();
			PopulateTemplateDirectory();
			PopulateExcelFileDirectory();
			PopulateXMLDirectory();
			PopulateORDirectory();
			PopulateServerVersionCombo();
			PopulateBuildLocation();
			PopulateServerBuild();
			CanWeEnableOKButton();
			//
			// TODO: Add constructor code after the InitializeComponent() call.
			//
		}
		
#region dialogButtons				
		void btn_Cancel(object sender, EventArgs e)
    	{
			try
			{
				StoreBuildORCancel();
			}
			catch(UnauthorizedAccessException)
			{
				MessageBox.Show("QTP_ORBuilder tried to save the configuration file but was access was denied:\n\n" + configFileName + "\n\nPlease check you have permission to edit the file.");
			}
			
      		Application.Exit();
    	}
		
		void btn_OK(object sender, EventArgs e)
		{
			StoreTemplateDirectory();
			StoreExcelFileDirectory();
			StoreXMLDirectory();
			StoreORDirectory();
			StoreServerVersionCombo();
			StoreServerBuild();
			StoreBuildOR();
			Application.Exit();			
		}
#endregion

#region EventHandlers
		void ServerVersionChanged(object sender, EventArgs e)
    	{
			UserSelectsServerVersion();
			CanWeEnableOKButton();
    	}
		
		void ServerBuildChanged(object sender, EventArgs e)
		{
			UserEntersServerBuild();
			CanWeEnableOKButton();
		}
		
		void DriveChanged(object sender, EventArgs e)
		{
			CanWeEnableOKButton();
			var buildLocation = 
			configFileName = DriveValue.SelectedItem.ToString() + ":\\perforce\\testing\\MarkitWire_QTP\\QTP_ORBuilder\\bin\\Release\\config.xml";
		}
		
		void EnableTemplateDirectory(object sender, EventArgs e)
		{
			if (ExtractTemplateFiles.Checked)
			{
				templateFileLocation.Enabled = true;
			}
			else
			{
				templateFileLocation.Enabled = false;
			}
		}
		
		void EnableExcelFileDirectory(object sender, EventArgs e)
		{
			if (ImportTemplateFiles.Checked)
			{
				ExcelFileLocation.Enabled = true;
			}
			else
			{
				ExcelFileLocation.Enabled = false;
			}
		}
		
		void EnableXMLFileDirectory(object sender, EventArgs e)
		{
			if (GenerateXMLFiles.Checked)
			{
				XMLFileLocationValue.Enabled = true;
			}
			else
			{
				XMLFileLocationValue.Enabled = false;
			}
		}
		
		void EnableORFileDirectory(object sender, EventArgs e)
		{
			if (GenerateQTPORFiles.Checked)
			{
				ORFileLocationValue.Enabled = true;
			}
			else
			{
				ORFileLocationValue.Enabled = false;
			}
		}
#endregion

#region PopulateDialogValues
		void PopulateServerVersionCombo()
		{
			ServerVersionValue.Items.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/serverVersions/serverVersion");
				
			foreach(XmlNode node in nodeList)
				if (!ServerVersionValue.Items.Contains(node.SelectSingleNode("version").InnerText))
					ServerVersionValue.Items.Add(node.SelectSingleNode("version").InnerText);			
		}
		
		void PopulateBuildLocation()
		{
			DriveValue.Items.Add("C");
			DriveValue.Items.Add("N");
		}
		
		void PopulateTemplateDirectory()
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/paths/templateFilesPath");
			
			foreach(XmlNode node in nodeList)
				templateFileLocation.Text = node.SelectSingleNode("location").InnerText;						
		}
		
		void PopulateExcelFileDirectory()
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/paths/excelFilePath");
			
			foreach(XmlNode node in nodeList)
				ExcelFileLocation.Text = node.SelectSingleNode("location").InnerText;						
		}
		
		void PopulateXMLDirectory()
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/paths/xmlPath");
			
			foreach(XmlNode node in nodeList)
				XMLFileLocationValue.Text = node.SelectSingleNode("location").InnerText;						
		}
		
		void PopulateORDirectory()
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/paths/orPath");
			
			foreach(XmlNode node in nodeList)
				ORFileLocationValue.Text = node.SelectSingleNode("location").InnerText;						
		}
		
		void PopulateServerBuild()
		{
			ServerBuild.Text = "";
		}
		
#endregion

#region UserChange
		void UserSelectsServerVersion()
		{
			UpdatePaths();
		}
		
		void UserEntersServerBuild()
		{
			UpdatePaths();
		}
				
		void UpdatePaths()
		{
			string sServerVersion = ServerVersionValue.Text.Replace(".", "_");
			string sServerBuild = ServerBuild.Text;				
			
			// Update Template path
			PopulateTemplateDirectory();
			templateFileLocation.Text = templateFileLocation.Text + sServerVersion + "\\";
			
			// Update Excel file path
			PopulateExcelFileDirectory();
			ExcelFileLocation.Text = ExcelFileLocation.Text + sServerVersion + "\\" + sServerBuild + "\\excel\\";
				
			// Update XML path
			PopulateXMLDirectory();
			XMLFileLocationValue.Text = XMLFileLocationValue.Text + sServerVersion + "\\" + sServerBuild + "\\xml\\";
				
			// Update OR path
			PopulateORDirectory();
			ORFileLocationValue.Text = ORFileLocationValue.Text + sServerVersion + "\\" + sServerBuild + "\\or\\";
			
			CanWeEnableOKButton();
		}	
		
		void CanWeEnableOKButton()
		{
			if (ServerVersionValue.Text == "" || ServerBuild.Text == "" || DriveValue.Text == "")
			{
				DisableOKButton();
			}
			else
			{
				EnableOKButton();
			}
		}
		
		void DisableOKButton()
		{
			okbutton.Enabled = false;
		}
		
		void EnableOKButton()
		{
			okbutton.Enabled = true;
		}
		
#endregion

#region StoreDialogValues
		void StoreServerVersionCombo()
		{
			ServerVersionValue.Items.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/run/serverVersion");
				
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("version").InnerText = ServerVersionValue.Text;			
			doc.Save(configFileName);
		}
		
		void StoreServerBuild()
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/run/serverVersion");
				
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("build").InnerText = ServerBuild.Text;			
			doc.Save(configFileName);
		}

		void StoreTemplateDirectory()
		{
			string sValue = "";
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/run/templateFilesPath");
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("location").InnerText = templateFileLocation.Text;						
			doc.Save(configFileName);
			
			if (ExtractTemplateFiles.Checked == true)
			{
				sValue = "1";
			}
			else
			{
				sValue = "0";
			}
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("run").InnerText = sValue;
			doc.Save(configFileName);
		}
		
		void StoreExcelFileDirectory()
		{
			string sValue = "";
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/run/excelFilePath");
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("location").InnerText = ExcelFileLocation.Text;						
			doc.Save(configFileName);
			
			if (ImportTemplateFiles.Checked == true)
			{
				sValue = "1";
			}
			else
			{
				sValue = "0";
			}
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("run").InnerText = sValue;
			doc.Save(configFileName);
		}
		
		void StoreXMLDirectory()
		{
			string sValue = "";
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/run/xmlPath");
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("location").InnerText = XMLFileLocationValue.Text;						
			doc.Save(configFileName);
			
			if (GenerateXMLFiles.Checked == true)
			{
				sValue = "1";
			}
			else
			{
				sValue = "0";
			}
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("run").InnerText = sValue;
			doc.Save(configFileName);
		}
		
		void StoreORDirectory()
		{
			string sValue = "";
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/run/orPath");
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("location").InnerText = ORFileLocationValue.Text;	
			doc.Save(configFileName);
			
			if (GenerateQTPORFiles.Checked == true)
			{
				sValue = "1";
			}
			else
			{
				sValue = "0";
			}
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("run").InnerText = sValue;
			doc.Save(configFileName);
		}

		void StoreBuildOR()
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/run/orBuild");
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("continue").InnerText = "True";	
			doc.Save(configFileName);
		}	
		
		void StoreBuildORCancel()
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(configFileName);
			XmlNodeList nodeList = doc.SelectNodes("config/run/orBuild");
			
			foreach(XmlNode node in nodeList)
				node.SelectSingleNode("continue").InnerText = "False";	
			doc.Save(configFileName);
		}	
		
//		void StoreBuild
		
		
#endregion
		
		
	}
}