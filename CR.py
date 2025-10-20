from PyQt5 import QtGui, QtCore, QtWidgets
import sys
import pickle
import Graph
import copy
import SetOp
import signal
from random import randint
from math import sqrt
import CopNumber

class GraphData(object):
    def __init__(self, name=str(), idx=0):
        self.Name = name
        self.G = Graph.Graph()
        self.verticesData = list()
        self.edgesData = list()
        self.index = idx

class CopsAndRobbers(QtWidgets.QMainWindow):
    def __init__(self): 
        QtWidgets.QMainWindow.__init__(self)
        self.setWindowIcon(QtGui.QIcon('./icons/icon_cop.ico'))
        self.setWindowTitle('Cops and Robbers')
        self.pen = QtGui.QPen(QtGui.QColor(0,0,0))
        self.pen.setWidth(1) 
        self.brush = QtGui.QBrush(QtGui.QColor(160,120,80))
        self.brushSelected = QtGui.QBrush(QtGui.QColor(255,0,0))
        self.brushBoard = QtGui.QBrush(QtGui.QColor(220,220,220))
        self.font = QtGui.QFont("Helvetica", 12) 
        self.screen = QtWidgets.QDesktopWidget().screenGeometry()
        self.borderX = self.screen.width()
        self.borderY = self.screen.height()
        
        self.GroupBoxMode = QtWidgets.QGroupBox("Mode:",self)
        self.RadioSwitch1 = QtWidgets.QRadioButton("&Create Graph", self)
        self.RadioSwitch2 = QtWidgets.QRadioButton("&Cops and Robbers", self)
        self.RadioSwitch3 = QtWidgets.QRadioButton("&Cop Number", self)
        self.RadioSwitch4 = QtWidgets.QRadioButton("&Decomposition", self)
        self.RadioSwitch1.setChecked(True)
        self.vbox1 = QtWidgets.QVBoxLayout()
        self.vbox1.addWidget(self.RadioSwitch1)
        self.vbox1.addWidget(self.RadioSwitch2)
        self.vbox1.addWidget(self.RadioSwitch3)
        self.vbox1.addWidget(self.RadioSwitch4)
        self.vbox1.addStretch(1)
        self.GroupBoxMode.setLayout(self.vbox1)
        self.GroupBoxMode.resize(300,200)
        self.GroupBoxMode.move(self.borderX-180,480)
        self.RadioSwitch1.clicked.connect(self.onActivatedGroupBoxMode)
        self.RadioSwitch2.clicked.connect(self.onActivatedGroupBoxMode)
        self.RadioSwitch3.clicked.connect(self.onActivatedGroupBoxMode)
        self.RadioSwitch4.clicked.connect(self.onActivatedGroupBoxMode)

        self.ToolbarAdd = QtWidgets.QAction(QtGui.QIcon('./icons/add.ico'), 'Add Graph', self)
        self.ToolbarAdd.setShortcut('Ctrl+N')
        self.ToolbarAdd.triggered.connect(self.addGraph_template)

        self.ToolbarRemove = QtWidgets.QAction(QtGui.QIcon('./icons/close.ico'), 'Remove Graph', self)
        self.ToolbarRemove.setShortcut('Ctrl+D')
        self.ToolbarRemove.triggered.connect(self.removeGraph)
        
        self.Toolbar = self.addToolBar('Options')
        self.Toolbar.addAction(self.ToolbarAdd)
        self.Toolbar.addAction(self.ToolbarRemove)
        self.Toolbar.setMovable(False)

        self.ComboGraphs = QtWidgets.QComboBox(self)
        self.ComboGraphs.move(100,5)
        self.ComboGraphs.activated[str].connect(self.onActivatedSelectGraph)
        self.ComboGraphs.show()
        
        self.ComboVertexSize = QtWidgets.QComboBox(self)
        self.ComboVertexSize.addItem("Tiny")
        self.ComboVertexSize.addItem("Small")
        self.ComboVertexSize.addItem("Normal")
        self.ComboVertexSize.addItem("Large")
        self.ComboVertexSize.addItem("Huge")
        self.ComboVertexSize.setCurrentIndex(2) 
        self.ComboVertexSize.move(self.borderX-150, 100)
        self.ComboVertexSize.activated[str].connect(self.onActivatedVertexSize)
        
        self.ComboCopsCount = QtWidgets.QComboBox(self)
        self.ComboCopsCount.addItem("1")
        self.ComboCopsCount.addItem("2")
        self.ComboCopsCount.addItem("3")
        self.ComboCopsCount.addItem("4")
        self.ComboCopsCount.addItem("5")
        self.ComboCopsCount.addItem("6")
        self.ComboCopsCount.addItem("7")
        self.ComboCopsCount.addItem("8")
        self.ComboCopsCount.addItem("9")
        self.ComboCopsCount.addItem("10")
        self.ComboCopsCount.setCurrentIndex(1) 
        self.ComboCopsCount.move(self.borderX-150, 100)
        self.ComboCopsCount.activated[str].connect(self.onActivatedCopsCount)
        self.ComboCopsCount.hide()
        
        self.ExecuteButton = QtWidgets.QPushButton(self)
        self.ExecuteButton.setText("Catch!")
        self.ExecuteButton.move(self.borderX-450,self.borderY-140)
        self.ExecuteButton.clicked.connect(self.onActivatedExecute)
        self.ExecuteButton.hide()
        
        self.CalculateButton = QtWidgets.QPushButton(self)
        self.CalculateButton.setText("Calculate Cop Number")
        self.CalculateButton.resize(200,40)
        self.CalculateButton.move(self.borderX-220,200)
        self.CalculateButton.clicked.connect(self.onActivatedCalculateCopNumber)
        self.CalculateButton.hide()

        self.ResetButton = QtWidgets.QPushButton(self)
        self.ResetButton.setText("Reset")
        self.ResetButton.move(self.borderX-300,self.borderY-140)
        self.ResetButton.clicked.connect(self.onActivatedReset)
        self.ResetButton.hide()

        #Vertex Operations
        self.ButtonCreateVertices = QtWidgets.QPushButton(self)
        self.ButtonCreateVertices.setText("Create Vertices")
        self.ButtonCreateVertices.resize(140,30)
        self.ButtonCreateVertices.move(self.borderX-150,150)
        self.ButtonCreateVertices.clicked.connect(self.onActivatedCreateVertices)
        
        self.ButtonDeleteVertices = QtWidgets.QPushButton(self)
        self.ButtonDeleteVertices.setText("Delete Vertices")
        self.ButtonDeleteVertices.resize(140,30)
        self.ButtonDeleteVertices.move(self.borderX-150,180)
        self.ButtonDeleteVertices.clicked.connect(self.onActivatedDeleteVertices)
        
        self.ButtonRelocate = QtWidgets.QPushButton(self)
        self.ButtonRelocate.setText("Relocate Vertices")
        self.ButtonRelocate.resize(140,30)
        self.ButtonRelocate.move(self.borderX-150,210)
        self.ButtonRelocate.clicked.connect(self.onActivatedRelocate)

        #Edge Operations
        self.ButtonCreateEdges = QtWidgets.QPushButton(self)
        self.ButtonCreateEdges.setText("Create Edges")
        self.ButtonCreateEdges.resize(140,30)
        self.ButtonCreateEdges.move(self.borderX-150,280)
        self.ButtonCreateEdges.clicked.connect(self.onActivatedCreateEdges)       
        
        self.ButtonDeleteEdges = QtWidgets.QPushButton(self)
        self.ButtonDeleteEdges.setText("Delete Edges")
        self.ButtonDeleteEdges.resize(140,30)
        self.ButtonDeleteEdges.move(self.borderX-150,310)
        self.ButtonDeleteEdges.clicked.connect(self.onActivatedDeleteEdges)
        
        
        #Graph Operations
        self.ButtonWipe = QtWidgets.QPushButton(self)
        self.ButtonWipe.setText("Wipe")
        self.ButtonWipe.resize(140,30)
        self.ButtonWipe.move(self.borderX-150,350)
        self.ButtonWipe.clicked.connect(self.onActivatedWipe)
        
        
        #Import/Export Operations
        self.ButtonImportData = QtWidgets.QPushButton(self)
        self.ButtonImportData.setText("Import from GF")
        self.ButtonImportData.resize(140,30)
        self.ButtonImportData.move(self.borderX-150,400)
        self.ButtonImportData.clicked.connect(self.onActivatedImportData)
        
        self.ButtonExportData = QtWidgets.QPushButton(self)
        self.ButtonExportData.setText("Export to GF")
        self.ButtonExportData.resize(140,30)
        self.ButtonExportData.move(self.borderX-150,430)
        self.ButtonExportData.clicked.connect(self.onActivatedExportData)

        self.loading_errors = list()
        
        #Grid
        self.Grid = QtWidgets.QCheckBox('Grid', self)
        self.Grid.resize(500,30)
        self.Grid.move(self.borderX-150, 620)
        self.Grid.clicked.connect(self.onActivatedGrid)

        #Picture
        self.pic = QtWidgets.QLabel(self)
        self.pic.setGeometry(0, 0, self.borderX-200, self.borderY-160)
        self.pic.hide()
              
        #Debug
        self.Debug = QtWidgets.QLineEdit(self)
        self.Debug.move(10,self.borderY-150)
        self.Debug.resize(500,30)
        self.Debug.setStyleSheet("QLineEdit{background-color: rgb(90, 140, 160);}")
        self.Debug.setReadOnly(True)
        
        self.Data = list()
        self.Current = GraphData()
        self.GraphsCount = 0
        self.Selected = list()
        
        self.CurrentIdx = -1
        self.MovingIdx = -1
        self.DeletionIdx = list()
        
        self.gridActive = False
        self.modus = 1
        self.size = 80
        
        self.Window = 0
        
        self.vertex_identifier_in_use = list()
        self.graph_identifier_in_use = list()
        
        #CR
        self.Red = QtGui.QPen(QtGui.QColor(200,0,0))
        self.Green = QtGui.QPen(QtGui.QColor(0,100,0))
        self.Yellow = QtGui.QPen(QtGui.QColor(200,100,0))
        self.SmallFont = QtGui.QFont("Helvetica", 8)
        self.brushCopsOld = QtGui.QBrush(QtGui.QColor(0,200,255))
        self.brushCopsNew = QtGui.QBrush(QtGui.QColor(0,0,120))
        self.brushRobber = QtGui.QBrush(QtGui.QColor(255,0,0))
        self.brushBoth = QtGui.QBrush(QtGui.QColor(255,255,0))
        self.brushCR_normal = QtGui.QBrush(QtGui.QColor(255,255,255))
        self.CopsWonFont = QtGui.QFont("Helvetica", 32)
        self.penCR = QtGui.QPen(QtGui.QColor(0,0,0))
        self.penCR.setWidth(3) 
        
        self.CopsCount = 2
        self.CopsSelectedCount = 0
        
        self.Cops = list()
        self.CopsOld = list()
        self.Vertices = self.Current.G.get_vertices()
        self.Robber = int()
        
        self.CopsWon = False
        self.isMonotone = False
        self.initTurn = True
        self.robberSelected = False
        self.currentPlayer = 1  # 1 for User 1 (cops), 2 for User 2 (robber)
        
        # Cop Number calculation results
        self.copNumberResult = None

    def next_vertex_identifier(self):
        i = 1
        while i in self.vertex_identifier_in_use:
            i+=1
        self.vertex_identifier_in_use.append(i)
        return i
        
    def next_graph_identifier(self):
        i = 1
        while ("G"+str(i)) in self.graph_identifier_in_use:
            i+=1
        self.graph_identifier_in_use.append("G"+str(i))
        return ("G"+str(i))
    
    def addGraph_template(self):
        self.onActivatedReset()
        self.Window = 0
        self.RadioSwitch1.setChecked(True)
        G = copy.deepcopy(GraphData())
        G.Name = self.next_graph_identifier()
        self.Data.append(G)
        self.GraphsCount += 1
        self.ComboGraphs.addItem(G.Name)
        self.CurrentIdx = self.GraphsCount-1
        self.ComboGraphs.setCurrentIndex(self.CurrentIdx)
        self.Current = self.Data[self.CurrentIdx]
        self.Debug.setText("added graph [" + G.Name + "]")
        self.repaint()
    
    def addGraph(self, graph):
        try:
            self.GraphsCount += 1
            graph_name = graph.Name
            if graph_name in self.graph_identifier_in_use:
                i = 1
                while (graph_name+"("+str(i)+")") in self.graph_identifier_in_use:
                    i+=i
                graph.Name = graph_name+"("+str(i)+")"
            self.Data.append(graph)
            self.ComboGraphs.addItem(graph.Name)
            self.CurrentIdx = self.GraphsCount-1
            self.ComboGraphs.setCurrentIndex(self.CurrentIdx)
            self.Current = self.Data[self.CurrentIdx]
            self.repaint()
        except:
            self.Debug.setText("[CG.addGraph]: error while loading graph")
        
    def removeGraph(self):
        if self.GraphsCount == 0:
            self.repaint()
            return None
        name = self.Current.Name
        if name == '':
            return None
        self.Data.pop(self.CurrentIdx)
        self.ComboGraphs.removeItem(self.CurrentIdx)
        self.graph_identifier_in_use.pop(self.graph_identifier_in_use.index(name))
        self.GraphsCount -=1
        self.CurrentIdx -=1
        if self.CurrentIdx >= 0:
            self.Current = self.Data[self.CurrentIdx]
            self.ComboGraphs.setCurrentIndex(self.CurrentIdx)
        else:
            self.Current = GraphData()
            self.ComboGraphs.setCurrentIndex(0)
        self.Debug.setText("removed graph [" + name + "]")
        self.onActivatedReset()
        self.repaint()
    
    def onActivatedVertexSize(self, text):
        if(text == "Tiny"):
            self.size = 40
        elif(text == "Small"):
            self.size = 60
        elif(text == "Normal"):
            self.size = 80
        elif(text == "Large"):
            self.size = 100
        elif(text == "Huge"):
            self.size = 120
        self.repaint()
    
    def paintEvent(self, event):
        if self.Window == 0:
            self.ComboCopsCount.hide()
            self.ExecuteButton.hide()
            self.ResetButton.hide()
            self.CalculateButton.hide()
            self.ComboVertexSize.show()
            self.ButtonCreateVertices.show()
            self.ButtonDeleteVertices.show()
            self.ButtonRelocate.show()
            self.ButtonCreateEdges.show()
            self.ButtonDeleteEdges.show()
            self.ButtonWipe.show()
            self.ButtonImportData.show()
            self.ButtonExportData.show()
            self.Grid.show()

        elif self.Window == 1:
            self.ComboVertexSize.hide()
            self.ButtonCreateVertices.hide()
            self.ButtonDeleteVertices.hide()
            self.ButtonRelocate.hide()
            self.ButtonCreateEdges.hide()
            self.ButtonDeleteEdges.hide()
            self.ButtonWipe.hide()
            self.ButtonImportData.hide()
            self.ButtonExportData.hide()
            self.Grid.hide()
            self.gridActive = False
            self.ExecuteButton.show()
            self.ResetButton.show()
            self.ComboCopsCount.show()
            self.CalculateButton.hide()
        elif self.Window == 3:
            # Cop Number Window
            self.ComboVertexSize.hide()
            self.ButtonCreateVertices.hide()
            self.ButtonDeleteVertices.hide()
            self.ButtonRelocate.hide()
            self.ButtonCreateEdges.hide()
            self.ButtonDeleteEdges.hide()
            self.ButtonWipe.hide()
            self.ButtonImportData.hide()
            self.ButtonExportData.hide()
            self.Grid.hide()
            self.gridActive = False
            self.ComboCopsCount.hide()
            self.ExecuteButton.hide()
            self.ResetButton.hide()
            self.CalculateButton.show()
        else:
            self.Grid.hide()
            self.gridActive = False
            self.ComboCopsCount.hide()
            self.ExecuteButton.hide()
            self.ResetButton.hide()
            self.ComboVertexSize.hide()
            self.ButtonCreateVertices.hide()
            self.ButtonDeleteVertices.hide()
            self.ButtonRelocate.hide()
            self.ButtonCreateEdges.hide()
            self.ButtonDeleteEdges.hide()
            self.ButtonWipe.hide()
            self.ButtonImportData.hide()
            self.ButtonExportData.hide()
            self.CalculateButton.hide()
            
        self.paint_hud()
        if(self.Window in [0,1] and self.GraphsCount != 0 and len(self.Data) != 0):
            self.paint_graph()
        elif self.Window == 3 and self.GraphsCount != 0 and len(self.Data) != 0:
            self.paint_graph()
            self.paint_cop_number_results()
            
    def paint_hud(self):
        painter = QtGui.QPainter(self)
        painter.setBrush(self.brush) 
        painter.setFont(self.font)
        self.pen.setStyle(QtCore.Qt.SolidLine)
        painter.setPen(self.pen)
        #border
        painter.drawLine(0,50,self.borderX-200, 50)
        painter.drawLine(self.borderX-200, 50, self.borderX-200, self.borderY-160)
        painter.drawLine(0, self.borderY-160, self.borderX-200, self.borderY-160)
        painter.setBrush(self.brushBoard)
        painter.drawRect(0,50,self.borderX-200,self.borderY-210)
        painter.setBrush(self.brush)
        
        if self.Window == 0:
            painter.setPen(self.pen) 
            painter.drawText(self.borderX-150, 90, "Vertex Size")
        if self.Window == 1:
            painter.setPen(self.penCR) 
            painter.drawText(self.borderX-150, 90, "Cops Count")
            painter.drawText(self.borderX-180, 300, "Explanation")
            painter.setFont(self.SmallFont)
            
            painter.setBrush(self.brushCopsNew)
            painter.drawEllipse(self.borderX-190, 320,  10, 10)
            painter.drawText(self.borderX-175, 330, "current cops")
            
            painter.setBrush(self.brushCopsOld)
            painter.drawEllipse(self.borderX-190, 340,  10, 10)
            painter.drawText(self.borderX-175, 350, "cops of last round")
            
            painter.setBrush(self.brushRobber)
            painter.drawEllipse(self.borderX-190, 360,  10, 10)
            painter.drawText(self.borderX-175, 370, "the robber")
            
            painter.setBrush(self.brushBoth)
            painter.drawEllipse(self.borderX-190, 380,  10, 10)
            painter.drawText(self.borderX-175, 390, "cop and robber on the same vertex")
            
            # Display current player turn
            painter.setFont(self.font)
            if self.currentPlayer == 1 and not self.CopsWon:
                painter.setPen(self.penCR)
                painter.drawText(self.borderX-180, 430, "Current: User 1 (Cops)")
            elif self.currentPlayer == 2 and not self.robberSelected and not self.CopsWon:
                painter.setPen(self.penCR)
                painter.drawText(self.borderX-180, 430, "Current: User 2 (Robber)")
            
            if self.CopsWon:
                painter.setPen(self.Green)
                painter.setFont(self.CopsWonFont)
                painter.drawText(self.borderX-800,self.borderY-100, "cops won!")
                painter.setFont(self.font)
            
            painter.setFont(self.SmallFont)
            if not self.initTurn:
                if self.isMonotone:
                    painter.setPen(self.Yellow)
                    painter.drawText(self.borderX-170,650, "monotone move")
                else:
                    painter.setPen(self.Red)
                    painter.drawText(self.borderX-170,650, "non-monotone move")

        if self.Window == 2:
            painter.setPen(self.Red)
            i = 150 
            for s in self.loading_errors:
                painter.drawText(100, i, s)
                i += 20
            
        if(self.gridActive):
            self.pen.setStyle(QtCore.Qt.DotLine)
            #Y
            for i in range(1, ((self.borderX-200)//self.size)+1):
                painter.drawLine(i*self.size, 50, i*self.size, self.borderY-160)
            #X
            for i in range(1, ((self.borderY-210)//self.size)+1):
                painter.drawLine(0, 50+(i*self.size), self.borderX-200, 50+(i*self.size))
            self.pen.setStyle(QtCore.Qt.SolidLine)

    def paint_graph(self):
        painter = QtGui.QPainter(self)
        painter.setBrush(self.brush) 
        painter.setFont(self.font)
        painter.setPen(self.pen) 
        for i in range(0, len(self.Current.edgesData)):
            painter.drawLine(self.Current.edgesData[i][0],
                             self.Current.edgesData[i][1],
                             self.Current.edgesData[i][2],
                             self.Current.edgesData[i][3])
        
        for i in range(0, len(self.Current.verticesData)):
            if str(self.Current.verticesData[i][0]) in self.Selected:
                painter.setBrush(self.brushSelected)
            elif self.Current.verticesData[i][0] in self.Cops and self.Current.verticesData[i][0] != self.Robber:
                painter.setBrush(self.brushCopsNew)
            elif self.Current.verticesData[i][0] in self.CopsOld:
                painter.setBrush(self.brushCopsOld)
            elif self.Current.verticesData[i][0] not in self.Cops and self.Current.verticesData[i][0] == self.Robber:
                painter.setBrush(self.brushRobber)
            elif self.Current.verticesData[i][0] in self.Cops and self.Current.verticesData[i][0] == self.Robber:
                painter.setBrush(self.brushBoth)
            elif self.Window == 1:
                painter.setBrush(self.brushCR_normal)
                
            pos_x = self.Current.verticesData[i][1][0]
            pos_y = self.Current.verticesData[i][1][1]
            ID = str(self.Current.verticesData[i][0])
            svs = self.Current.verticesData[i][2]
            painter.drawEllipse(int(pos_x-svs/2), int(pos_y-svs/2), int(svs), int(svs))
            painter.drawText(int(pos_x -((svs/20)*len(ID))), int(pos_y+(svs/15)), ID)
            
            painter.setBrush(self.brush)

    def paint_cop_number_results(self):
        """Paint the cop number calculation results on screen"""
        if self.copNumberResult is None:
            return
        
        painter = QtGui.QPainter(self)
        painter.setFont(QtGui.QFont("Helvetica", 16))
        painter.setPen(QtGui.QPen(QtGui.QColor(0, 100, 0)))
        
        # Main result
        cop_num = self.copNumberResult['cop_number']
        painter.drawText(50, 150, f"Minimum Cops Required: {cop_num}")
        
        # Method used
        painter.setFont(QtGui.QFont("Helvetica", 12))
        painter.setPen(QtGui.QPen(QtGui.QColor(0, 0, 0)))
        painter.drawText(50, 200, f"Method: {self.copNumberResult['method']}")
        
        # Explanation
        painter.setFont(QtGui.QFont("Helvetica", 10))
        painter.drawText(50, 240, "Explanation:")
        
        # Word wrap the explanation
        explanation = self.copNumberResult['explanation']
        max_width = self.borderX - 250
        wrapped_lines = self.wrap_text(explanation, max_width, painter.fontMetrics())
        
        y_pos = 260
        for line in wrapped_lines:
            painter.drawText(50, y_pos, line)
            y_pos += 20
        
        # Graph properties
        painter.setFont(QtGui.QFont("Helvetica", 10))
        painter.setPen(QtGui.QPen(QtGui.QColor(100, 100, 100)))
        y_pos += 20
        painter.drawText(50, y_pos, f"Graph has {self.copNumberResult['graph_size']} vertices and {self.copNumberResult['edge_count']} edges")
    
    def wrap_text(self, text, max_width, font_metrics):
        """Wrap text to fit within max_width"""
        words = text.split(' ')
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            if font_metrics.width(test_line) <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines

    def round_to_grid(self, pos_x, pos_y, offset1, offset2):
        new_pos_x = pos_x-((pos_x-offset1) % self.size)+self.size/2
        new_pos_y = pos_y-((pos_y-offset2) % self.size)+self.size/2
        return (new_pos_x, new_pos_y)
        
    def get_clicked_vertex(self, pos_x, pos_y):
        for i in range(0, len(self.Current.verticesData)):
            v_X = self.Current.verticesData[i][1][0]
            v_Y = self.Current.verticesData[i][1][1]
            svs = self.Current.verticesData[i][2]
            if self.distance(pos_x, pos_y, v_X, v_Y) <= svs/2:
                return i
        return -1
    
    def distance(self, pos1_x, pos1_y, pos2_x, pos2_y):
        return sqrt((abs(pos2_x-pos1_x)**2)+(abs(pos2_y-pos1_y)**2))
    
    def is_overlapping(self, pos_x, pos_y):
        for i in range(0, len(self.Current.verticesData)):
            v_X = self.Current.verticesData[i][1][0]
            v_Y = self.Current.verticesData[i][1][1]
            svs = self.Current.verticesData[i][2]
            if self.distance(pos_x, pos_y, v_X, v_Y) < (svs/2 + self.size/2 + 10):
                return True
        return False
    
    def setCops(self, pos_x, pos_y):
        idx = self.get_clicked_vertex(pos_x, pos_y)
        if idx == -1:
            return None
        name = self.Current.verticesData[idx][0]
        
        # User 1 selects cops
        if self.currentPlayer == 1:
            if name in self.Cops:
                self.Cops.pop(self.Cops.index(name))
                self.CopsSelectedCount -= 1
            else:
                if self.CopsSelectedCount < self.CopsCount:
                    self.Cops.append(name)
                    self.CopsSelectedCount += 1
                    
                    # Once all cops are selected, switch to User 2
                    if self.CopsSelectedCount == self.CopsCount:
                        self.currentPlayer = 2
                        self.Debug.setText("User 1 (Cops) done. User 2: Select the robber's position.")
        
        # User 2 selects robber
        elif self.currentPlayer == 2 and not self.robberSelected:
            self.Robber = name
            self.robberSelected = True
            self.Debug.setText("User 2 (Robber) selected. Click 'Catch!' to start the game.")
                
        self.repaint()
        
        
    #Mainloop
    def mousePressEvent(self, event):
        if self.GraphsCount == 0:
            self.Debug.setText("you have to create a graph first")
            self.repaint()
            return None
            
        if self.CopsWon:
            self.Debug.setText("reset game first")
            return None
            
        super(CopsAndRobbers, self).mousePressEvent(event)
        
        #Position
        self.offset = event.pos()
        pos_x = self.offset.x()
        pos_y = self.offset.y()
        
        #Position in Drawing Shape
        if(((self.size/2) >= self.offset.x()) 
         or (self.offset.x() >= self.borderX-200-(self.size/2)) 
         or((self.size/2)+50 >= self.offset.y()) 
         or (self.offset.y() >= self.borderY-160-(self.size/2))):
            return None
            
        if self.Window == 1:
            self.setCops(pos_x, pos_y)
        
        if self.Window == 0:
        
            #create vertices
            if self.modus == 1:
                if self.gridActive:
                    pos_x, pos_y = self.round_to_grid(pos_x, pos_y, 0, 50)
                    
                if self.is_overlapping(pos_x, pos_y):
                    self.Debug.setText("vertex not added: vertex would overlap another vertex")
                    return None
                    
                ID = self.next_vertex_identifier()
                
                pos_x = pos_x
                pos_y = pos_y
                    
                self.Current.verticesData.append([ID, [pos_x, pos_y], self.size])
                self.Current.G.add_vertex(ID)
                self.Debug.setText("added vertex: " + str(ID) + "@["+str(pos_x) +","+str(pos_y)+"]")
                    
                self.lastAction = 1
                
            #delete vertices
            elif self.modus == 2:
                idx = self.get_clicked_vertex(pos_x, pos_y)
                if idx == -1:
                    return None
                
                name = self.Current.verticesData[idx][0]
                to_delete = list()
                
                self.Current.verticesData.pop(idx)
                self.Current.G.remove_vertex(name)
                self.vertex_identifier_in_use.pop(self.vertex_identifier_in_use.index(name))
                
                for i in range(0, len(self.Current.edgesData)):
                    if self.Current.edgesData[i][4] == name or self.Current.edgesData[i][5] == name:
                        to_delete.append(i)
                
                for i in range(0, len(to_delete)):
                    self.Current.edgesData.pop(to_delete[i]-i)
                    
                self.Debug.setText("removed vertex [" + str(name) + "]")    
                
                self.lastAction = 2
            
            #relocating vertices
            elif self.modus == 3:
                idx = self.get_clicked_vertex(pos_x, pos_y)
                if len(self.Selected) == 0:
                    if idx == -1:
                        return None
                    self.Selected.append(str(self.Current.verticesData[idx][0]))
                    self.MovingIdx = idx
                else:
                    if self.is_overlapping(pos_x, pos_y):
                        self.Debug.setText("vertex not moved: vertex would overlap another vertex")
                        self.Selected = list()
                        self.repaint()
                        return None
                    name = self.Selected[0]
                    self.Selected = list()
                    self.Current.verticesData[self.MovingIdx][1][0] = pos_x
                    self.Current.verticesData[self.MovingIdx][1][1] = pos_y
                    for i in range(0, len(self.Current.edgesData)):
                        if str(self.Current.edgesData[i][4]) == name:
                            self.Current.edgesData[i][0] = pos_x
                            self.Current.edgesData[i][1] = pos_y
                        if str(self.Current.edgesData[i][5]) == name:
                            self.Current.edgesData[i][2] = pos_x
                            self.Current.edgesData[i][3] = pos_y

            elif(self.modus == 5): #edge creation
                idx = self.get_clicked_vertex(pos_x, pos_y)
                if idx == -1:
                    return None
                
                ID = str(self.Current.verticesData[idx][0])
                if ID in self.Selected:
                    self.Selected.pop(self.Selected.index(ID))
                else:
                    self.Selected.append(ID)
                
                if len(self.Selected) == 2:
                    idx1 = -1
                    idx2 = -1
                    for i in range(0, len(self.Current.verticesData)):
                        if str(self.Current.verticesData[i][0]) == self.Selected[0]:
                            idx1 = i
                            break
                    for i in range(0, len(self.Current.verticesData)):
                        if str(self.Current.verticesData[i][0]) == self.Selected[1]:
                            idx2 = i
                            break
                            
                    ID_1 = self.Current.verticesData[idx1][0]
                    ID_2 = self.Current.verticesData[idx2][0]
                    pos1_x = self.Current.verticesData[idx1][1][0]
                    pos1_y = self.Current.verticesData[idx1][1][1]
                    pos2_x = self.Current.verticesData[idx2][1][0]
                    pos2_y = self.Current.verticesData[idx2][1][1]
                    svs1 = self.Current.verticesData[idx1][2]
                    svs2 = self.Current.verticesData[idx2][2]
                            
                    tmpEdgeData1 = [pos1_x, pos1_y, pos2_x, pos2_y, ID_1, ID_2]
                                
                    tmpEdgeData2 = [pos2_x, pos2_y, pos1_x, pos1_y, ID_2, ID_1]
                                
                    if tmpEdgeData1 not in self.Current.edgesData and tmpEdgeData2 not in self.Current.edgesData:
                        self.Current.edgesData.append(tmpEdgeData1)
                        self.Current.G.add_edge(ID_1, ID_2)
                        self.Debug.setText("added edge: [" + str(ID_1) + " -- " + str(ID_2) +"]")
                    else:
                        self.Debug.setText("error: edge [" + str(ID_1) + " -- " + str(ID_2) + "] still exists!")
                    
                    self.Selected = list()

            elif(self.modus == 6): #edge deletion
                if len(self.Selected) < 2:
                    idx = self.get_clicked_vertex(pos_x, pos_y)
                    if idx == -1:
                        return None
                    name = str(self.Current.verticesData[idx][0])
                    if name not in self.Selected:
                        self.Selected.append(name)
                    else:
                        self.Selected.pop(self.Selected.index(name))
                        
                if len(self.Selected) == 2:
                    for i in range(0, len(self.Current.edgesData)):
                        if str(self.Current.edgesData[i][4]) in self.Selected and str(self.Current.edgesData[i][5]) in self.Selected:
                            self.DeletionIdx.append(i)
                    if len(self.DeletionIdx) == 0:
                        self.Debug.setText("error: there is no such edge!")
                    else:
                        for i in range(0, len(self.DeletionIdx)):
                            self.Current.edgesData.pop(self.DeletionIdx[i]-i)
                        # Remove the undirected edge once; Graph.remove_edge updates both directions
                        self.Current.G.remove_edge(int(self.Selected[0]), int(self.Selected[1]))
                            
                        self.Debug.setText("removed edge: [" + str(self.Selected[0]) + " -- " + str(self.Selected[1]) + "]")
                
                    self.Selected = list()
                    self.DeletionIdx = list()
                                    
            self.Data[self.CurrentIdx] = copy.deepcopy(self.Current)    
        self.repaint()
    
    """ CR Funcs """
    
    #CR-Game
    def onActivatedExecute(self):
        if len(self.Vertices) == 0:
            return None
        
        # Check if both cops and robber are selected before starting
        if not self.robberSelected or self.CopsSelectedCount < self.CopsCount:
            self.Debug.setText("Please select all cops and the robber before starting!")
            return None
            
        self.initTurn = False
        intersection = SetOp.intersection(self.CopsOld, self.Cops)
        
        tmp1_graph = copy.deepcopy(self.Current.G)
        tmp1_graph.delete_vertices(intersection)
        tmp2_graph = copy.deepcopy(self.Current.G)
        tmp2_graph.delete_vertices(self.CopsOld)
        
        comp_new = tmp1_graph.get_components_DFS()
        comp_old = tmp2_graph.get_components_DFS()

        for i in range(0, len(comp_old)):
            if self.Robber in comp_old[i]:
                comp_old = SetOp.sort(comp_old[i])
                break
                    
        for i in range(0, len(comp_new)):
            if self.Robber in comp_new[i]:
                comp_new = SetOp.sort(comp_new[i])
                if comp_new == comp_old:
                    self.isMonotone = True
                else:
                    self.isMonotone = False
                    
                comp_new = SetOp.difference(comp_new, self.Cops)
                if SetOp.isEmpty(SetOp.difference(comp_new, self.Cops)):
                    self.CopsWon = True
                    self.repaint()
                    return None
                break

        self.CopsOld = copy.deepcopy(self.Cops)
        self.Cops = list()
        self.Robber = str()
        self.robberSelected = False
        self.CopsSelectedCount = 0
        self.currentPlayer = 1
        self.Debug.setText("User 1: Select " + str(self.CopsCount) + " cop position(s).")
        self.repaint()
    
    def onActivatedReset(self):
        self.Selected = list()
        self.Cops = list()
        self.CopsOld = list()
        self.CopsWon = False
        self.Robber = str()
        self.robberSelected = False
        self.currentPlayer = 1
            
        self.initTurn = True
        self.isMonotone = False
        self.CopsSelectedCount = 0
        
        if self.Window == 1:
            self.Vertices = self.Current.G.get_vertices()
            self.Debug.setText("User 1: Select " + str(self.CopsCount) + " cop position(s).")
        else:
            self.Debug.setText("")
        self.repaint()
    
    def onActivatedCopsCount(self, text):
        cnt = int(text)
        self.CopsCount = cnt
        self.onActivatedReset()
        if self.Window == 1:
            self.Debug.setText("User 1: Select " + str(self.CopsCount) + " cop position(s).")
    
    def onActivatedCalculateCopNumber(self):
        """Calculate the cop number of the current graph"""
        if self.GraphsCount == 0 or len(self.Current.G.get_vertices()) == 0:
            self.Debug.setText("Please create a graph first!")
            return
        
        self.Debug.setText("Calculating cop number... Please wait.")
        self.repaint()
        QtWidgets.QApplication.processEvents()  # Update UI
        
        try:
            self.copNumberResult = CopNumber.get_cop_number_with_details(self.Current.G)
            self.Debug.setText(f"Cop number calculated: {self.copNumberResult['cop_number']}")
        except Exception as e:
            self.Debug.setText(f"Error calculating cop number: {str(e)}")
            self.copNumberResult = None
        
        self.repaint()
    
    
    """ CG Funcs """
    
    #On-Activation Functions
    def onActivatedCreateVertices(self):
        self.modus = 1
        
    def onActivatedDeleteVertices(self):
        self.modus = 2
        
    def onActivatedRelocate(self):
        self.modus = 3

    def onActivatedCreateEdges(self):
        self.modus = 5
    
    def onActivatedDeleteEdges(self):
        self.modus = 6
        
    def onActivatedWipe(self):
        self.Current.G = Graph.Graph(list())
        self.Current.verticesData = list()
        self.Current.edgesData = list()
        self.Debug.setText("wiped graph [" + self.Current.Name + "]")
        self.modus = 0
        self.vertex_identifier_in_use = list()
        self.repaint()
        
    def onActivatedGrid(self):
        self.gridActive = self.Grid.isChecked()
        self.repaint()

    def onActivatedSelectGraph(self, text):
        for i in range(0, len(self.Data)):
            if self.Data[i].Name == text:
                self.Current = self.Data[i]
                self.CurrentIdx = i
                self.ComboGraphs.setCurrentIndex(i)
        self.Debug.setText("changed to " + text)
        self.onActivatedReset()
        self.repaint()
        
    def onActivatedGroupBoxMode(self):
        # reset previous error messages to avoid duplicates on repeated clicks
        self.loading_errors = list()
        if self.RadioSwitch1.isChecked():
            self.Window = 0
            self.pic.hide()
        if self.RadioSwitch2.isChecked():
            self.Window = 1
            self.pic.hide()
        if self.RadioSwitch3.isChecked():
            self.Window = 3
            self.pic.hide()
            self.copNumberResult = None  # Reset previous results
        if self.RadioSwitch4.isChecked():
            self.Window = 2

            V_T = list()
            E_T = list()
            try:
                import tdlib
                T, w = tdlib.exact_decomposition_cutset(self.Current.G)
                V_T = T.vertices()
                E_T = T.edges()
            except Exception:
                # Fallback: try NetworkX approximate treewidth/decomposition on Python
                try:
                    import networkx as nx
                    # build nx graph from Current.G
                    nxG = nx.Graph()
                    for v in self.Current.G.get_vertices():
                        nxG.add_node(v)
                    for (v1, v2) in self.Current.G.get_edges():
                        nxG.add_edge(v1, v2)

                    tw = None
                    decomp_graph = None
                    # Try min-fill-in first, then min-degree
                    try:
                        tw, decomp_graph = nx.approximation.treewidth_min_fill_in(nxG)
                    except Exception:
                        try:
                            tw, decomp_graph = nx.approximation.treewidth_min_degree(nxG)
                        except Exception:
                            decomp_graph = None

                    if decomp_graph is None:
                        raise RuntimeError("networkx decomposition unavailable")

                    # Normalize decomposition into bags and edges for drawing (best-effort across NX versions)
                    try:
                        bags = list(decomp_graph.nodes())
                        edges = list(decomp_graph.edges())
                    except Exception:
                        # If decomp_graph isn't a graph, treat it as an iterable of bags
                        bags = []
                        edges = []
                        try:
                            for i, b in enumerate(decomp_graph):
                                bags.append(b)
                                if i > 0:
                                    edges.append((i-1, i))
                        except Exception:
                            bags = [set(nxG.nodes())]
                            edges = []

                    # Convert to the simple (V_T, E_T) interface used below
                    V_T = [set(b) if not isinstance(b, (set, frozenset)) else set(b) for b in bags]
                    # Edges are pairs of indices into V_T; if edges contain bag labels, map them
                    index_of = {bags[i]: i for i in range(len(bags))}
                    E_T = []
                    for a, b in edges:
                        ai = index_of.get(a, a if isinstance(a, int) else None)
                        bi = index_of.get(b, b if isinstance(b, int) else None)
                        if ai is None or bi is None:
                            continue
                        E_T.extend([ai, bi])

                    # Inform the user of approximate width in the debug line
                    try:
                        self.Debug.setText(f"approx. treewidth ≈ {tw}")
                    except Exception:
                        pass
                except Exception:
                    self.loading_errors.append("Decomposition fallback failed: install tdlib or networkx.")
                    self.loading_errors.append("Windows tips:")
                    self.loading_errors.append("  - Approximation: pip install networkx")
                    self.loading_errors.append("  - Rendering: pip install pydot and install Graphviz, add to PATH")
                    self.onActivatedReset()
                    self.repaint()
                    return
            try:
                import pydot
                import os, shutil
                # Ensure Graphviz's 'dot' is available; on Windows, try common install locations
                if shutil.which('dot') is None and sys.platform.startswith('win'):
                    candidate_dirs = [
                        r"C:\\Program Files\\Graphviz\\bin",
                        r"C:\\Program Files (x86)\\Graphviz\\bin",
                    ]
                    for d in candidate_dirs:
                        if os.path.exists(os.path.join(d, 'dot.exe')):
                            os.environ['PATH'] = os.environ.get('PATH', '') + ";" + d
                            break
                # Re-check after updating PATH
                if shutil.which('dot') is None:
                    raise RuntimeError("Graphviz 'dot' not found on PATH")

                graph = pydot.Dot(graph_type='graph')
                for bag in V_T:
                    graph.add_node(pydot.Node(str(bag)))

                i = 0
                while i < (len(E_T)-1):
                    graph.add_edge(pydot.Edge(str(V_T[E_T[i]]), str(V_T[E_T[i+1]])))
                    i +=2

                # Show which 'dot' will be used for rendering
                try:
                    import shutil as _shutil
                    self.Debug.setText(f"rendering with dot: {_shutil.which('dot')}")
                except Exception:
                    pass

                graph.write_png('tmp.png')

            except Exception as e:
                # Provide clearer, platform-friendly instructions
                self.loading_errors.append("Unable to render the treedecomposition.")
                self.loading_errors.append("Install pydot and Graphviz, and ensure 'dot' is on PATH.")
                try:
                    self.loading_errors.append(f"Details: {str(e)}")
                except Exception:
                    pass
                if sys.platform.startswith('win'):
                    self.loading_errors.append("Windows hints:")
                    self.loading_errors.append("  - pip install pydot")
                    self.loading_errors.append("  - Install Graphviz (e.g. choco install graphviz) and restart terminal")
                else:
                    self.loading_errors.append("  - pip install pydot; apt/brew install graphviz")
                self.onActivatedReset()
                self.repaint()
                return

            self.pic.setPixmap(QtGui.QPixmap("tmp.png"))
            self.pic.setAlignment(QtCore.Qt.AlignCenter)
            self.pic.show()


        self.onActivatedReset()
        self.repaint()
    
    #Import Functions
    def onActivatedImportData(self, text):
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Load graph", "", "Graph File (*.gf)")
        if(filename == ''):
            return True
        try:
            # Read the file and fix line ending issues in Python 2 pickles
            with open(filename, 'rb') as fin:
                pickle_data = fin.read()
            
            # Fix Windows line endings in pickle protocol that cause import issues
            pickle_data = pickle_data.replace(b'\r\n', b'\n')
            
            # Map Python 2 modules to Python 3 equivalents
            sys.modules['copy_reg'] = sys.modules.get('copyreg')
            
            # Support loading pickles created with Python 2
            try:
                tmp = pickle.loads(pickle_data)
            except Exception:
                tmp = pickle.loads(pickle_data, encoding='latin1')
                
            self.addGraph(tmp)
            self.Debug.setText("loaded " + self.Current.Name + " from " + filename)
            try:
                self.graph_identifier_in_use.append(tmp.Name)
            except Exception:
                pass
        except Exception as e:
            self.Debug.setText("error: could not load file! " + str(e))
            QtWidgets.QMessageBox.about(self, "Loading Data", "Error! Do you have proper permissions?")
            return False
        self.Debug.setText("loaded data from " + filename)
        QtWidgets.QMessageBox.about(self, "Loading Data", "Done!")
        self.repaint()
        return True
    
    #Export Functions
    def onActivatedExportData(self):
        if len(self.Data) == 0:
            return True
        name = self.Current.Name
        filename, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Save graph", name+".gf", "Graph File (*.gf)")
        if filename != "":
            if(".gf" not in filename):
                filename = filename + ".gf"
            try:
                with open(filename, 'wb') as fout:
                    pickle.dump(self.Current, fout)
                self.Debug.setText("saved " + self.Current.Name + " to " + filename)
                QtWidgets.QMessageBox.about(self, "Saving graph", "Done!")
            except Exception as e:
                self.Debug.setText("error: could not save graph! " + str(e))
                QtWidgets.QMessageBox.about(self, "Saving graph", "Error! Do you have proper permissions?")
                return False
        return True

signal.signal(signal.SIGINT, signal.SIG_DFL)
app = QtWidgets.QApplication(sys.argv) 
main = CopsAndRobbers() 
mainColor = QtGui.QPalette()
# Use Window role instead of deprecated Background role in PyQt5
mainColor.setColor(QtGui.QPalette.Window, QtCore.Qt.lightGray)
main.setPalette(mainColor) 
screen = QtWidgets.QDesktopWidget().screenGeometry()
main.setFixedSize(screen.width(),screen.height())
main.show()
sys.exit(app.exec_())

