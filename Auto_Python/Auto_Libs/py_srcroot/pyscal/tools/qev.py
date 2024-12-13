#! /usr/bin/env python

from PySide import QtGui, QtCore

import copy
import os
import sets
import sys
import time

import _pyscal
import pyscal
import pyscal.factoryplus

fw = pyscal.factoryplus.FactoriesWrapper()

def attributeValidValues(entity, attribute, sideId=None):

    if sideId is None:
        sideId = entity.sideId

    env = _pyscal.ExpressionEnvironment(entity.entity, sideId)
    dt = entity.entity.GetAttributeDataType(attribute, sideId, True)
    return dt.GetValidValuesStrings(env)

updateMutex = QtCore.QMutex(QtCore.QMutex.Recursive)
g_updatingFlag = False

# Code pinched from somewhere on the net. Used to update when
# template files are modified
class UpdateThread(QtCore.QThread):

    def __init__(self, win, paths, delay):
        QtCore.QThread.__init__(self)

        self.win = win
        self.paths = paths
        self.delay = delay
        self.keepGoing = True

    def stop(self):
        self.keepGoing = False

    def onChange(self, changed, removed):
        self.emit(QtCore.SIGNAL('entityTypeChanged()'))

    def run(self):

        all_files = {}
        def f (unused, dirname, files):
            # Traversal function for directories
            for filename in files:
                path = os.path.join(dirname, filename)

                try:
                    t = os.stat(path)
                except os.error:
                    # If a file has been deleted between os.path.walk()
                    # scanning the directory and now, we'll get an
                    # os.error here.  Just ignore it -- we'll report
                    # the deletion on the next pass through the main loop.
                    continue

                mtime = remaining_files.get(path)
                if mtime is not None:
                    # Record this file as having been seen
                    del remaining_files[path]
                    # File's mtime has been changed since we last looked at it.
                    if t.st_mtime > mtime:
                        changed_list.append(path)
                else:
                    # No recorded modification time, so it must be
                    # a brand new file.
                    changed_list.append(path)

                # Record current mtime of file.
                all_files[path] = t.st_mtime

        # Main loop
        rescan = False
        print 'UpdateThread monitoring paths %s' % self.paths
        firstTime = True
        while self.keepGoing:
            changed_list = []
            remaining_files = all_files.copy()
            all_files = {}
            for path in self.paths:
                os.path.walk(path, f, None)
            removed_list = remaining_files.keys()
            if rescan:
                rescan = False
            elif changed_list or removed_list:
                if firstTime:
                    firstTime = False
                else:
                    print 'changed_list: %s' % changed_list
                    print 'removed_list: %s' % removed_list
                    rescan = self.onChange(changed_list, removed_list)

            time.sleep(self.delay)

#############################################################################
# Real code starts here
#
def rectStr(rect):
    return "(%i, %i, %i, %i)" % (rect.m_left, rect.m_top, rect.m_right, rect.m_bottom)

#(UpdatePageEvent, EVT_UPDATE_PAGE) = wx.lib.newevent.NewEvent()


class Settings(object):
    """Global settings"""
    def __init__(self):
        self.setTcClientMode()
        self.enableDisabledControls = False

    def setTcClientMode(self):
        self.font = QtGui.QFont('Tahoma', 8)
        if not self.font.exactMatch():
            self.font = QtGui.QFont('Serif', 8)

        self.fudgeBaseUnits = True
        self.baseUnitsX = 7
        self.baseUnitsY = 14

class AttributeUpdater(QtCore.QObject):

    def __init__(self, owner, attributeName, widget):
        QtCore.QObject.__init__(self)
        self.owner = owner
        self.attributeName = attributeName
        self.widget = widget

    def updateAttribute(self, value=None):
        if value is None:
            value = self.widget.text()
        current = self.owner.entity[self.attributeName]
        if isinstance(value, basestring):
            if current is None:
                current = ""
            if str(value) != str(current):
                print 'Updating attribute "%s" "%s" -> "%s"' % (self.attributeName, current, value)
                self.owner.entity[self.attributeName] = str(value)
                self.emit(QtCore.SIGNAL('entityChanged()'))
        else:
            state = {
                QtCore.Qt.Unchecked: False,
                QtCore.Qt.Checked: True,
            }[value]
            if state != current:
                print 'Updating boolean attribute "%s" "%s" -> "%s"' % (self.attributeName, current, state)
                self.owner.entity[self.attributeName] = state
                self.emit(QtCore.SIGNAL('entityChanged()'))

class PageWidget(QtGui.QWidget):
    """One of the panels that displays a PDF page"""

    def mapDialogRect(self, rect):
        """This is used to calculate the rects manually when
        the base units are overridden in the settings. This is
        necessary for example to mimic the tc client
        """

        # From MSDN docs
        left = (rect.m_left * settings.baseUnitsX) / 4
        right = (rect.m_right * settings.baseUnitsX) / 4
        top = (rect.m_top * settings.baseUnitsY) / 8
        bottom = (rect.m_bottom * settings.baseUnitsY) / 8

        return (left, right, top, bottom)

    def posFromRect(self, rect):
        if settings.fudgeBaseUnits:
            left, right, top, bottom = self.mapDialogRect(rect)
            return QtCore.QPoint(left, top)

        #return wx.DLG_PNT(self, wx.Point(rect.m_left, rect.m_top))
        raise NotImplementedError()

    def sizeFromRect(self, rect):
        if settings.fudgeBaseUnits:
            left, right, top, bottom = self.mapDialogRect(rect)
            return QtCore.QSize(right - left, bottom - top)

        #return wx.DLG_SZE(self, wx.Size(rect.m_right - rect.m_left, rect.m_bottom - rect.m_top))
        raise NotImplementedError()

    def onTextChanged(self, widget):
        #widget = evt.GetEventObject()
        control, dirty = self.controlMap[widget]
        assert widget
        self.controlMap[widget] = (control, True)

    def onCheckBoxChange(self, widget):
        #widget = evt.GetEventObject()
        control, dirty = self.controlMap[widget]
        self.entity[control.GetAttributeName()] = widget.IsChecked()
        self.update()

    def syncScreenControlWithControlDef(self, widget, control):
        """Syncronise a screen control with a PDF::Control, creating the
        screen control if necessary. """

        assert control

        # hackery: try a c++ dynamic_cast to a PDF::BoundControl
        boundControl = _pyscal.ControlDefToBoundControlDef(control)
        if boundControl:
            control = boundControl

        controlType = control.GetControlType()
        promptValue = unicode(control.GetPrompt(self.env), 'latin1')

        # The point of a bound control is that it is associate with
        # an underlying PDF attribute
        if boundControl:
            value = self.entity[boundControl.GetAttributeName()]
        else:
            value = None

        # Get the rect of the control from PDF and transform it into
        # coordinates within this window
        rect = _pyscal.ViewRect()
        control.GetRect(self.env, self.rowHeights, rect)
        size = self.sizeFromRect(rect)
        pos = self.posFromRect(rect)

        widgetValueChangedEvent = None

        # Depending on the control type reported by PDF update a widget
        # of the appropriate type, either creating a new one or updating
        # an existing one
        if controlType == _pyscal.CT_Edit:
            widgetValueChangedEvent = 'editingFinished()'
            if value is None:
                value = ''
            if widget is None:
                widget = QtGui.QLineEdit(str(value), self)
            else:
                widget.setText(str(value))

        elif controlType in (_pyscal.CT_ComboBox, _pyscal.CT_MultiCombo): # TODO: Handle multi-combo properly, not sure how
            widgetValueChangedEvent = 'currentIndexChanged(QString)'
            if value is None:
                value = ''
            if widget is None:
                widget = QtGui.QComboBox(self)
                # I don't think it makes sense to have a non-bound control
                # with a control type of combo box
                assert boundControl

                if boundControl:
                    #for i in range(widget.count(), 0):
                    #    widget.removeItem(i)
                    #
                    # TODO: It's no good just setting the combo box items
                    # when the widget is created, they need to be updated
                    # during updates as well

                    # Insert valid values for attribute into combo
                    validValues = attributeValidValues(entity, boundControl.GetAttributeName())
                    for valueIter in reversed(validValues):
                        widget.insertItem(-1, valueIter)
                    if len(validValues) > 0:
                        ## set the value for the combo box. If its
                        ## blank insert a blank value into the box
                        try:
                            index = validValues.index(str(value))
                            print 'setting current index'
                        except:
                            widget.insertItem(-1, '')
                            index = 0
                        widget.setCurrentIndex(index)


        elif controlType == _pyscal.CT_Static:
            if widget is None:
                widget = QtGui.QLabel(promptValue, self)
            else:
                widget.text = promptValue

        elif controlType == _pyscal.CT_Calendar:
            if value:
                date = QtCore.QDate(value.year, value.month, value.day)
            else:
                date = QtCore.QDate()
            if widget is None:
                widget = QtGui.QDateEdit(date, self)
            else:
                if value:
                    widget.setDate(date)

        elif controlType == _pyscal.CT_CheckBox:
            widgetValueChangedEvent = 'stateChanged(int)'
            if widget is None:
                widget = QtGui.QCheckBox(promptValue, self)
                self.connect(widget, QtCore.SIGNAL('toggled(bool)'), self.onCheckboxToggled)
            else:
                print 'Setting checkbox text = "%s"' % promptValue
                widget.setText(promptValue)
            if value:
                print 'Checking checkbox for control ', control.GetName()
                widget.setCheckState(QtCore.Qt.Checked)
            else:
                print 'Unchecking checkbox for control ', control.GetName()
                widget.setCheckState(QtCore.Qt.Unchecked)

        elif controlType == _pyscal.CT_Grid:
            if widget is None:
                print 'Creating QTableWidget'
                widget = QtGui.QTableWidget(3, 3, self)

        elif controlType == _pyscal.CT_Button:
            if widget is None:
                widget = QtGui.QPushButton(promptValue, self)
            else:
                widget.setText(promptValue)

        elif controlType == _pyscal.CT_GroupBox:
            if widget is None:
                widget = QtGui.QGroupBox(promptValue, self)
            else:
                widget.setTitle(promptValue)

        elif controlType == _pyscal.CT_Unknown:
            print 'WARNING: Control "%s" has type CT_Unknown' % name

        else:
            print 'WARNING: No mapping for PDF::ControlType = ', controlType


        if widget is not None:

            # If it doesn't already have one create an AttributeUpdater instance
            # for the widget. The AttributeUpdater reacts to changes in the control
            # by updating the entity and calling refresh again
            if not hasattr(widget, 'updater') and widgetValueChangedEvent is not None:
                print 'Creating AttributeUpdater for "%s" widgetValueChangedEvent = "%s"' % (str(boundControl.GetAttributeName()), widgetValueChangedEvent)
                updater = AttributeUpdater(self, str(boundControl.GetAttributeName()), widget)
                widget.updater = updater
                updater.connect(widget, QtCore.SIGNAL(widgetValueChangedEvent), updater.updateAttribute)
                self.connect(updater, QtCore.SIGNAL('entityChanged()'), self.onEntityChanged)

            self.controlMap[widget] = (control, False)

            # Move/resize the control
            if widget.pos != pos:
                widget.move(pos)
            if widget.size != size:
                widget.resize(size)
            if not widget.isVisible():
                widget.show()

            # Read-onlyness of control
            if boundControl:
                readOnly = control.IsReadOnly() or not boundControl.IsEnabledFor(self.env)
                if hasattr(widget, 'setReadOnly'):
                    widget.setReadOnly(readOnly)
                    print 'Setting background role for "%s"' % str(boundControl.GetAttributeName())
                    widget.setBackgroundRole(QtGui.QPalette.Window)
                elif hasattr(widget, 'setEditable'):
                    widget.setEditable(not readOnly)
                elif hasattr(widget, 'setEnabled'):
                    widget.setEnabled(not readOnly)

                # Enabled/Disable control
                # Controls that are actually disabled are a real PITA as you don't
                # get events or tooltips, so just grey them out instead
                if not boundControl.IsEnabledFor(self.env):
                    widget.enabled = False

            # Add prompt
            promptRect = _pyscal.ViewRect()
            control.GetPromptRect(self.env, self.rowHeights, promptRect)

            if not controlType == _pyscal.CT_CheckBox:
                promptSize = self.sizeFromRect(promptRect)
                promptPos = self.posFromRect(promptRect)
                if widget not in self.promptMap:
                    promptCtrl = QtGui.QLabel(promptValue + ':', self)
                    self.promptMap[widget] = promptCtrl
                else:
                    promptCtrl = self.promptMap[widget]
                    promptCtrl.setText(promptValue + ':')

                # Move, resize and show the prompt
                promptCtrl.move(promptPos)
                promptCtrl.resize(promptSize)
                if not promptCtrl.isVisible():
                    promptCtrl.show()

            # Tooltip
            #
            controlType = control.GetControlType()
            try:
                boundControl = _pyscal.ControlDefToBoundControlDef(control)
                nameString = "%s\nattribute: %s" % (control.GetName(), boundControl.GetAttributeName())
            except:
                nameString = "%s (not bound to an attribute)" % control.GetName()

            properties = control.GetPropertyData()

            toolTipText = unicode()
            toolTipText += nameString + u'\n'
            toolTipText += 'x expression: %s\n' % properties.m_x.GetExpressionString()
            toolTipText += 'x: %s\n' % control.GetX(self.env)
            toolTipText += 'y expression: %s\n' % properties.m_y.GetExpressionString()
            toolTipText += 'y: %s\n' % control.GetY(self.env)
            toolTipText += 'type: %s\n' % controlType
            toolTipText += 'rect (dlg units): %s\n' % rectStr(rect)
            toolTipText += 'pos (pixels): %s\n' % pos
            toolTipText += 'size (pixels): %s\n' % size
            toolTipText += 'prompt expression: %s\n' % unicode(properties.m_prompt.GetExpressionString(), 'latin1')
            toolTipText += 'prompt: %s\n' % promptValue
            toolTipText += 'prompt rect: %s\n' % rectStr(promptRect)
            toolTipText += 'read only: %s\n' % control.IsReadOnly()
            toolTipText += 'IsShownFor: %s\n' % control.IsShownFor(self.env)

            widget.setToolTip(toolTipText)


        return widget, control

    def onCheckboxToggled(self, checked):
        print 'onCheckboxToggled ', checked

    def onEntityChanged(self):

        global g_updatingFlag
        if not g_updatingFlag:
            self.update()
        self.emit(QtCore.SIGNAL('entityChanged()'))

    def update(self, entityRefreshed=False):

        global updateMutex, g_updatingFlag
        updateMutex.lock()
        assert not g_updatingFlag
        g_updatingFlag = True
        try:

            self.setFont(settings.font)

            pageName = self.page.GetName()
            viewName = self.page.GetViewDef().GetName()

            self.rowHeights = _pyscal.std_vector_int()
            self.page.GetRowHeights(self.env, self.rowHeights)

            def deleteWidget(widget):
                promptCtrl = self.promptMap[widget]
                assert promptCtrl
                promptCtrl.close()
                del self.promptMap[widget]
                #widget.show(False)
                widget.close()
                del self.controlMap[widget]
                del widget

            if entityRefreshed:

                # Unbind widgets from controls (which are about to die with their
                # entity) and temporarily rebind them to their names so we can
                # look them up again in the new entity
                for widget, entry in self.controlMap.iteritems():
                    if len(entry) != 2:
                        raise 'Error unpacking "%s"' % entry
                    control, dirty = entry
                    assert widget
                    self.controlMap[widget] = control.GetName()
                    del control

                # Create the new entity
                self.entity = entity
                self.env = _pyscal.ExpressionEnvironment(self.entity.entity, self.entity.sideId)
                print 'Created expression environment, username is', str(self.env.GetName())
                self.page = self.entity.entityType.FindViewDef(viewName).FindPage(pageName)

            # Deal with controls that are still around
            deleted = []
            accountedFor = sets.Set()
            for widget, value in self.controlMap.iteritems():

                if entityRefreshed:
                    # If entityRefreshed then 'value' will be a string, the
                    # name of the control
                    control = self.page.FindControl(value)
                    dirty = True
                else:
                    control, dirty = value

                if not control or not control.IsShownFor(self.env):
                    # The control is either not there or doesn't need to be
                    # shown, so delete the associated widget
                    deleted.append(widget)
                else:
                    controlName = control.GetName()
                    accountedFor.add(controlName)
                    #if dirty:
                        # Potential grief here if this call causes re-entry
                    print 'Syncing [2] control "%s"' % control.GetName()
                    self.syncScreenControlWithControlDef(widget, control)
                    assert len(self.controlMap[widget]) == 2

            # New controls
            # The controls need to be ordered so that static boxes are first
            # so that the z-order is correct (static box == group box)
            def staticBoxesFirst(lhs, rhs):
                if lhs.GetControlType() == _pyscal.CT_GroupBox and rhs.GetControlType() != _pyscal.CT_GroupBox:
                    return -1
                if rhs.GetControlType() == _pyscal.CT_GroupBox and lhs.GetControlType() != _pyscal.CT_GroupBox:
                    return 1
                # Either both are group boxes or neither, compare by name
                return cmp(lhs.GetName(), rhs.GetName())
            pageControls = [c for c in self.page.Controls]
            pageControls.sort(staticBoxesFirst)
            for control in pageControls:
                if control.GetName() not in accountedFor and control.IsShownFor(self.env):
                    print 'Syncing control "%s"' % control.GetName()
                    widget, control = self.syncScreenControlWithControlDef(None, control)
                    if widget:
                        self.controlMap[widget] = control, False

            # Deleted controls
            for widget in deleted:
                deleteWidget(widget)

        finally:
            for widget, value in self.controlMap.iteritems():
                assert len(value) == 2, "orphaned value of %s" % str(value)
            g_updatingFlag = False
            updateMutex.unlock()

    def __init__(self, parent, page):
        #wx.Panel.__init__(self, parent, -1)
        QtGui.QWidget.__init__(self, parent)

        # Set our font to match TC client
        #self.SetFont(settings.font)
        self.setFont(settings.font)

        self.entity = entity
        self.controlMap = {}
        self.promptMap = {}
        self.page = page
        self.env = _pyscal.ExpressionEnvironment(self.entity.entity, self.entity.sideId)
        print 'Created expression environment(2), username is', str(self.env.GetName())
        self.created = False
        self.rowHeights = _pyscal.std_vector_int()

#class SettingsDialog(wx.Dialog):
#   """Dialog for editing settings (fonts and stuff)"""
#   def __init__(self, parent, ID):
#       wx.Dialog.__init__(self, parent, ID, 'Settings', wx.DefaultPosition, wx.DefaultSize, wx.DEFAULT_DIALOG_STYLE)

#       sizer = wx.BoxSizer(wx.VERTICAL)

#       # Font
#       sizer.Add(wx.StaticText(self, -1, 'Font:'))
#       self.fontPicker = wx.FontPickerCtrl(self, -1)
#       self.fontPicker.SetSelectedFont(settings.font)
#       self.font = self.fontPicker.GetSelectedFont()
#       sizer.Add(self.fontPicker, 0, wx.ALIGN_LEFT|wx.ALL, 5)

#       # Fudge Base Units
#       self.fudgeBaseUnitsCtrl = wx.CheckBox(self, -1, 'Fudge Base Units')
#       sizer.Add(self.fudgeBaseUnitsCtrl, 0, wx.ALIGN_LEFT|wx.ALL, 5)
#       self.fudgeBaseUnitsCtrl.SetValue(settings.fudgeBaseUnits)
#       self.fudgeBaseUnits = settings.fudgeBaseUnits

#       # Base units edit boxes
#       anotherSizer = wx.BoxSizer(wx.HORIZONTAL)
#       anotherSizer.Add(wx.StaticText(self, -1, 'Base Units X:'), 0, wx.ALIGN_LEFT|wx.ALL, 5)
#       self.baseUnitsXCtrl = wx.TextCtrl(self, -1, str(settings.baseUnitsX))
#       self.baseUnitsX = settings.baseUnitsX
#       anotherSizer.Add(self.baseUnitsXCtrl)
#       anotherSizer.Add(wx.StaticText(self, -1, 'Base Units Y:'), 0, wx.ALIGN_LEFT|wx.ALL, 5)
#       self.baseUnitsYCtrl = wx.TextCtrl(self, -1, str(settings.baseUnitsY))
#       self.baseUnitsY = settings.baseUnitsY
#       anotherSizer.Add(self.baseUnitsYCtrl)
#       sizer.Add(anotherSizer, 0, wx.ALIGN_CENTRE|wx.ALL, 5)
#       btnsizer = wx.StdDialogButtonSizer()

#       # tc client mode button
#       self.tcButton = wx.Button(self, 10, 'Default (tc client) settings')
#       self.Bind(wx.EVT_BUTTON, self.onTcClientMode, self.tcButton)
#       sizer.Add(self.tcButton, 0, wx.ALIGN_LEFT|wx.ALL, 5)

#       # OK/Cancel buttons
#       btn = wx.Button(self, wx.ID_OK)
#       btn.SetDefault()
#       btnsizer.AddButton(btn)
#       btn = wx.Button(self, wx.ID_CANCEL)
#       btnsizer.AddButton(btn)
#       btnsizer.Realize()
#       sizer.Add(btnsizer, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5)

#       # Size me
#       self.SetSizer(sizer)
#       sizer.Fit(self)

#   def syncWithGlobalSettings(self):
#       """Set the values of the controls to those in the settings"""
#       self.fudgeBaseUnitsCtrl.SetValue(settings.fudgeBaseUnits)
#       self.baseUnitsXCtrl.SetValue(str(settings.baseUnitsX))
#       self.baseUnitsYCtrl.SetValue(str(settings.baseUnitsY))
#       self.fontPicker.SetSelectedFont(settings.font)

#   def applyToGlobalSettings(self):
#       """Set global settings from values in controls"""
#       settings.fudgeBaseUnits = self.fudgeBaseUnitsCtrl.GetValue()
#       settings.baseUnitsX = int(self.baseUnitsXCtrl.GetValue())
#       settings.baseUnitsY = int(self.baseUnitsYCtrl.GetValue())
#       settings.font = self.fontPicker.GetSelectedFont()

#   def onTcClientMode(self, evt):
#       settings.setTcClientMode()
#       self.syncWithGlobalSettings()

mainCtrl = None
def refresh():
    """Refresh the display from the entity"""
    mainCtrl.refresh(entityRefreshed=True)
    app.mainFrame.updateTitle()

def runInitScript():
    """Run the init script"""
    if options.init_script:
        print 'Running init script "%s"' % options.init_script
        exec(open(options.init_script).read())

def LoadEntity(name, groupId=None):
    global entity
    if groupId is None:
        entity = pyscal.Entity(name, fw.factories)
    else:
        entity = pyscal.Entity(name, groupId=groupId)
    return entity

def trace(s):
    if options.verbose:
        print s

class MainWindow(QtGui.QWidget):
    def __init__(self, view, parent=None):
        QtGui.QWidget.__init__(self, parent)

        view = entity.entityType.FindViewDef(view)

        # Create QTabWidget
        # #
        self.vtw = QtGui.QTabWidget()
        self.vtw.resize(640, 480)

        env = _pyscal.ExpressionEnvironment(entity.entity, entity.sideId)
        print 'Created expression environment(3), username is', str(env.GetName())

        for page in view.Pages:
            if page.IsShownFor(env):
                pageWidget = PageWidget(None, page)
                self.connect(pageWidget, QtCore.SIGNAL('entityChanged()'), self.onEntityChanged)
                self.vtw.addTab(pageWidget, page.GetName())

        self.vtw.setMinimumSize(QtCore.QSize(640, 480))

        # Create QScrollArea
        #
        scrollArea = QtGui.QScrollArea()
        scrollArea.setWidget(self.vtw)
        scrollArea.setWidgetResizable(True)

        # Create a pair of nested splitters
        #
        verticalSplitter = QtGui.QSplitter()
        verticalSplitter.setOrientation(QtCore.Qt.Vertical)

        class SearchBar(QtGui.QWidget):
            """A search bar, a la firefox"""
            def __init__(self):
                QtGui.QWidget.__init__(self)

                self.findLabel = QtGui.QLabel('Find:')
                self.searchBox = QtGui.QLineEdit()

                self.layout = QtGui.QHBoxLayout()
                self.layout.addWidget(self.findLabel)
                self.layout.addWidget(self.searchBox)

                self.setLayout(self.layout)

        class SearchableTextEdit(QtGui.QWidget):
            """Pair of QLineEdit and QTextEdit where one acts as a search
            for the other (like Firefix, but less funky)"""
            def __init__(self):
                QtGui.QWidget.__init__(self)

                # Main text window, containing the searchable text
                self.textWindow = QtGui.QTextEdit()
                self.textWindow.setFontPointSize(12)

                # Below the main text window is a horizontal layout
                # containing the search text box plus associated
                # widgets
                self.searchBar = SearchBar()

                # The main vertical layout
                self.vbox = QtGui.QVBoxLayout()
                self.vbox.addWidget(self.textWindow)
                self.vbox.addWidget(self.searchBar)
                self.setLayout(self.vbox)

                # When the text in the search box changes, do
                # some searching
                self.connect(self.searchBar.searchBox, QtCore.SIGNAL('textChanged(QString)'), self.search)
                self.connect(self.searchBar.searchBox, QtCore.SIGNAL('returnPressed()'), self.searchAgain)

            def search(self, text):
                print 'Search text changed to "%s"' % text
                # Need a deepcopy here otherwise it goes horribly wrong
                self.searchText = copy.deepcopy(text)
                self.textWindow.find(self.searchText)

            def searchAgain(self):
                print 'searchAgain: ', self.searchText
                self.textWindow.find(self.searchText)

        self.swmlWindow = SearchableTextEdit()

        verticalSplitter.addWidget(scrollArea)
        verticalSplitter.addWidget(self.swmlWindow)

        verticalSplitter.setSizes([10, 1])

        hbox = QtGui.QHBoxLayout()
        hbox.addWidget(verticalSplitter)

        self.setLayout(hbox)

        self.vtw.currentWidget().update()

        self.updateThread = UpdateThread(self, [os.path.join(os.getenv('SW_UNIT_TEST_SRCROOT'), 'templates'), ], 1.0)
        self.updateThread.start()

        self.connect(self.vtw, QtCore.SIGNAL('currentChanged(int)'), self.onPageChanged)
        self.connect(self.updateThread, QtCore.SIGNAL('entityTypeChanged()'), self.onTemplatesChanged)

        self.updateSwml()

    def closeEvent(self, event):
        self.updateThread.stop()
        self.updateThread.wait()
        event.accept()

    def updateSwml(self):
        try:
            swml = entity.generateSWML()
        except Exception as e:
            swml = 'Error: Fail to generate SWML file\n%s %s %s\n%s' % ('*'*40, 'Details', '*'*40, e)

        self.swmlWindow.textWindow.setText(swml)

    def onTemplatesChanged(self):
        print 'Templates changed! Updating'
        runInitScript()
        page = self.vtw.currentWidget()
        page.update(entityRefreshed=True)

    def onEntityChanged(self):
        print 'Entity changed, updating swdml/swml'
        self.updateSwml()

    def onPageChanged(self, index):
        page = self.vtw.widget(index)
        print 'Updating widget for page ', page.page.GetName()
        if not page.created:
            page.update(entityRefreshed=True)
            page.created = True
        else:
            page.update()

if __name__ == "__main__":
    app = QtGui.QApplication(sys.argv)

    # Parse command line
    from optparse import OptionParser

    parser = OptionParser()
    parser.add_option('-v', '--verbose', dest='verbose', help='Verbose output')
    parser.add_option('--no-template-updates', dest='no_template_updates', help='Ignore changes to template files')

    parser.add_option('-n', '--product-name', dest='product_name', help='Interpret argument as product name string')
    parser.add_option('-i', '--init-script', dest='init_script', help='Script to run to initialise entity')
    parser.add_option('--view', dest='view', default='LFDT', help='Specify view (defaults to LFDT)')
    parser.add_option('-x', '--swxml', dest='swxml', help='Load the entity from an swdml/swbml file')

    (options, args) = parser.parse_args()

    if len(args) > 0 and not options.init_script:
        parser.error('Interface has changed! Pass init scripts as -i options')

    if not options.init_script and not options.swxml:
        parser.error('init script (-i) option required')

    # Global settings
    settings = Settings()
    settings.setTcClientMode()

    # Global entity
    entity = None
    runInitScript()
    if not entity:
        raise 'Need init script'
        #entity = pyscal.Entity('Single Currency Interest Rate Swap;1')

    srcroot = os.getenv('SW_UNIT_TEST_SRCROOT')

    # Initialise config
    def setConfigArg(arg):
        if options.verbose:
            print 'Setting config arg "%s"' % arg
        k, v = str_.split('=', 1)
        _pyscal._sw_comn_Config_setConfig(k, v, False)

    # Values here swiped from Jon's swml_test.cpp
    setConfigArg('-c/PDF/PreloadHolidays=n')
    setConfigArg('-c/PDP/ServerEntityTypeFactory/refreshInterval=-1')
    setConfigArg('-c/PDF/repository=' + srcroot + "/templates/")
    setConfigArg('-c/PDF/rulerepository=' + srcroot + "/templates/rules/")
    setConfigArg('-c/SWML/cache=true')
    setConfigArg('-c/SWML/repository=' + srcroot + "/swml/templates/")
    setConfigArg('-c/SWML/validation=' + srcroot + "/api/files/")
    setConfigArg('-c/SWML/validate/SWML=false')

    # Run the app...
    main = MainWindow(options.view)
    main.resize(640, 480)
    main.show()
    sys.exit(app.exec_())
