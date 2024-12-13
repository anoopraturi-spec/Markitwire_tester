import smtplib
import os
import uuid
from core.logs import logged
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from email.mime.text import MIMEText
from email.header import Header


class EmailReport(object):
    """ A class used to generate an email report.

        Every element of the report is represented in a table .
    """
    def __init__(self):
        self.email_body = """<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01//EN" "http://www.w3.org/TR/html4/strict.dtd">
                             <html>
                               <head>
                                 <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
                                 <title></title>
                                 <style type="text/css">
                                   #outlook a {padding:0;}
                                   body {
                                        width:100%
                                        !important;
                                        -webkit-text-size-adjust:100%;
                                        -ms-text-size-adjust:100%;
                                        margin:0;
                                        padding:0;
                                        }
                                    /* force default font sizes */
                                   .ExternalClass {
                                        width:100%;
                                        }
                                   .ExternalClass, .ExternalClass p, .ExternalClass span,
                                   .ExternalClass font, .ExternalClass td, .ExternalClass div {
                                        line-height: 100%;
                                        }
                                   /* Hotmail */
                                   table td {
                                        border-collapse: collapse;
                                        }
                                   @media only screen and (min-width: 600px) {
                                       .maxW {
                                             width:600px !important;
                                            }
                                       }
                                 </style>
                               </head>
                               <body style="margin: 0px; padding: 0px; -webkit-text-size-adjust:none;
                               -ms-text-size-adjust:none;" leftmargin="0" topmargin="0" marginwidth="0"
                               marginheight="0" bgcolor="#FFFFFF">

                               <table bgcolor="#FFFFFF" width="100%" border="0" align="left" cellpadding="0"
                                      cellspacing="0">
                                 <tr>
                                   <td valign="top">
                                     <!--[if (gte mso 9)|(IE)]>
                                     <table width="600" align="center" cellpadding="0" cellspacing="0" border="0">
                                       <tr>
                                         <td valign="top">
                                     <![endif]-->
                                     <table width="100%" class="maxW" style="max-width: 600px; margin: auto;"
                                     border="0" align="center" cellpadding="0" cellspacing="0">
                                       <tr>
                                         <td valign="top" align="center">
                                           <table width="100%" border="0" cellpadding="0" cellspacing="0"
                                                  bgcolor="#FFFFFF">
                                             <tr>
                                               <td>"""

        self.msg = MIMEMultipart('related')
        self.msg_alternative = MIMEMultipart('alternative')
        self.msg.attach(self.msg_alternative)

    @logged()
    def send(self, from_address, to_address, subject):
        """ Email the report. """

        self.email_body += "<br>"

        self.add_link('https://confluence.markit.com/display/MSERV/Email+Reporting+Framework',
                      'How was this email generated?',
                      'center',
                      '#BBBBBB')

        self.email_body += """</td>
                          </tr>
                          </table>
                          </td></tr></table>
                          <!--[if (gte mso 9)|(IE)]>
                          </td></tr></table>
                          <![endif]-->
                          </td></tr></table></body></html>"""

        self.msg['Subject'] = Header(unicode(subject, 'utf-8'), 'utf-8')
        self.msg['From'] = from_address
        self.msg['To'] = to_address.replace(';', ', ')

        msg_text = MIMEText(u'[image: {title}]'.format(title=u'Report does not support plain text'), 'plain', 'utf-8')
        self.msg_alternative.attach(msg_text)

        message = MIMEText(unicode(self.email_body, 'latin-1'), 'html', 'utf-8')
        self.msg_alternative.attach(message)

        s = smtplib.SMTP('uksmtp.markit.partners')
        s.sendmail(from_address, to_address.split(';'), self.msg.as_string())

    @logged()
    def add_table(self, headers, rows, text_colors=None, width_percent=100):
        self.email_body += """<table width="{w}%" border="0" cellpadding="0" cellspacing="0">
                                <tr>""".format(w=width_percent)

        for h in headers:
            self.email_body += self._get_text_td(text=h, color='#EEEEEE', bgcolor='#3060A0')

        self.email_body += '</tr>'

        for i in range(0, len(rows)):
            self.email_body += '<tr>'

            if i % 2 == 0:
                bgcolor = '#FFFFFF'
            else:
                bgcolor = '#EEEEEE'

            # The user can override the row colour by providing a list containing updated colours
            if text_colors:
                color = text_colors[i]
            else:
                color = '#252525'

            for value in rows[i]:
                self.email_body += self._get_text_td(text=value, color=color, bgcolor=bgcolor)

            self.email_body += '</tr>'

        self.email_body += '</table>'

    @logged()
    def generate_image(self, filename):
        """ Add the image to the report. """

        cid = str(uuid.uuid4())

        with open(filename, 'rb') as f:
            image = MIMEImage(f.read(), name=os.path.basename(filename))
            self.msg.attach(image)

        image.add_header('Content-ID', '<{c}>'.format(c=cid))

        return """<img src="cid:{cid}" style="width:auto; height:auto">""".format(cid=cid)

    @logged()
    def add_image(self, filename):
        """ Add the image to the report. """

        self.email_body += """<table width="100%" border="0" cellpadding="0" cellspacing="0">
                                <tr>
                                  <td colspan="20" align="center" bgcolor="#FFFFFF">
                                    {img}
                                  </td>
                                </tr>
                              </table>""".format(img=self.generate_image(filename))

    @logged()
    def add_heading(self, text, align='center', font_size='20', font_weight='normal'):
        """ Add a heading to the report. """

        self.email_body += """<table width="100%" border="0" cellpadding="0" cellspacing="0">
                                <tr><br>{td}</tr>
                              </table>""".format(td=self._get_text_td(text=text,
                                                                      align=align,
                                                                      color='#3060A0',
                                                                      font_size=font_size,
                                                                      colspan='20',
                                                                      font_weight=font_weight))

    @logged()
    def add_text(self, text, color='#252525'):
        """ Add a line of text to the report. """

        text = text.replace('\n', '<br>')

        self.email_body += """<table width="100%" border="0" cellpadding="0" cellspacing="0">
                                <tr>{td}</tr>
                              </table>""".format(td=self._get_text_td(text, color=color, colspan='20'))

    @staticmethod
    @logged()
    def _get_text_td(text, align='left', color='#252525', bgcolor='#FFFFFF',
                     font_size='12', colspan='1', font_weight='normal'):

        return """<td align="{align}"
                      colspan="{colspan}"
                      width="100%"
                      bgcolor="{bgcolor}"
                      style="font-family: Verdana, Geneva, Helvetica, Arial, sans-serif;
                      font-size: {font_size}px;
                      color: {colour};
                      font-weight: {font_weight};
                      padding:5px;
                      padding-right:5;">{text}</td>""".format(text=text,
                                                              align=align,
                                                              colour=color,
                                                              colspan=colspan,
                                                              bgcolor=bgcolor,
                                                              font_size=font_size,
                                                              font_weight=font_weight)

    @logged()
    def add_image_text_pane_right(self, text, filename):
        """ Add a pane with text on the left and an image on the right. """

        self.email_body += """<table width="100%" border="0" cellpadding="0" cellspacing="0">
                                <tr>"""

        self.email_body += self._get_text_td(text=text, color='#252525', bgcolor='#FFFFFF')

        self.email_body += """<td align="left"
                  colspan="1"
                  width="100%"
                  padding:5px;
                  padding-right:5;">{image}</td>""".format(image=self.generate_image(filename))

        self.email_body += '</tr>'

        self.email_body += '</table>'

    @logged()
    def add_image_link(self, link, filename):
        """ Add a image which has a link. """

        self.email_body += """<table width="100%" border="0" cellpadding="0" cellspacing="0">
                                <tr><td><a href="{link}">{image}</a></td></tr>
                              </table>""".format(link=link,
                                                 image=self.generate_image(filename))

    @logged()
    def add_link(self, link, text, align='left', color='#252525', bgcolor='#FFFFFF',
                font_size='12', colspan='1', font_weight='normal'):
        """ Add a link with the specified style. """

        self.email_body += """<table width="100%" border="0" cellpadding="0" cellspacing="0">
                                <tr><td align="{align}"
                                        colspan="{colspan}"
                                        width="100%"
                                        bgcolor="{bgcolor}"
                                        style="font-family: Verdana, Geneva, Helvetica, Arial, sans-serif;
                                        font-size: {font_size}px;
                                        color: {colour};
                                        font-weight: {font_weight};
                                        padding:0px;
                                        padding-right:0;">
                                        <a href="{link}" style="color: {colour}; text-decoration:none;">{text}</a>
                                    </td>
                                </tr>
                              </table>""".format(link=link,
                                                 text=text,
                                                 font_size=font_size,
                                                 colour=color,
                                                 align=align,
                                                 font_weight=font_weight,
                                                 bgcolor=bgcolor,
                                                 colspan=colspan)