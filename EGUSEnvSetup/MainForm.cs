/*
 * Created by SharpDevelop.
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
using Ini;

namespace EGUSEnvSetup
{
	/// <summary>
	/// Description of MainForm.
	/// </summary>
	public partial class MainForm : Form
	{
		Timer Clock;  
		Timer cancelClock;
		int iCounter;
		int iCounterXML;
		int iCancelCounter;
		int iCancelCounterXML;
		bool bCountStarted = false;
		bool bCancelCountStarted = false;
		bool bAbortCount = false;
		bool bAbortCancelCount = false;
		bool bDisableOK = false;
		bool bDialogShown = false;
		bool bShortWaitForCancel = false;
		bool bStopCountdownClicked = false;
		bool bOKDisabledMandatoryCheck = false;
		String ConfigXML = @"M:\MarkitWire_QTP\EGUSEnvSetup\bin\Release\config.xml";
		//String ConfigXML = @"N:\Perforce\Testing\MarkitWire_QTP\EGUSEnvSetup\bin\Release\config.xml";
		
		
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
			ReloadEGUSUIAddress();

			// Web Client Section
			populate_browserComboBox(ini);
			
			// Paths Section
			PopulateTestArea(ini);
			PopulateTestSuiteName(ini);
			PopulatePCName(locini);
			
			// Test Options Section
			
			if (bDisableOK == true)
			{
				DisableOKButton();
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
		// Buttons
		void DisableOKButton()
		{
			okButton.Enabled = false;
		}
		
		void EnableOKButton()
		{
			okButton.Enabled = true;
		}
		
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
			pcNameTextBox.Text = System.Environment.MachineName;
		}
		
		public void UpdateOKBtn()
		{
			if (!bOKDisabledMandatoryCheck)
			{
				if (bStopCountdownClicked)
				{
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
			}
		}
		
		public void UpdateCancelBtn()
		{
			
			if (!bShortWaitForCancel) // and Cancel's short wait has not been set before
			{
				bShortWaitForCancel = true; // then set it
				iCancelCounter = iCancelCounterXML;		
			}
			
			if (bStopCountdownClicked)
			{
				iCancelCounter = 0;
				bCancelCountStarted = false;
			}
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
			
			// Paths Section
			StoreEGUSUIAddress(ini);
			StoreTestArea(ini);
			StoreTestBasePath(ini);
			StoreTestSuiteName(ini);
			StorePCName(ini);
			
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
				//ReloadIsCustomerFacingCheckbox();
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
			ReloadEGUSUIAddress();
			bDisableOK = false;
			EnableOKButton();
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
			
			if (serverVersionComboBox.Items.Contains(ini.IniReadValue("Server", "ServerVersion")))
			{
				serverVersionComboBox.Text = ini.IniReadValue("Server", "ServerVersion");
				bDisableOK = false;
				UpdateOKBtn();
			}
			else
			{
				serverVersionComboBox.Text = ini.IniReadValue("Server", "ServerVersion");
				bDisableOK = true;
				bAbortCount = true;
			}
		}
		
		void SelectServerVersionCombo(object sender, EventArgs e)
		{
			StopCountdown(sender, e);
			bDisableOK = false;
			EnableOKButton();
		}
		
		void StoreServerVersionCombo(IniFile ini)
		{
			ini.IniWriteValue("Server", "ServerVersion", serverVersionComboBox.Text);
		}
		
		void PopulateEGUSUIAddress(IniFile ini)
		{
			egusUIAddressTextBox.Text = ini.IniReadValue("Client", "WEBUIAddress");
		}
		
		void ReloadEGUSUIAddress()
		{
			egusUIAddressTextBox.Clear();

			XmlDocument doc = new XmlDocument();
			doc.Load(ConfigXML);
			XmlNodeList nodeList = doc.SelectNodes("config/platforms/platform");
				
			foreach(XmlNode node in nodeList)
			{
				if (platformComboBox.Text == node.SelectSingleNode("description").InnerText)
				{	
					egusUIAddressTextBox.Text = node.SelectSingleNode("webUIAddress").InnerText;
				}
			}
		}
		
		void StoreEGUSUIAddress(IniFile ini)
		{
			ini.IniWriteValue("Client", "WEBUIAddress", egusUIAddressTextBox.Text);
		}
#endregion


#region webClient

		void store_browserComboBox(IniFile ini)
		{
			ini.IniWriteValue("Client", "Browser", browserComboBox.Text);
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
		
		void SelectBrowserCombo(object sender, EventArgs e)
		{
			StopCountdown(sender, e);
			bDisableOK = false;
			EnableOKButton();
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
				UpdateOKBtn();
				bDisableOK = false;
				bAbortCount = false;
				bAbortCancelCount = false;				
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
				//SBS StopCancelCountdown(sender,eArgs);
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
			
			bCountStarted = false;
			testAreaComboBox.Text = ini.IniReadValue("TestData", "TestArea");
			if (testAreaComboBox.Text == "")
				// Apply default of ukrobot release area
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
			bDisableOK = false;
			ReloadTestBasePath();
			EnableOKButton();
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
			{
				DisableOKButton();
			}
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
			bCountStarted = false;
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
		
#region DebugFunctions
		void StoreDebugLogValues(IniFile ini)
		{
			ini.IniWriteValue("Logging", "DbgLogPath", "\\\\filerc-wyn\\robots\\Logs\\" + pcNameTextBox.Text + "\\QTPLogs\\");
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
				okButton.Text="OK " + GetTime();        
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
				cancelButton.Text="Cancel " + GetCancelTime();        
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
	}
}