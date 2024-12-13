/*
 * Created by SharpDevelop.
 * User: robot
 * Date: 01/09/2010
 * Time: 13:21
 * 
 * TODO: Finish populating values from RobotProcTest.ini - Done
 * TODO: Write values to Ini File - Done
 * TODO: Stop countdown on control change (or maybe a stop button) - Done
 * TODO: Read defaults/values from file incase RobotProcTest.ini doesnt exist - Done
 * TODO: What happens when OK button clicked - Done
 * TODO: OnChange client versions to stop countdown - Done
 * TODO: Populate env edit boxes upon selection of platform - Done
 * TODO: Fill out details in Config.xml - Done
 * TODO: Check controls are aligned nicely - Done
 * TODO: Disable dbg controls on checkbox - Done
 * TODO: Add Test Options controls - Done
 * TODO: Sort tab order for controls - Done
 * TODO: Repopulate Client Versions when Client Path changes
 * 
 */
using System;
using System.IO;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Windows.Forms;
using System.Configuration;
using System.Collections;
using System.Collections.Specialized;
using System.ComponentModel;
using System.Xml;
using System.Xml.Linq;
using System.Text;
using Ini;

namespace EnvSetup
{
	/// <summary>
	/// Description of MainForm.
	/// </summary>
	public partial class MainForm : Form
	{
		Timer Clock;  
		Timer cancelClock;
		Timer RigStatusClock;
		int iCounter;
		int iCounterXML;
		int iCancelCounter;
		int iCancelCounterXML;
		int iLongCancelCounter;
		int iRigStatusCounter;
		int iRigStatusCounterXML;
		bool bCountStarted = false;
		bool bCancelCountStarted = false;
		bool bAbortCount = false;
		bool bAbortCancelCount = false;
		bool bDisableOK = false;
		bool bDialogShown = false;
		bool bAnyRigItemDown = false;
		bool bLongWaitForCancel = false;
		bool bShortWaitForCancel = false;
		bool bStopCountdownClicked = false;
		bool bFirstRigStatusUpdate = true;
		bool bRigStatusSkipped = false;
		bool bOKDisabledMandatoryCheck = false;
		private BackgroundWorker rigStatusWorker;
		XmlDocument RigStatus;
		String ConfigXML = @"M:\MarkitWire_QTP\EnvSetup\bin\Release\config.xml";
		//String ConfigXML = @"C:\Perforce\Testing\MarkitWire_QTP\EnvSetup\bin\Release\config.xml";
		
		public MainForm()
		{
			XmlDocument doc = new XmlDocument();
			
			try
			{	
				doc.Load(ConfigXML);
			}
			catch (System.IO.DirectoryNotFoundException)
			{
				MessageBox.Show("File not found:\n\n" + ConfigXML);
				Application.Exit();
			}
			XmlNodeList nodeList = doc.SelectNodes("config/dialog");
			foreach(XmlNode node in nodeList)
				iCounterXML = System.Convert.ToInt32(node.SelectSingleNode("countdown").InnerText);
			iCounter = iCounterXML;
			
			foreach(XmlNode node in nodeList)
				iCancelCounterXML = System.Convert.ToInt32(node.SelectSingleNode("cancelcountdown").InnerText);
			iCancelCounter = iCancelCounterXML;
			foreach(XmlNode node in nodeList)
				iLongCancelCounter = System.Convert.ToInt32(node.SelectSingleNode("longCancelCountdown").InnerText);
				
			foreach(XmlNode node in nodeList)
				iRigStatusCounterXML = System.Convert.ToInt32(node.SelectSingleNode("rigStatusUpdateCountdown").InnerText);
			iRigStatusCounter = iRigStatusCounterXML;
				
			// Get Confg Ini File Details
			string sIniLocation = "";
			XmlNodeList nodeList2 = doc.SelectNodes("config/inifiles/inifile");
			foreach(XmlNode node in nodeList2)
				sIniLocation = node.SelectSingleNode("location").InnerText;			
			
			string sIniPath = System.IO.Path.GetDirectoryName(sIniLocation);
				
			// Create directory
			if (!System.IO.Directory.Exists(sIniPath))
			{
				System.IO.Directory.CreateDirectory(sIniPath);
			}
			
			// If ini file does not exist then create it
			if (!System.IO.File.Exists(sIniLocation))
        	{
            	System.IO.FileStream fs = System.IO.File.Create(sIniLocation);
			}
			
			// Get Local Confg Ini File Details
			string sLocIniLocation = "";
			XmlNodeList locnodeList2 = doc.SelectNodes("config/inifiles/localinifile");
			foreach(XmlNode node in locnodeList2)
				sLocIniLocation = node.SelectSingleNode("location").InnerText;			
			
			string sLocIniPath = System.IO.Path.GetDirectoryName(sLocIniLocation);
				
			// Create directory
			if (!System.IO.Directory.Exists(sLocIniPath))
			{
				System.IO.Directory.CreateDirectory(sLocIniPath);
			}
			
			// If ini file does not exist then create it
			if (!System.IO.File.Exists(sLocIniLocation))
        	{
            	System.IO.FileStream fs = System.IO.File.Create(sLocIniLocation);
			}
			
			//
			// The InitializeComponent() call is required for Windows Forms designer support.
			//
			InitializeComponent();
			iniFilePath.Text = sIniLocation;
			localInifilePath.Text = sLocIniLocation;
			rigStatusWorker = new BackgroundWorker();
			rigStatusWorker.DoWork += new DoWorkEventHandler(this.rigStatusWorker_DoWork );
			rigStatusWorker.RunWorkerCompleted += new RunWorkerCompletedEventHandler( this.rigStatusWorker_RunWorkerCompleted);
    
#region PopulateDialog
			nodeList = doc.SelectNodes("config/inifiles/inifile");
				
			foreach(XmlNode node in nodeList)
				sIniLocation = node.SelectSingleNode("location").InnerText;
			IniFile ini = new IniFile(sIniLocation);
			
			nodeList2 = doc.SelectNodes("config/inifiles/localinifile");
				
			foreach(XmlNode node in nodeList2)
				sLocIniLocation = node.SelectSingleNode("location").InnerText;
			IniFile locini = new IniFile(sLocIniLocation);
			
			// Server Section
			PopulatePlatformCombo(ini);
			PopulateServerVersionCombo(ini);
			//PopulateDatabaseEdit(ini);
			//PopulateDatabaseVersionEdit(ini);
			//PopulateTMSServerEdit(ini);
			//PopulateTMSServerPortEdit(ini);
			//PopulateWebServerEdit(ini);
			//PopulateMTMServerEdit(ini);
			//PopulateTMSTunnelServerEdit(ini);
			//PopulateTunnelCertEdit(ini);
			//PopulateClientTimeoutEdit(ini);
			//PopulatePerforceBranchEdit(ini);
			
			// GUI Client Section
			populate_clientPathGUITextBox(ini);
			populate_bitsGUICombo(ini);
			populate_GUIClientVersioncombo(ini);
			populate_fullGUIClientPath(ini);
			
			// API Client Section
			populate_clientPathAPITextBox(ini);
			populate_bitsAPICombo(ini);
			populate_APIStyle(ini);
			populate_APIClientVersioncombo(ini);
			populate_fullAPIClientPath(ini);
			PopulateForcePyCOMRefresh(ini);
			
			// Web Client Section
			populate_browserComboBox(ini);
			
			// Paths Section
			PopulateTestArea(ini);
			PopulateTestResultPath(ini);
			PopulateTestSuiteName(ini);
			PopulatePCName(locini);
			
			// Test Options Section
			//TSF-5936: PopulateKillClients(ini);
			PopulateTestNotifications(ini);
			PopulateValidateSWXML(ini);
			PopulatePurgeDeals(ini);
			PopulateBreakOnException(ini);
			PopulateTraceCollector(ini);
			
			// Start RigStatus CountdownTimer
			RigStatusClock=new Timer();  
		    RigStatusClock.Interval=1000;  
		    RigStatusClock.Start();  
		    RigStatusClock.Tick+=new EventHandler(rigStatusTimer_Tick);  
		 
		    if (bFirstRigStatusUpdate)
		    {
		    	updateRigStatusBtn.Text = "Getting initial Rig Status";
		    }
		    else
		    {
		    	updateRigStatusBtn.Text="Updating Rig Status in " + GetTime(); 
		    }
			
			if (bDisableOK == true)
			{
				DisableOKButton();
			}
			else
			{
				UpdateOKBtnForRigStatus();
			}
			
			// Start OK CountdownTimer
			if (bAbortCount)
			{
				okButton.Text="OK";
			}
			else
			{
				bCountStarted = true;
			  		
				Clock=new Timer();  
		    	Clock.Interval=1000;  
		    	Clock.Start();  
		    	Clock.Tick+=new EventHandler(Timer_Tick);  
		 
		    	okButton.Text="OK " + GetTime();
			}
			
			// Start Cancel CountdownTimer
			if (bAbortCancelCount)
			{
				cancelButton.Text="Cancel";
			}
			else
			{
				bCancelCountStarted = true;
		  		
				cancelClock=new Timer();  
		    	cancelClock.Interval=1000;  
		    	cancelClock.Start();  
		    	cancelClock.Tick+=new EventHandler(CancelTimerTick);  
		 
		    	cancelButton.Text="Cancel " + GetCancelTime(); 
			}
				
			bDialogShown = true;
		}    	
		
#endregion

#region dialogButtons				
		void btn_Cancel(object sender, EventArgs e)
    	{
			StoreTestRunValue(0);
      		Application.Exit();
    	}
		
		void btn_OK(object sender, EventArgs e)
		{
			StoreDialogValues();
			StoreTestRunValue(1);
			Application.Exit();			
		}
		
		void btn_Stop(object sender, EventArgs e)
		{
			bStopCountdownClicked = true;
			StopCountdown(sender, e);
			StopCancelCountdown(sender, e);
		}
		
		void btn_GetCurrentPCName(object sender, EventArgs e)
		{
			StopCountdown(sender, e);
			StopCancelCountdown(sender, e);
			pcNameTextBox.Text = System.Environment.MachineName;
		}
#endregion

#region writeValues
		void StoreDialogValues()
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/inifiles/inifile");
			string sIniLocation = "";
				
			foreach(XmlNode node in nodeList)
				sIniLocation = node.SelectSingleNode("location").InnerText;			
			IniFile ini = new IniFile(sIniLocation);
			
			// Server Section
			StorePlatformCombo(ini);
			StoreServerVersionCombo(ini);
			StoreDatabaseEdit(ini);
			StoreDatabaseVersionEdit(ini);
			StoreTMSServerEdit(ini);
			StoreTMSServerPortEdit(ini);
			StoreThinApiServerEdit(ini);
			StoreThinApiServerPortEdit(ini);
			StoreWebServerEdit(ini);
			StoreMTMServerEdit(ini);
			StoreTCWebServerEdit(ini);
			StoreTCWebServerEdit(ini);
			StoreOpsServerEdit(ini);
			StoreDSMServerEdit(ini);
			StoreNCMServerEdit(ini);
			StoreDTCCServer(ini); //Store the DTCC main URL - portal.dtcc.com
			StoreTMSTunnelServerEdit(ini);
			StoreTMSTunnelCertIniFile(ini);
			StoreTunnelCertEdit(ini);
			StorePasswordResetURLEdit(ini);
			StoreRigMgrIDEdit(ini);
			
			//StoreClientTimeoutEdit(ini);
			StorePerforceBranchEdit(ini);
			StoreIsCustomerFacingCheckbox(ini);
			
			// Client Section
			store_clientPathGUITextBox(ini);
			store_bitsGUICombo(ini);
			store_GUIClientVersioncombo(ini);
			store_fullGUIClientPath(ini);
			
			store_clientPathAPITextBox(ini);
			store_bitsAPICombo(ini);
			store_APIStyle(ini);
			store_APIClientVersioncombo(ini);
			store_fullAPIClientPath(ini);
			StoreForcePyCOMRefresh(ini);
			
			store_browserComboBox(ini);
			
			// Paths Section
			StoreTestArea(ini);
			StoreTestBasePath(ini);
			StoreTestResultPath(ini);
			StoreTestSuiteName(ini);
			StorePCName(ini);
			
			// Test Options Section
			StoreTestNotifications(ini);
			StoreValidateSWXML(ini);
			StoreKillClients(ini);
			StorePurgeDeals(ini);
			StoreBreakOnException(ini);
			StoreTraceCollector(ini);
			StoreExternalCommunityFolder(ini);

			// Debug log Section
			StoreDebugLogValues(ini);
			
		}
		
		void StoreTestRunValue(int iValue)
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/inifiles/inifile");
			string sIniLocation = "";
				
			foreach(XmlNode node in nodeList)
				sIniLocation = node.SelectSingleNode("location").InnerText;
			IniFile ini = new IniFile(sIniLocation);
			
			ini.IniWriteValue("Options", "RunTest", iValue.ToString());
		}
		
		
#endregion

#region serverFunctions
		void PopulatePlatformCombo(IniFile ini)
		{
			// Clear combobox items
			platformComboBox.Items.Clear();

			// Get required comboxbox items from xml config file
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			// Populate combobox with required items
			foreach(XmlNode node in nodeList)
				if (!platformComboBox.Items.Contains(node.SelectSingleNode("description").InnerText))
					platformComboBox.Items.Add(node.SelectSingleNode("description").InnerText);
			
			// If ini file has a valid setting then use it.
			if (platformComboBox.Items.Contains(ini.IniReadValue("Server", "Platform")))
			{
				platformComboBox.Text = ini.IniReadValue("Server", "Platform");
				ReloadDatabaseEdit();
				ReloadDatabaseVersionEdit();
				ReloadTMSServerEdit();
				ReloadRigMgrIDEdit();
				ReloadTMSServerPortEdit();
				ReloadThinApiServerEdit();
				ReloadThinApiServerPortEdit();
				ReloadWebServerEdit();
				ReloadMTMServerEdit();
				ReloadTCWebServerEdit();
				ReloadOpsServerEdit();
				ReloadDSMServerEdit();
				ReloadNCMServerEdit();
				ReloadTMSTunnelServerEdit();
				ReloadTunnelCertEdit();
				ReloadPerforceBranchEdit();
				ReloadIsCustomerFacingCheckbox();
				ReloadPasswordResetURLEdit();
				bDisableOK = false;
			}
			else
			{
				platformComboBox.Text = ini.IniReadValue("Server", "Platform");
				bDisableOK = true;
				bAbortCount = true;
			}
		}
		
		void SelectPlatformCombo(object sender, EventArgs e)
		{
			StopCountdown(sender, e);
			//StopCancelCountdown(sender, e);
			ReloadDatabaseEdit();
			ReloadDatabaseVersionEdit();
			ReloadTMSServerEdit();
			ReloadRigMgrIDEdit();
			ReloadTMSServerPortEdit();
			ReloadThinApiServerEdit();
			ReloadThinApiServerPortEdit();
			ReloadWebServerEdit();
			ReloadMTMServerEdit();
			ReloadTCWebServerEdit();
			ReloadOpsServerEdit();
			ReloadDSMServerEdit();
			ReloadNCMServerEdit();
			ReloadTMSTunnelServerEdit();
			ReloadTunnelCertEdit();
			ReloadPerforceBranchEdit();
			ReloadIsCustomerFacingCheckbox();
			ReloadPasswordResetURLEdit();
			DisplayRigStatus(RigMgrIDTextbox.Text);
			bDisableOK = false;
			UpdateOKBtnForRigStatus();
		}
		
		void StorePlatformCombo(IniFile ini)
		{
			ini.IniWriteValue("Server", "Platform", platformComboBox.Text);
		}
		
		void PopulateServerVersionCombo(IniFile ini)
		{
			serverVersionComboBox.Items.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/serverVersions/serverVersion");
				
			foreach(XmlNode node in nodeList)
				if (!serverVersionComboBox.Items.Contains(node.SelectSingleNode("version").InnerText))
					serverVersionComboBox.Items.Add(node.SelectSingleNode("version").InnerText);
			
			if (serverVersionComboBox.Items.Contains(ini.IniReadValue("Server", "TMSServerVersion")))
			{
				serverVersionComboBox.Text = ini.IniReadValue("Server", "TMSServerVersion");
				bDisableOK = false;
				UpdateOKBtnForRigStatus();
			}
			else
			{
				serverVersionComboBox.Text = ini.IniReadValue("Server", "TMSServerVersion");
				bDisableOK = true;
				bAbortCount = true;
			}
		}
		
		void SelectServerVersionCombo(object sender, EventArgs e)
		{
			StopCountdown(sender, e);
			StopCancelCountdown(sender, e);
			bDisableOK = false;
			EnableOKButton();
		}
		
		void StoreServerVersionCombo(IniFile ini)
		{
			ini.IniWriteValue("Server", "TMSServerVersion", serverVersionComboBox.Text);
		}
		
		void PopulateDatabaseEdit(IniFile ini)
		{
			databaseTextBox.Text = ini.IniReadValue("Server", "Database");
		}
		
		void ReloadDatabaseEdit()
		{
			databaseTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					databaseTextBox.Text = node.SelectSingleNode("database").InnerText;
				}
			}
		}
		
		void StoreDatabaseEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "Database", databaseTextBox.Text);
		}
		
		void PopulateDatabaseVersionEdit(IniFile ini)
		{
			databaseVersionTextBox.Text = ini.IniReadValue("Server", "DBVer");
		}
		
		void ReloadDatabaseVersionEdit()
		{
			databaseVersionTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					databaseVersionTextBox.Text = node.SelectSingleNode("databaseVersion").InnerText;
				}
			}
		}
		
		void StoreDatabaseVersionEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "DBVer", databaseVersionTextBox.Text);
		}
		
		void PopulateTMSServerEdit(IniFile ini)
		{
			tmsServerTextBox.Text = ini.IniReadValue("Server", "TMSServer");
		}
		
		void ReloadTMSServerEdit()
		{
			tmsServerTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					tmsServerTextBox.Text = node.SelectSingleNode("tmsServer").InnerText;
				}
			}
		}
		
		void StoreTMSServerEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "TMSServer", tmsServerTextBox.Text);
		}
		
		void PopulateTMSServerPortEdit(IniFile ini)
		{
			tmsPortTextBox.Text = ini.IniReadValue("Server", "TMSServerPort");
		}
		
		void ReloadTMSServerPortEdit()
		{
			tmsPortTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					tmsPortTextBox.Text = node.SelectSingleNode("tmsServerPort").InnerText;
				}
			}
		}
		
		void StoreTMSServerPortEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "TMSServerPort", tmsPortTextBox.Text);
		}
		
		void PopulateThinApiServerEdit(IniFile ini)
		{
			thinApiServerTextBox.Text = ini.IniReadValue("Server", "ThinApiServer");
		}
		
		void ReloadThinApiServerEdit()
		{
			thinApiServerTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					thinApiServerTextBox.Text = node.SelectSingleNode("thinApiServer").InnerText;
				}
			}
		}
		
		void StoreThinApiServerEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "ThinApiServer", thinApiServerTextBox.Text);
		}
		
		void PopulateThinApiServerPortEdit(IniFile ini)
		{
			thinApiServerPortTextBox.Text = ini.IniReadValue("Server", "ThinApiServerPort");
		}
		
		void ReloadThinApiServerPortEdit()
		{
			thinApiServerPortTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					thinApiServerPortTextBox.Text = node.SelectSingleNode("thinApiServerPort").InnerText;
				}
			}
		}
		
		void StoreThinApiServerPortEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "ThinApiServerPort", thinApiServerPortTextBox.Text);
		}
		
		void PopulateWebServerEdit(IniFile ini)
		{
			webServerTextBox.Text = ini.IniReadValue("Server", "WebServer");
		}
		
		void ReloadWebServerEdit()
		{
			webServerTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					webServerTextBox.Text = node.SelectSingleNode("webServer").InnerText;
				}
			}
		}
		
		void StoreWebServerEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "WebServer", webServerTextBox.Text);
		}
		
		void PopulateMTMServerEdit(IniFile ini)
		{
			mtmServerTextBox.Text = ini.IniReadValue("Server", "MtmServer");
		}
		
		void ReloadMTMServerEdit()
		{
			mtmServerTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					if(node.SelectSingleNode("mtmServer") != null)
					{
						mtmServerTextBox.Text = node.SelectSingleNode("mtmServer").InnerText;
					}
					else
					{
						mtmServerTextBox.Text = "";
					}
				}
			}
		}
		
		void StoreMTMServerEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "MtmServer", mtmServerTextBox.Text);
		}
		
		void PopulateTMSTunnelServerEdit(IniFile ini)
		{
			tmsTunnelServerTextBox.Text = ini.IniReadValue("Server", "TMSTunnelServer");
		}
		
		// TC WEB
		
		void PopulateTCWebServerEdit(IniFile ini)
		{
			tcWebServerTextBox.Text = ini.IniReadValue("Server", "TCWebServer");
		}
		
		void ReloadTCWebServerEdit()
		{
			tcWebServerTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					if(node.SelectSingleNode("tcwebServer") != null)
					{
						tcWebServerTextBox.Text = node.SelectSingleNode("tcwebServer").InnerText;
					}
					else
					{
						tcWebServerTextBox.Text = "";
					}
				}
			}
		}
		
		void StoreTCWebServerEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "TCWebServer", tcWebServerTextBox.Text);
		}
		
		// Ops Wire
		
		void PopulateOpsServerEdit(IniFile ini)
		{
			opsServerTextBox.Text = ini.IniReadValue("Server", "OpsServer");
		}
		
		void ReloadOpsServerEdit()
		{
			opsServerTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					if(node.SelectSingleNode("opsServer") != null)
					{
						opsServerTextBox.Text = node.SelectSingleNode("opsServer").InnerText;
					}
					else
					{
						opsServerTextBox.Text = "";
					}
				}
			}
		}
		
		void StoreOpsServerEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "OpsServer", opsServerTextBox.Text);
		}
		
		// DSM & NCM 
		void ReloadDSMServerEdit()
		{
			DSMServerTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					if(node.SelectSingleNode("dsmServer") != null)
					{
						DSMServerTextBox.Text = node.SelectSingleNode("dsmServer").InnerText;
					}
					else
					{
						DSMServerTextBox.Text = "";
					}
				}
			}
		}
		
		void StoreDSMServerEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "DSMServer", DSMServerTextBox.Text);
		}
		
		void ReloadNCMServerEdit()
		{
			NCMServerTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					if(node.SelectSingleNode("dsmServer") != null)
					{
						NCMServerTextBox.Text = node.SelectSingleNode("ncmServer").InnerText;
					}
					else
					{
						NCMServerTextBox.Text = "";
					}
				}
			}
		}
		
		void StoreNCMServerEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "NCMServer", NCMServerTextBox.Text);
		}
		
		void StoreExternalCommunityFolder(IniFile ini)
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			String foldername="";
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					if(node.SelectSingleNode("externalcommunityfolder") != null)
					{
						foldername = node.SelectSingleNode("externalcommunityfolder").InnerText;
						ini.IniWriteValue("TestData", "ExternalCommunityFolder", foldername);
					}
					else
					{
						foldername = "";
					}
				}
			}
		}
		
		
		//Read the dtcc server tag and store it in ini file. This value will not get displayed in Env set up pop up window
		void StoreDTCCServer(IniFile ini)
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					if(node.SelectSingleNode("dtccServer") != null)
					{
						// Get the main DTCC URL and store it in mstestconfig - portal.dtcc.com
						string sDTCCServer=node.SelectSingleNode("dtccServer").InnerText;
						ini.IniWriteValue("Server", "DTCCServer", sDTCCServer);
					}
					else
					{
						ini.IniWriteValue("Server", "DTCCServer", "");;
					}
				}
			}
		}
		
		void ReloadTMSTunnelServerEdit()
		{
			tmsTunnelServerTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					tmsTunnelServerTextBox.Text = node.SelectSingleNode("tmsTunnelServer").InnerText;
				}
			}
		}
		
		void StoreTMSTunnelServerEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "TMSTunnelServer", tmsTunnelServerTextBox.Text);
		}
		
		void PopulateTunnelCertEdit(IniFile ini)
		{
			tunnelCertTextBox.Text = ini.IniReadValue("Server", "TunnelCert");
		}
		
		void ReloadTunnelCertEdit()
		{
			tunnelCertTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					tunnelCertTextBox.Text = node.SelectSingleNode("tunnelCert").InnerText;
				}
			}
		}
		
		void StoreTMSTunnelCertIniFile(IniFile ini)
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					ini.IniWriteValue("Server", "TMSTunnelCertIniFile", node.SelectSingleNode("tunnelCertIni").InnerText);
				}
			}			
		}
		
		void StoreTunnelCertEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "TunnelCert", tunnelCertTextBox.Text);
		}
		
		void PopulateClientTimeoutEdit(IniFile ini)
		{
			//clientTimeoutTextBox.Clear();

			string sClientTimeout = ini.IniReadValue("Client", "ClientTimeout");
			if (sClientTimeout == "")
			{
				XmlDocument doc = new XmlDocument();
				doc.Load(ConfigXML);
				XmlNodeList nodeList = doc.SelectNodes("config/defaults");
				foreach(XmlNode node in nodeList)
				{	
					sClientTimeout = node.SelectSingleNode("clientTimeout").InnerText;
				}
			}
			//clientTimeoutTextBox.Text = sClientTimeout;
		}
		
		void StoreClientTimeoutEdit(IniFile ini)
		{
			//ini.IniWriteValue("Client", "ClientTimeout", clientTimeoutTextBox.Text);
		}
		
		void PopulatePerforceBranchEdit(IniFile ini)
		{
			perforceBranchTextBox.Clear();
			
			string sPerforceBranch = ini.IniReadValue("Server", "PerforceBranch");
			if (sPerforceBranch == "")
			{
				XmlDocument doc = new XmlDocument();
				doc.Load(ConfigXML);
				XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
				foreach(XmlNode node in nodeList)
				{
					if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
					{	
						perforceBranchTextBox.Text = node.SelectSingleNode("perforceBranch").InnerText;
					}
				}
			}
			else
			{
				perforceBranchTextBox.Text = sPerforceBranch;
			}
		}
		
		void StorePerforceBranchEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "PerforceBranch", perforceBranchTextBox.Text);
		}
		
		void ReloadPerforceBranchEdit()
		{
			perforceBranchTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					perforceBranchTextBox.Text = node.SelectSingleNode("perforceBranch").InnerText;
				}
			}
		}
		
		void PopulateIsCustomerFacingCheckbox(IniFile ini)
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					isCustomerFacingCheckbox.Checked = false;
					if (node.SelectSingleNode("isCustomerFacing").InnerText == "True")
					{
						isCustomerFacingCheckbox.Checked = true;
					}
				}
			}
		}
		
		void ReloadIsCustomerFacingCheckbox()
		{
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					isCustomerFacingCheckbox.Checked = false;
					if (node.SelectSingleNode("isCustomerFacing").InnerText == "True")
					{
						isCustomerFacingCheckbox.Checked = true;
					}
				}
			}
		}
		
		void StoreIsCustomerFacingCheckbox(IniFile ini)
		{
			if (isCustomerFacingCheckbox.Checked == true)
			{
				ini.IniWriteValue("Server", "IsCustomerFacing", "1");
			}
			else
			{
				ini.IniWriteValue("Server", "IsCustomerFacing", "0");
			}
		}		
	
		void PopulatePasswordResetURLEdit(IniFile ini)
		{
			passwordResetURLTextBox.Clear();
			
			string sPasswordResetURL = ini.IniReadValue("Server", "PasswordResetURL");
			if (sPasswordResetURL == "")
			{
				XmlDocument doc = new XmlDocument();
				doc.Load(ConfigXML);
				XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
				foreach(XmlNode node in nodeList)
				{
					if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
					{	
						passwordResetURLTextBox.Text = node.SelectSingleNode("passwordReset").InnerText;
					}
				}
			}
			else
			{
				passwordResetURLTextBox.Text = sPasswordResetURL;
			}
		}
		
		void StorePasswordResetURLEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "PasswordResetURL", passwordResetURLTextBox.Text);
		}
		
		void ReloadPasswordResetURLEdit()
		{
			passwordResetURLTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					passwordResetURLTextBox.Text = node.SelectSingleNode("passwordReset").InnerText;
				}
			}
		}
		
		
		void PopulateRigMgrIDEdit(IniFile ini)
		{
			RigMgrIDTextbox.Clear();
			
			string sRigMgrID = ini.IniReadValue("Server", "RigMgrID");
			if (sRigMgrID == "")
			{
				XmlDocument doc = new XmlDocument();
				doc.Load(ConfigXML);
				XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
				foreach(XmlNode node in nodeList)
				{
					if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
					{	
						RigMgrIDTextbox.Text = node.SelectSingleNode("rigMgrID").InnerText;
					}
				}
			}
			else
			{
				RigMgrIDTextbox.Text = sRigMgrID;
			}
		}
		
		void StoreRigMgrIDEdit(IniFile ini)
		{
			ini.IniWriteValue("Server", "RigMgrID", RigMgrIDTextbox.Text);
		}
		
		void ReloadRigMgrIDEdit()
		{
			RigMgrIDTextbox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					RigMgrIDTextbox.Text = node.SelectSingleNode("rigMgrID").InnerText;
				}
			}
		}
#endregion

#region GUIClientFunctions
		// GUI Client Functions
		// Base Path:		
		void format_clientPathGUITextBox()
			/// <summary>
			/// formats the text in the clientPathGUITextBox
			/// </summary>
		{
			if (clientPathGUITextBox.Text != "")
			{
				DirectoryInfo dInfo = new DirectoryInfo(clientPathGUITextBox.Text);
	        	// check if the directory exists
	        	if(dInfo.Exists)
	        	{
					clientPathGUITextBox.ForeColor = System.Drawing.Color.Green;
	        	}
	        	else
	        	{
	        		clientPathGUITextBox.ForeColor = System.Drawing.Color.Red;
	        	}
			}
		}
		
		void store_clientPathGUITextBox(IniFile ini)
			/// <summary>
			/// gets called on click of OK to store value to ini file
			/// </summary>
			/// <param name="ini"></param>
		{
			ini.IniWriteValue("Client", "GUIClientBasePath", clientPathGUITextBox.Text);
		}
		
		void populate_clientPathGUITextBox(IniFile ini)
			/// <summary>
			/// gets called at init to populate values using ini file default values
			/// </summary>
			/// <param name="ini"></param>
		{
			// Read value from ini file
			clientPathGUITextBox.Text = ini.IniReadValue("Client", "GUIClientBasePath");
			// If value is empty then default it
			if (clientPathGUITextBox.Text == "")
			{
				clientPathGUITextBox.Text = "C:\\Clients";
			}
			// Colour code the text
			format_clientPathGUITextBox();
		}

		public void reload_clientPathGUITextBox(object sender, EventArgs eArgs)
			/// <summary>
			/// gets called when text value of clientPathGUITextBox changes
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// reformat entered text
			format_clientPathGUITextBox();
			// reload client versions
			reload_GUIClientVersioncombo(sender, eArgs);
			
			// Check to see if we need to disable/enable buttons and stop countdowns
			check_MandatoryFields(sender, eArgs);
			
			// Check user modified fields
			check_UserModifiedFields(sender, eArgs);
		}
		
		// Number of Bits:
		void populate_bitsGUICombo(IniFile ini)
			/// <summary>
			/// gets called at init to populate values using ini file default values
			/// </summary>
			/// <param name="ini"></param>
		{
			bitsGUICombo.Text = ini.IniReadValue("Client", "GUIClientBits");
			if (bitsGUICombo.Text == "")
			{
				bitsGUICombo.Text = "32";
			}
		}
		
		public void reload_bitsGUICombo(object sender, EventArgs eArgs)
			/// <summary>
			/// gets called when value in bitsGUICombo changes
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// reload full path
			reload_fullGUIClientPath(sender, eArgs);

			// Check to see if we need to disable/enable buttons and stop countdowns
			check_MandatoryFields(sender, eArgs);
			
			// Check user modified fields
			check_UserModifiedFields(sender, eArgs);
		}
		
		void store_bitsGUICombo(IniFile ini)
			/// <summary>
			/// gets called on click of OK to store value to ini file
			/// </summary>
			/// <param name="ini"></param>
		{
			ini.IniWriteValue("Client", "GUIClientBits", bitsGUICombo.Text);
		}
		
		// Client Version:
		void populate_GUIClientVersioncombo(IniFile ini)
			/// <summary>
			/// gets called at init to populate values using ini file default values
			/// </summary>
			/// <param name="ini"></param>
		{
			// Clear out all items in combobox
			GUIClientVersioncombo.Items.Clear();
			
			// Build dir path to look at
			list_GUIClientVersioncombo();
			
			// Read value from ini file
			GUIClientVersioncombo.Text = ini.IniReadValue("Client", "GUIClientVersion");
			
			// Is there a invalid value in combobox
			if (GUIClientVersioncombo.Text == "")
			{
				// Disable OK button
				bAbortCount = true;
				bDisableOK = true;
			}
		}
		
		void list_GUIClientVersioncombo()
			/// <summary>
			/// Populates the GUIClientVersioncombo box with list of values
			/// </summary>
		{				
			// Build dir path to look at
			if (clientPathGUITextBox.Text != "")
			{
				DirectoryInfo dInfo = new DirectoryInfo(clientPathGUITextBox.Text);
	        	// check if the directory exists
	        	if(dInfo.Exists)
	        	{
					DirectoryInfo[] dirs = dInfo.GetDirectories();
					foreach (DirectoryInfo dir in dirs)
					{
						// Does dir.Name already exist?
						if (!GUIClientVersioncombo.Items.Contains(dir.Name))
						{
							GUIClientVersioncombo.Items.Add(dir.Name);
						}
					}
	        	}
			}
		}
		
		void store_GUIClientVersioncombo(IniFile ini)
			/// <summary>
			/// writes the value of GUIClientVersioncombo to the ini file
			/// </summary>
			/// <param name="ini"></param>
		{
			ini.IniWriteValue("Client", "GUIClientVersion", GUIClientVersioncombo.Text);
		}
		
		public void reload_GUIClientVersioncombo(object sender, EventArgs eArgs)
			/// <summary>
			/// gets called when value in GUIClientVersioncombo changes
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// Build dir path to look at
			list_GUIClientVersioncombo();
			
			// reload full path
			reload_fullGUIClientPath(sender, eArgs);

			// Check to see if we need to disable/enable buttons and stop countdowns
			check_MandatoryFields(sender, eArgs);
			
			// Check user modified fields
			check_UserModifiedFields(sender, eArgs);
		}
		
		// Full Client Path:
		void populate_fullGUIClientPath(IniFile ini)
			/// <summary>
			/// gets called at init to populate the fullGUIClientPath control with value
			/// </summary>
			/// <param name="ini"></param>
		{
			if (fullGUIClientPath.Text == "")
			{
				constructPath_fullGUIClientPath();
			}
		}
		
		void constructPath_fullGUIClientPath()
			/// <summary>
			/// combines the various values in order to get a combined path for client
			/// </summary>
		{
			// Build path
			string combinedPath = Path.Combine(clientPathGUITextBox.Text, GUIClientVersioncombo.Text);
			fullGUIClientPath.Text = Path.Combine(combinedPath, bitsGUICombo.Text + "_TC");
		}
		
		public void reload_fullGUIClientPath(object sender, EventArgs eArgs)
			/// <summary>
			/// reloads the value within the fullGUIClientPath control
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// reload full path
			constructPath_fullGUIClientPath();
			
			// 
		}
		
		void store_fullGUIClientPath(IniFile ini)
			/// <summary>
			/// stores the full GUI client path to ini file
			/// </summary>
			/// <param name="ini"></param>
		{
			ini.IniWriteValue("Client", "GUIClientPath", fullGUIClientPath.Text);
		}

#endregion

#region APIClientFunctions
		// API Client Functions
		// Base Path:		
		void format_clientPathAPITextBox()
			/// <summary>
			/// formats the text in the clientPathAPITextBox
			/// </summary>
		{
			if (clientPathAPITextBox.Text != "")
			{
				DirectoryInfo dInfo = new DirectoryInfo(clientPathAPITextBox.Text);
	        	// check if the directory exists
	        	if(dInfo.Exists)
	        	{
					clientPathAPITextBox.ForeColor = System.Drawing.Color.Green;
	        	}
	        	else
	        	{
	        		clientPathAPITextBox.ForeColor = System.Drawing.Color.Red;
	        	}
			}
		}
		
		void store_clientPathAPITextBox(IniFile ini)
			/// <summary>
			/// gets called on click of OK to store value to ini file
			/// </summary>
			/// <param name="ini"></param>
		{
			ini.IniWriteValue("Client", "APIClientBasePath", clientPathAPITextBox.Text);
		}
		
		void populate_clientPathAPITextBox(IniFile ini)
			/// <summary>
			/// gets called at init to populate values using ini file default values
			/// </summary>
			/// <param name="ini"></param>
		{
			// Read value from ini file
			clientPathAPITextBox.Text = ini.IniReadValue("Client", "APIClientBasePath");
			// If value is empty then default it
			if (clientPathAPITextBox.Text == "")
			{
				clientPathAPITextBox.Text = "C:\\Clients";
			}
			// Colour code the text
			format_clientPathAPITextBox();
		}

		public void reload_clientPathAPITextBox(object sender, EventArgs eArgs)
			/// <summary>
			/// gets called when text value of clientPathAPITextBox changes
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// reformat entered text
			format_clientPathAPITextBox();
			// reload client versions
			reload_APIClientVersioncombo(sender, eArgs);
			
			// Check to see if we need to disable/enable buttons and stop countdowns
			check_MandatoryFields(sender, eArgs);
			
			// Check user modified fields
			check_UserModifiedFields(sender, eArgs);
		}
		
		// Number of Bits:
		void populate_bitsAPICombo(IniFile ini)
			/// <summary>
			/// gets called at init to populate values using ini file default values
			/// </summary>
			/// <param name="ini"></param>
		{
			bitsAPICombo.Text = ini.IniReadValue("Client", "APIClientBits");
			if (bitsAPICombo.Text == "")
			{
				bitsAPICombo.Text = "32";
			}
		}
		
		public void reload_bitsAPICombo(object sender, EventArgs eArgs)
			/// <summary>
			/// gets called when value in bitsAPICombo changes
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// reload full path
			reload_fullAPIClientPath(sender, eArgs);

			// Check to see if we need to disable/enable buttons and stop countdowns
			check_MandatoryFields(sender, eArgs);
			
			// Check user modified fields
			check_UserModifiedFields(sender, eArgs);
		}
		
		void store_bitsAPICombo(IniFile ini)
			/// <summary>
			/// gets called on click of OK to store value to ini file
			/// </summary>
			/// <param name="ini"></param>
		{
			ini.IniWriteValue("Client", "APIClientBits", bitsAPICombo.Text);
		}
		
		// Client Version:
		void populate_APIClientVersioncombo(IniFile ini)
			/// <summary>
			/// gets called at init to populate values using ini file default values
			/// </summary>
			/// <param name="ini"></param>
		{
			// Clear out all items in combobox
			APIClientVersioncombo.Items.Clear();
			
			// Build dir path to look at
			list_APIClientVersioncombo();
			
			// Read value from ini file
			APIClientVersioncombo.Text = ini.IniReadValue("Client", "APIClientVersion");
			
			// Is there a valid value in combobox
			if (APIClientVersioncombo.Text == "")
			{
				// Disable OK button
				bAbortCount = true;
				bDisableOK = true;
			}
		}
		
		void list_APIClientVersioncombo()
			/// <summary>
			/// Populates the APIClientVersioncombo box with list of values
			/// </summary>
		{				
			// Build dir path to look at
			if (clientPathAPITextBox.Text != "")
			{
				DirectoryInfo dInfo = new DirectoryInfo(clientPathAPITextBox.Text);
	        	// check if the directory exists
	        	if(dInfo.Exists)
	        	{
					DirectoryInfo[] dirs = dInfo.GetDirectories();
					foreach (DirectoryInfo dir in dirs)
					{
						// Does dir.Name already exist?
						if (!APIClientVersioncombo.Items.Contains(dir.Name))
						{
							APIClientVersioncombo.Items.Add(dir.Name);
						}
					}
	        	}
			}
		}
		
		void store_APIClientVersioncombo(IniFile ini)
			/// <summary>
			/// writes the value of APIClientVersioncombo to the ini file
			/// </summary>
			/// <param name="ini"></param>
		{
			ini.IniWriteValue("Client", "APIClientVersion", APIClientVersioncombo.Text);
		}
		
		public void reload_APIClientVersioncombo(object sender, EventArgs eArgs)
			/// <summary>
			/// gets called when value in APIClientVersioncombo changes
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// Build dir path to look at
			list_APIClientVersioncombo();
			
			// reload full path
			reload_fullAPIClientPath(sender, eArgs);

			// Check to see if we need to disable/enable buttons and stop countdowns
			check_MandatoryFields(sender, eArgs);
			
			// Check user modified fields
			check_UserModifiedFields(sender, eArgs);
		}
		
		// API Style:
		void populate_APIStyle(IniFile ini)
			/// <summary>
			/// gets called at init to populate values using ini file default values
			/// </summary>
			/// <param name="ini"></param>
		{
			apiStyleComboBox.Text = ini.IniReadValue("Client", "APIStyle");
			if (apiStyleComboBox.Text == "")
			{
				apiStyleComboBox.Text = "Standard";
			}
		}
		
		public void reload_APIStyle(object sender, EventArgs eArgs)
			/// <summary>
			/// gets called when value in bitsAPICombo changes
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// reload full path
			reload_fullAPIClientPath(sender, eArgs);

			// Check to see if we need to disable/enable buttons and stop countdowns
			check_MandatoryFields(sender, eArgs);
			
			// Check user modified fields
			check_UserModifiedFields(sender, eArgs);
		}
		
		void store_APIStyle(IniFile ini)
			/// <summary>
			/// gets called on click of OK to store value to ini file
			/// </summary>
			/// <param name="ini"></param>
		{
			ini.IniWriteValue("Client", "APIStyle", apiStyleComboBox.Text);
		}
		
		void store_browserComboBox(IniFile ini)
		{
			ini.IniWriteValue("Client", "Browser", browserComboBox.Text);
		}
		
		// Full Client Path:
		void populate_fullAPIClientPath(IniFile ini)
			/// <summary>
			/// gets called at init to populate the fullAPIClientPath control with value
			/// </summary>
			/// <param name="ini"></param>
		{
			if (fullAPIClientPath.Text == "")
			{
				constructPath_fullAPIClientPath();
			}
		}
		
		void constructPath_fullAPIClientPath()
			/// <summary>
			/// combines the various values in order to get a combined path for client
			/// </summary>
		{
			// Build path
			string combinedPath = Path.Combine(clientPathAPITextBox.Text, APIClientVersioncombo.Text);
			fullAPIClientPath.Text = Path.Combine(combinedPath, bitsAPICombo.Text + "_API");
		}
		
		public void reload_fullAPIClientPath(object sender, EventArgs eArgs)
			/// <summary>
			/// reloads the value within the fullAPIClientPath control
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// reload full path
			constructPath_fullAPIClientPath();
		}
		
		void store_fullAPIClientPath(IniFile ini)
			/// <summary>
			/// stores the full API client path to ini file
			/// </summary>
			/// <param name="ini"></param>
		{
			ini.IniWriteValue("Client", "APIClientPath", fullAPIClientPath.Text);
		}
		
		void PopulateForcePyCOMRefresh(IniFile ini)
		{
			forcePyCOMRefresh.Checked = false;
		}
		
		void StoreForcePyCOMRefresh(IniFile ini)
		{
			if (forcePyCOMRefresh.Checked == true)
			{
				ini.IniWriteValue("Client", "ForcePyCOMRefresh", "1");
			}
			else
			{
				ini.IniWriteValue("Client", "ForcePyCOMRefresh", "0");
			}
		}
		
		// Buttons
		void DisableOKButton()
		{
			okButton.Enabled = false;
		}
		
		void EnableOKButton()
		{
			okButton.Enabled = true;
		}
		
		void populate_browserComboBox(IniFile ini)
		{
			browserComboBox.Items.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/browsers/browser");
			
			// Populate Combobox items
			foreach(XmlNode node in nodeList)
				if (!browserComboBox.Items.Contains(node.SelectSingleNode("name").InnerText))
					browserComboBox.Items.Add(node.SelectSingleNode("name").InnerText);
			
			// Set selected value to last one entered
			browserComboBox.Text = ini.IniReadValue("Client", "Browser");
		}
		
		
#endregion

#region FieldChecking
		void nonEvent_CheckMandatoryFields()
		{
			if (
				// Paths Section Mandatory Fields
				dbgLogPathTextBox.Text == ""		// If BasePath empty
				|									// or
				TestSuiteComboBox.Text == ""		// If TestSuite empty
				|									// or
				// Client Section Mandatory Fields
				APIClientVersioncombo.Text == ""	// If API Client Version combobox empty
				|									// or
				clientPathAPITextBox.Text == "" 	// If API Client Base Path Textbox empty
				|									// or
				GUIClientVersioncombo.Text == ""	// If GUI Client Version combobox empty
				|									// or
				clientPathGUITextBox.Text == "" 	// If GUI Client Base Path Textbox empty
				
			)
			{
				// Mandatory field check has failed
				// Disable OK button
				bOKDisabledMandatoryCheck = true;
				DisableOKButton();
				bDisableOK = true;
				bAbortCount = true;
				//StopCountdown(sender, eArgs);
			}
			else
			{
				// Mandatory field check has passed
				// Enable OK button but stop Cancel countdown
				bOKDisabledMandatoryCheck = false;
				UpdateOKBtnForRigStatus();
				bDisableOK = false;
				bAbortCount = false;
				//bAbortCancelCount = true;				
			}	
		}
		
		void check_MandatoryFields(object sender, EventArgs eArgs)
			/// <summary>
			/// check if certain fields are blank and what to do about it
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			nonEvent_CheckMandatoryFields();
		}
		
		void check_UserModifiedFields(object sender, EventArgs eArgs)
			/// <summary>
			/// check if certain fields have been modified by a user then stop OK btn countdown
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// Only allow this func to be called once Dialog shown
			if (bDialogShown == true)
			{
				bAbortCount = true;
				StopCountdown(sender, eArgs);
				StopCancelCountdown(sender,eArgs);
			}
		}
#endregion

#region paths Functions
		// Test Area Functions		
		void PopulateTestArea(IniFile ini)
		{
			testAreaComboBox.Items.Clear();
	
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/testAreas/testArea");
			
			// Populate Combobox items
			foreach(XmlNode node in nodeList)
				if (!testAreaComboBox.Items.Contains(node.SelectSingleNode("name").InnerText))
					testAreaComboBox.Items.Add(node.SelectSingleNode("name").InnerText);	
			
			testAreaComboBox.Text = ini.IniReadValue("TestData", "TestArea");
			if (testAreaComboBox.Text == "")
				// Apply default of release area
				testAreaComboBox.Text = "Release";		
			
			PopulateTestBasePath(ini);
		}
		
		void StoreTestArea(IniFile ini)
		{
			ini.IniWriteValue("TestData", "TestArea", testAreaComboBox.Text);
		}
		
		void SelectTestAreaCombo(object sender, EventArgs e)
		{
			StopCountdown(sender, e);
			StopCancelCountdown(sender, e);
			bDisableOK = false;
			ReloadTestBasePath();
			UpdateOKBtnForRigStatus();
		}
		
		// Paths Related Functions		
		void PopulateTestBasePath(IniFile ini)
		{
			// Populate basepath from config.xml based on Area selection
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/testAreas/testArea");
			foreach(XmlNode node in nodeList)
				if (node.SelectSingleNode("name").InnerText == testAreaComboBox.Text)
					dbgLogPathTextBox.Text = node.SelectSingleNode("basepath").InnerText;
			
			if (dbgLogPathTextBox.Text == "")
				// Apply default - read from ini file
				dbgLogPathTextBox.Text = ini.IniReadValue("TestData", "BasePath");
			
		}
		
		// Paths Related Functions		
		void ReloadTestBasePath()
		{
			// Populate basepath from config.xml based on Area selection
			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/testAreas/testArea");
			foreach(XmlNode node in nodeList)
				if (node.SelectSingleNode("name").InnerText == testAreaComboBox.Text)
					dbgLogPathTextBox.Text = node.SelectSingleNode("basepath").InnerText;
		}
		
		public void reload_TestBasePath(object sender, EventArgs eArgs)
			/// <summary>
			/// gets called when text value of dbgLogPathTextBox changes
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// Check to see if we need to disable/enable buttons and stop countdowns
			check_MandatoryFields(sender, eArgs);
			
			// Check user modified fields
			check_UserModifiedFields(sender, eArgs);
		}
		
		void StoreTestBasePath(IniFile ini)
		{
			ini.IniWriteValue("TestData", "BasePath", dbgLogPathTextBox.Text);
		}	
		
		void PopulateTestResultPath(IniFile ini)
		{
			testResultPathTextBox.Text = ini.IniReadValue("Logging", "TestResultsPath");
		}
		
		void StoreTestResultPath(IniFile ini)
		{
			ini.IniWriteValue("Logging", "TestResultsPath", testResultPathTextBox.Text);
		}	
		
		void PopulateTestSuiteName(IniFile ini)
		{
			TestSuiteComboBox.Items.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/testSuites/testSuite");
			
			// Populate Combobox items
			foreach(XmlNode node in nodeList)
				if (!TestSuiteComboBox.Items.Contains(node.SelectSingleNode("name").InnerText))
					TestSuiteComboBox.Items.Add(node.SelectSingleNode("name").InnerText);
			
			// Set selected value to last one entered
			TestSuiteComboBox.Text = ini.IniReadValue("TestData", "TestSuite");
			
			if (TestSuiteComboBox.Text == "")
				DisableOKButton();
		}
		
		public void reload_TestSuiteName(object sender, EventArgs eArgs)
			/// <summary>
			/// gets called when text value of TestSuiteComboBox changes
			/// </summary>
			/// <param name="sender"></param>
			/// <param name="eArgs"></param>
		{
			// Check to see if we need to disable/enable buttons and stop countdowns
			check_MandatoryFields(sender, eArgs);
			
			// Check user modified fields
			check_UserModifiedFields(sender, eArgs);
		}
		
		void StoreTestSuiteName(IniFile ini)
		{
			ini.IniWriteValue("TestData", "TestSuite", TestSuiteComboBox.Text);
		}
		
		void PopulatePCName(IniFile ini)
		{
			pcNameTextBox.Text = ini.IniReadValue("TestData", "PCName");
			if (pcNameTextBox.Text == "")
				bAbortCount = true;
				//NW should be left as blank as setting this overrides host name mapping and host name shorting etc
				//pcNameTextBox.Text = System.Environment.MachineName;
		}
		
		void StorePCName(IniFile ini)
		{
			ini.IniWriteValue("TestData", "PCName", pcNameTextBox.Text);
		}	
#endregion

#region testOptionsFunctions
		// Test Options Functions
		void PopulateKillClients(IniFile ini)
		{
			if (ini.IniReadValue("Options", "ForceKillClients") == "1")
			{
				killClientsCheckBox.Checked = true;
			}
			else
			{
				killClientsCheckBox.Checked = false;
			}
		}
		
		void StoreKillClients(IniFile ini)
		{
			if (killClientsCheckBox.Checked == true)
			{
				ini.IniWriteValue("Options", "ForceKillClients", "1");
			}
			else
			{
				ini.IniWriteValue("Options", "ForceKillClients", "0");
			}
		}
		
		void PopulateTestNotifications(IniFile ini)
		{

			testNotificationsCheckBox.Checked = true;

		}
		
		void StoreTestNotifications(IniFile ini)
		{
			if (testNotificationsCheckBox.Checked == true)
			{
				ini.IniWriteValue("Options", "TestNotifications", "1");
			}
			else
			{
				ini.IniWriteValue("Options", "TestNotifications", "0");
			}
		}
		
		void PopulateBreakOnException(IniFile ini)
		{
			breakOnExceptionCheckBox.Checked = false;	
		}
		
		void StoreBreakOnException(IniFile ini)
		{
			if (breakOnExceptionCheckBox.Checked == true)
			{
				ini.IniWriteValue("Options", "BreakOnException", "1");
			}
			else
			{
				ini.IniWriteValue("Options", "BreakOnException", "0");
			}
		}
		
		void PopulateValidateSWXML(IniFile ini)
		{
			if (ini.IniReadValue("Options", "ValidateSWXML") == "1")
			{
				validateSWXMLCheckBox.Checked = true;
			}
			else
			{
				validateSWXMLCheckBox.Checked = false;
			}
		}
		
		void PopulatePurgeDeals(IniFile ini)
		{
			if (ini.IniReadValue("Options", "PurgeDeals") == "1")
			{
				purgeDealsCheckBox.Checked = true;
			}
			else
			{
				purgeDealsCheckBox.Checked = false;
			}
		}
		
		void StoreValidateSWXML(IniFile ini)
		{
			if (validateSWXMLCheckBox.Checked == true)
			{
				ini.IniWriteValue("Options", "ValidateSWXML", "1");
			}
			else
			{
				ini.IniWriteValue("Options", "ValidateSWXML", "0");
			}
		}
		
		void StorePurgeDeals(IniFile ini)
		{
			if (purgeDealsCheckBox.Checked == true)
			{
				ini.IniWriteValue("Options", "PurgeDeals", "1");
			}
			else
			{
				ini.IniWriteValue("Options", "PurgeDeals", "0");
			}
		}
		
		void PopulateTraceCollector(IniFile ini)
		{
			traceCollectorCheckBox.Checked = true;
		}
		
		void StoreTraceCollector(IniFile ini)
		{
			if (traceCollectorCheckBox.Checked == true)
			{
				ini.IniWriteValue("Logging", "TraceCollector", "1");
			}
			else
			{
				ini.IniWriteValue("Logging", "TraceCollector", "0");
			}
		}
		
		
#endregion
		
#region DebugFunctions
		void StoreDebugLogValues(IniFile ini)
		{
			ini.IniWriteValue("Logging", "DbgLogPath", "\\\\lon7netappdv01-cifs2\\robots\\Logs\\" + pcNameTextBox.Text + "\\QTPLogs\\");
			ini.IniWriteValue("Logging", "DbgLogFilename", pcNameTextBox.Text + "_QTPDebugLog.txt");
			ini.IniWriteValue("Logging", "AddDSToFilename", "0");
			ini.IniWriteValue("Logging", "AddDSToMessage", "1");
			ini.IniWriteValue("Logging", "DBGWriteMethod", "append");
		}	

#endregion

#region timerFunctions
		// Timer/Countdown Related Functions
		public string GetTime()  
		{  
			string TimeInString="";  
			if (iCounter > 0)
			{
				iCounter--;
				TimeInString = iCounter.ToString();
			}
			else
			{
				if (bCountStarted)
				{
					StoreDialogValues();
					StoreTestRunValue(1);
					Application.Exit();
				}
			}
			return TimeInString;
		}  
		
		public void Timer_Tick(object sender,EventArgs eArgs)  
		{  
			if(sender==Clock)  
			{  
				if(!this.rigStatusWorker.IsBusy)
				{
					okButton.Text="OK " + GetTime();        
				}
			}  
		}  
		
		public void StopCountdown(object sender, EventArgs eArgs)
		{
			if (bCountStarted)
			{
				iCounter = 0;
				bCountStarted = false;
			}
		}
		
		public string GetCancelTime()  
		{  
			string TimeInString="";  
			if (iCancelCounter > 0)
			{
				iCancelCounter--;
				TimeInString = iCancelCounter.ToString();
			}
			else
			{
				if (bCancelCountStarted)
				{
					StoreTestRunValue(0);
					Application.Exit();
				}
			}
			return TimeInString;
		}  
		
		public void CancelTimerTick(object sender,EventArgs eArgs)  
		{  
			if(sender==cancelClock)  
			{  
				if(!this.rigStatusWorker.IsBusy)
				{
					cancelButton.Text="Cancel " + GetCancelTime();        
				}
			}  
		}  
		
		public void StopCancelCountdown(object sender, EventArgs eArgs)
		{
			if (bCancelCountStarted)
			{
				iCancelCounter = 0;
				bCancelCountStarted = false;
			}
		}
#endregion
		

#region rigStatusFunctions
		// RigStatus related functions
		public void GetRigStatus(String rig)
		{  
			platformComboBox.Enabled = false;
			updateRigStatusBtn.Enabled = false;
			tmsServerTextBox.BackColor = System.Drawing.Color.White;
			tmsServerTextBox.ForeColor = System.Drawing.Color.Black;
			tmsPortTextBox.BackColor = System.Drawing.Color.White;
			tmsPortTextBox.ForeColor = System.Drawing.Color.Black;
			webServerTextBox.BackColor = System.Drawing.Color.White;
			webServerTextBox.ForeColor = System.Drawing.Color.Black;
			REPOServerTextBox.BackColor = System.Drawing.Color.White;
			REPOServerTextBox.ForeColor = System.Drawing.Color.Black;
			REFEEDtextBox.BackColor = System.Drawing.Color.White;
			REFEEDtextBox.ForeColor = System.Drawing.Color.Black;
			rigStatusStatic.ForeColor = System.Drawing.Color.Black;
			rigStatusStatic.Text = "Updating Rig Status...";
			do
			{
				System.Threading.Thread.Sleep(1000);
			} while (rigStatusWorker.IsBusy);
			rigStatusWorker.RunWorkerAsync();
		}
		
		void rigStatusWorker_DoWork(object sender, EventArgs e)
		{
			XmlDocument config_xml = new XmlDocument();
			config_xml.Load(ConfigXML);
			var rig_status_host = config_xml.SelectSingleNode("config/dialog/rigStatusUpdateHost").InnerText;
			
		    String args = " --host=" + rig_status_host + " --rig=" + RigMgrIDTextbox.Text;
			Process p = new Process();
            p.StartInfo.FileName = @"C:\Python27\python.exe";
            p.StartInfo.RedirectStandardOutput = true;
            p.StartInfo.UseShellExecute = false;
            p.StartInfo.CreateNoWindow = true;
            p.StartInfo.Arguments = @"M:\MarkitWire_QTP\Auto_Python\KeywordTest\rig_status\rig_status_client.py " + args;
            p.Start();
            StreamReader s = p.StandardOutput; 
            String output = s.ReadToEnd();
            if (output == "")
            {
            	output = "<RigStatus><Error>No result returned from rig_status_client.py</Error></RigStatus>";
            }
            byte[] encodedString = Encoding.UTF8.GetBytes(output);
            MemoryStream ms = new MemoryStream(encodedString);
			ms.Flush();
			ms.Position = 0;
            XmlDocument doc = new XmlDocument();
            doc.Load(ms);            
            this.RigStatus = doc;
            p.WaitForExit();
		}
		
		void rigStatusWorker_RunWorkerCompleted(object sender, EventArgs e)
		{
			if (this.RigStatus.SelectSingleNode("//RigStatus/Error") != null)
			{
				rigStatusStatic.ForeColor = System.Drawing.Color.Red;
				rigStatusStatic.Text = "Error occurred updating Rig Status. For details see \\\\filerc-wyn\\robots\\Logs\\" + System.Environment.MachineName + "\\RigStatus\\rigStatus.log";
			}
			else
			{
				rigStatusStatic.ForeColor = System.Drawing.Color.Black;
				rigStatusStatic.Text = "Successfully updated Rig Status.";
				ColourCodeRigDetails();
			}
			
			platformComboBox.Enabled = true;
			updateRigStatusBtn.Enabled = true;
		    UpdateOKBtnForRigStatus();
		    UpdateCancelBtnForRigStatus();
		    
		}

		public void UpdateOKBtnForRigStatus()
		{
			if (!bOKDisabledMandatoryCheck)
			{
				if (bRigStatusSkipped)
				{
					this.EnableOKButton();
					bAbortCount = false;
					iCounter = iCounterXML;
					bCountStarted = true;
				}
				else if (bAnyRigItemDown)
				{
					DisableOKButton();
					iCounter = 0;
					bCountStarted = false;
				}
				else
				{
					this.EnableOKButton();
					iCounter = iCounterXML;
					bCountStarted = true;
					bAbortCount = false;
				}
				if (bStopCountdownClicked)
				{
					iCounter = 0;
					bCountStarted = false;
				}
			}
		}
		
		public void UpdateCancelBtnForRigStatus()
		{
			if (bAnyRigItemDown) // if rig is down
			{
				if (!bLongWaitForCancel) // and Cancel's long wait has not been set before
				{
					bLongWaitForCancel = true; // then set it
					iCancelCounter = iLongCancelCounter;
				}
			}
			else
			{
				if (!bShortWaitForCancel) // and Cancel's short wait has not been set before
				{
					bShortWaitForCancel = true; // then set it
					iCancelCounter = iCancelCounterXML;		
				}
			}
			if (bStopCountdownClicked)
			{
				iCancelCounter = 0;
				bCancelCountStarted = false;
			}
		}
		
		public void ColourCodeRigDetails()
		{
			this.bAnyRigItemDown = false;

			if (this.RigStatus.SelectSingleNode("//RigStatus/TMS[text()='Up']") != null)
			{
				tmsServerTextBox.BackColor = System.Drawing.Color.Green;
				tmsServerTextBox.ForeColor = System.Drawing.Color.White;
				tmsPortTextBox.BackColor = System.Drawing.Color.Green;
				tmsPortTextBox.ForeColor = System.Drawing.Color.White;
			}
			else
			{
				if (this.RigStatus.SelectSingleNode("//RigStatus/TMS[text()='Down']") != null)
				{
					this.bAnyRigItemDown = true;
					tmsServerTextBox.BackColor = System.Drawing.Color.Red;
					tmsServerTextBox.ForeColor = System.Drawing.Color.White;
					tmsPortTextBox.BackColor = System.Drawing.Color.Red;
					tmsPortTextBox.ForeColor = System.Drawing.Color.White;
				}
			}
			if (this.RigStatus.SelectSingleNode("//RigStatus/WEB[text()='Up']") != null)
			{
				webServerTextBox.BackColor = System.Drawing.Color.Green;
				webServerTextBox.ForeColor = System.Drawing.Color.White;
			}
			else
			{
				if (this.RigStatus.SelectSingleNode("//RigStatus/WEB[text()='Down']") != null)
				{
					this.bAnyRigItemDown = true;
					webServerTextBox.BackColor = System.Drawing.Color.Red;
					webServerTextBox.ForeColor = System.Drawing.Color.White;
				}
			}
			if (this.RigStatus.SelectSingleNode("//RigStatus/REPO[text()='Up']") != null)
			{
				REPOServerTextBox.BackColor = System.Drawing.Color.Green;
				REPOServerTextBox.ForeColor = System.Drawing.Color.White;
			}
			else
			{
				if (this.RigStatus.SelectSingleNode("//RigStatus/REPO[text()='Down']") != null)
				{
					this.bAnyRigItemDown = true;
					REPOServerTextBox.BackColor = System.Drawing.Color.Red;
					REPOServerTextBox.ForeColor = System.Drawing.Color.White;
				}
			}
			if (this.RigStatus.SelectSingleNode("//RigStatus/REFEED[text()='Up']") != null)
			{
				REFEEDtextBox.BackColor = System.Drawing.Color.Green;
				REFEEDtextBox.ForeColor = System.Drawing.Color.White;
			}
			else
			{
				if (this.RigStatus.SelectSingleNode("//RigStatus/REFEED[text()='Down']") != null)
				{
					this.bAnyRigItemDown = true;
					REFEEDtextBox.BackColor = System.Drawing.Color.Red;
					REFEEDtextBox.ForeColor = System.Drawing.Color.White;
				}
			}
		}
		
		public void ApplyNoColourRigDetails()
		{
			this.bAnyRigItemDown = false;
			tmsServerTextBox.BackColor = System.Drawing.Color.White;
			tmsServerTextBox.ForeColor = System.Drawing.Color.Black;
			tmsPortTextBox.BackColor = System.Drawing.Color.White;
			tmsPortTextBox.ForeColor = System.Drawing.Color.Black;
			webServerTextBox.BackColor = System.Drawing.Color.White;
			webServerTextBox.ForeColor = System.Drawing.Color.Black;
			REPOServerTextBox.BackColor = System.Drawing.Color.White;
			REPOServerTextBox.ForeColor = System.Drawing.Color.Black;
			REFEEDtextBox.BackColor = System.Drawing.Color.White;
			REFEEDtextBox.ForeColor = System.Drawing.Color.Black;
			UpdateOKBtnForRigStatus();
		}
		
		public void DisplayRigStatus(String rig)
		{
			if (rig == "")
			{
				rigStatusStatic.ForeColor = System.Drawing.Color.Black;
				rigStatusStatic.Text = "Skipping Rig Status checking.";
				ApplyNoColourRigDetails();
				bRigStatusSkipped = true;
			}
			else
			{
				bRigStatusSkipped = false;
				GetRigStatus(rig);				
			}
		}
		
		void rigStatusUpdateTrigger(object sender, EventArgs e)
		{
			DisplayRigStatus(RigMgrIDTextbox.Text);
			UpdateOKBtnForRigStatus();
		}
		
		public string GetRigStatusTime()  
		{  
			string TimeInString="";  
			if (iRigStatusCounter > 0)
			{
				iRigStatusCounter--;
				TimeInString = iRigStatusCounter.ToString();
			}
			else
			{
				// Reset Counter and start again
				iRigStatusCounter = iRigStatusCounterXML;
				DisplayRigStatus(RigMgrIDTextbox.Text);
				UpdateOKBtnForRigStatus();
			}
			return TimeInString;
		}  
		
		public void rigStatusTimer_Tick(object sender,EventArgs eArgs)  
		{  
			if(sender==RigStatusClock)  
			{  
				if(!this.rigStatusWorker.IsBusy)
				{
					updateRigStatusBtn.Text = "Updating Rig Status in " + GetRigStatusTime();
				}
			}  
		}  
		
#endregion		
	}
}