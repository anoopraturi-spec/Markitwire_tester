using System;  
using System.Windows.Forms;  
using System.Drawing;  

namespace TimerExample
{
	class TimerDemo:Form  
	{  
	  Timer Clock;  
	  Label lbTime=new Label();  
	  int iCounter = 20;
	  	
	  public TimerDemo()  
	  {  
	    Clock=new Timer();  
	    Clock.Interval=1000;  
	    Clock.Start();  
	    Clock.Tick+=new EventHandler(Timer_Tick);  
	 
	    this.Controls.Add(lbTime);  
	    lbTime.BackColor=Color.Black;  
	    lbTime.ForeColor=Color.Red;  
	    lbTime.Font=new Font("Times New Roman",15);  
	    lbTime.Text=GetTime();  
	  }  
	 
	  public string GetTime()  
	  {  
	    string TimeInString="";  
	    if (iCounter > 0)
	    {
	    	iCounter--;
	    }
	    else
	    {
	    	Application.Exit();
	    }
	    TimeInString = iCounter.ToString();
	    return TimeInString;
	  }  
	 
	  public void Timer_Tick(object sender,EventArgs eArgs)  
	  {  
	    if(sender==Clock)  
	    {  
	      lbTime.Text=GetTime();        
	    }  
	  }  
	 
	  public static void Main2()  
	  {  
	    Application.Run(new TimerDemo());  
	  }  
	}
}  