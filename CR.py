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
        # Central widget and main layout
        central = QtWidgets.QWidget(self)
        self.setCentralWidget(central)
        self.main_layout = QtWidgets.QHBoxLayout(central)

        # Left drawing area wrapper (keeps existing painting coordinates intact)
        self.drawing_area = QtWidgets.QWidget(self)
        self.drawing_area.setObjectName('drawing_area')
        self.drawing_area.setMinimumWidth(800)
        self.main_layout.addWidget(self.drawing_area, 1)

        # Right control panel
        self.control_panel = QtWidgets.QFrame(self)
        self.control_panel.setFrameShape(QtWidgets.QFrame.StyledPanel)
        self.control_panel.setFixedWidth(300)
        self.control_layout = QtWidgets.QVBoxLayout(self.control_panel)
        self.control_layout.setContentsMargins(10,10,10,10)
        self.control_layout.setSpacing(8)
        self.main_layout.addWidget(self.control_panel)

        self.pen = QtGui.QPen(QtGui.QColor(0,0,0))
        self.pen.setWidth(1) 
        self.brush = QtGui.QBrush(QtGui.QColor(160,120,80))
        self.brushSelected = QtGui.QBrush(QtGui.QColor(255,0,0))
        self.brushBoard = QtGui.QBrush(QtGui.QColor(220,220,220))
        self.font = QtGui.QFont("Helvetica", 12) 
        self.screen = QtWidgets.QDesktopWidget().screenGeometry()
        self.borderX = self.screen.width()
        self.borderY = self.screen.height()
        # Build mode group inside control panel
        self.GroupBoxMode = QtWidgets.QGroupBox("Mode:", self.control_panel)
        self.RadioSwitch1 = QtWidgets.QRadioButton("&Create Graph")
        self.RadioSwitch2 = QtWidgets.QRadioButton("&Play Cops and Robbers")
        self.RadioSwitch3 = QtWidgets.QRadioButton("&Cop Number")
        self.RadioSwitch4 = QtWidgets.QRadioButton("&Decomposition")
        self.RadioSwitch1.setChecked(True)
        self.vbox1 = QtWidgets.QVBoxLayout()
        self.vbox1.addWidget(self.RadioSwitch1)
        self.vbox1.addWidget(self.RadioSwitch2)
        self.vbox1.addWidget(self.RadioSwitch3)
        self.vbox1.addWidget(self.RadioSwitch4)
        self.vbox1.addStretch(1)
        self.GroupBoxMode.setLayout(self.vbox1)
        self.control_layout.insertWidget(0, self.GroupBoxMode)
        self.RadioSwitch1.clicked.connect(self.onActivatedGroupBoxMode)
        self.RadioSwitch2.clicked.connect(self.onActivatedGroupBoxMode)
        self.RadioSwitch3.clicked.connect(self.onActivatedGroupBoxMode)
        self.RadioSwitch4.clicked.connect(self.onActivatedGroupBoxMode)

        # Toolbar actions (keep on main window)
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

        # Graph selector
        self.ComboGraphs = QtWidgets.QComboBox(self.control_panel)
        self.ComboGraphs.setToolTip('Select or switch between graphs')
        self.ComboGraphs.activated[str].connect(self.onActivatedSelectGraph)
        self.control_layout.addWidget(self.ComboGraphs)

        # Vertex size combo
        self.ComboVertexSize = QtWidgets.QComboBox(self.control_panel)
        self.ComboVertexSize.addItem("Tiny")
        self.ComboVertexSize.addItem("Small")
        self.ComboVertexSize.addItem("Normal")
        self.ComboVertexSize.addItem("Large")
        self.ComboVertexSize.addItem("Huge")
        self.ComboVertexSize.setCurrentIndex(2)
        self.ComboVertexSize.activated[str].connect(self.onActivatedVertexSize)
        self.ComboVertexSize.setToolTip('Change the visual vertex diameter')
        self.control_layout.addWidget(self.ComboVertexSize)

        # Cops count
        self.ComboCopsCount = QtWidgets.QComboBox(self.control_panel)
        for n in range(1, 11):
            self.ComboCopsCount.addItem(str(n))
        self.ComboCopsCount.setCurrentIndex(1)
        self.ComboCopsCount.activated[str].connect(self.onActivatedCopsCount)
        self.ComboCopsCount.setToolTip('Number of cops for the simulation')
        self.ComboCopsCount.hide()
        self.control_layout.addWidget(self.ComboCopsCount)

        # Game controls
        self.ExecuteButton = QtWidgets.QPushButton("Catch!", self.control_panel)
        self.ExecuteButton.clicked.connect(self.onActivatedExecute)
        self.ExecuteButton.setToolTip('Execute one round with the current cop positions')
        self.ExecuteButton.hide()
        self.control_layout.addWidget(self.ExecuteButton)

        # Instruction label for modes (improves UX for Cops & Robbers)
        self.InstructionLabel = QtWidgets.QLabel('', self.control_panel)
        self.InstructionLabel.setWordWrap(True)
        self.InstructionLabel.setTextFormat(QtCore.Qt.RichText)  # Enable HTML/rich text support
        self.InstructionLabel.setStyleSheet('color: #333; font-size: 11px; padding: 5px; background-color: #f9f9f9; border: 1px solid #ddd; border-radius: 4px;')
        self.InstructionLabel.setFixedHeight(100)
        self.InstructionLabel.setAlignment(QtCore.Qt.AlignTop)
        self.control_layout.addWidget(self.InstructionLabel)

        self.CalculateButton = QtWidgets.QPushButton("Calculate Cop Number", self.control_panel)
        self.CalculateButton.clicked.connect(self.onActivatedCalculateCopNumber)
        self.CalculateButton.setToolTip('Compute the theoretical cop number for the current graph')
        self.CalculateButton.hide()
        self.control_layout.addWidget(self.CalculateButton)

        self.ResetButton = QtWidgets.QPushButton("Reset", self.control_panel)
        self.ResetButton.clicked.connect(self.onActivatedReset)
        self.ResetButton.setToolTip('Reset cop and robber positions')
        self.ResetButton.hide()
        self.control_layout.addWidget(self.ResetButton)

        # Vertex operations
        self.ButtonCreateVertices = QtWidgets.QPushButton("Create Vertices", self.control_panel)
        self.ButtonCreateVertices.clicked.connect(self.onActivatedCreateVertices)
        self.ButtonCreateVertices.setToolTip('Click on the canvas to add vertices')
        self.control_layout.addWidget(self.ButtonCreateVertices)

        self.ButtonDeleteVertices = QtWidgets.QPushButton("Delete Vertices", self.control_panel)
        self.ButtonDeleteVertices.clicked.connect(self.onActivatedDeleteVertices)
        self.ButtonDeleteVertices.setToolTip('Click on a vertex to remove it')
        self.control_layout.addWidget(self.ButtonDeleteVertices)

        self.ButtonRelocate = QtWidgets.QPushButton("Relocate Vertices", self.control_panel)
        self.ButtonRelocate.clicked.connect(self.onActivatedRelocate)
        self.ButtonRelocate.setToolTip('Move a vertex by clicking it and then clicking the new position')
        self.control_layout.addWidget(self.ButtonRelocate)

        # Edge operations
        self.ButtonCreateEdges = QtWidgets.QPushButton("Create Edges", self.control_panel)
        self.ButtonCreateEdges.clicked.connect(self.onActivatedCreateEdges)
        self.ButtonCreateEdges.setToolTip('Select two vertices to create an edge between them')
        self.control_layout.addWidget(self.ButtonCreateEdges)

        self.ButtonDeleteEdges = QtWidgets.QPushButton("Delete Edges", self.control_panel)
        self.ButtonDeleteEdges.clicked.connect(self.onActivatedDeleteEdges)
        self.ButtonDeleteEdges.setToolTip('Select two vertices to remove the edge between them')
        self.control_layout.addWidget(self.ButtonDeleteEdges)

        # Graph operations
        self.ButtonWipe = QtWidgets.QPushButton("Wipe", self.control_panel)
        self.ButtonWipe.clicked.connect(self.onActivatedWipe)
        self.ButtonWipe.setToolTip('Remove all vertices and edges from current graph')
        self.control_layout.addWidget(self.ButtonWipe)

        # Import/Export
        self.ButtonImportData = QtWidgets.QPushButton("Import from GF", self.control_panel)
        self.ButtonImportData.clicked.connect(self.onActivatedImportData)
        self.ButtonImportData.setToolTip('Load a graph from a .gf file')
        self.control_layout.addWidget(self.ButtonImportData)

        self.ButtonExportData = QtWidgets.QPushButton("Export to GF", self.control_panel)
        self.ButtonExportData.clicked.connect(self.onActivatedExportData)
        self.ButtonExportData.setToolTip('Save the current graph to a .gf file')
        self.control_layout.addWidget(self.ButtonExportData)

        self.loading_errors = list()

        # Grid
        self.Grid = QtWidgets.QCheckBox('Grid', self.control_panel)
        self.Grid.clicked.connect(self.onActivatedGrid)
        self.Grid.setToolTip('Snap new vertices to a grid')
        self.control_layout.addWidget(self.Grid)

        # Picture (for decomposition image)
        self.pic = QtWidgets.QLabel(self.drawing_area)
        self.pic.setAlignment(QtCore.Qt.AlignCenter)
        self.pic.hide()
        self.control_layout.addStretch(1)

        # Status bar and Debug proxy
        self.status = QtWidgets.QStatusBar(self)
        self.setStatusBar(self.status)
        self.status.showMessage('Ready')

        class DebugProxy:
            def __init__(self, statusbar):
                self._status = statusbar
            def setText(self, text):
                try:
                    self._status.showMessage(text)
                except Exception:
                    pass

        self.Debug = DebugProxy(self.status)

        # Internal state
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

        # CR pens/brushes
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
        # remember previous robber position to enforce adjacency on subsequent moves
        self.RobberOld = None
        
        self.CopsWon = False
        self.isMonotone = False
        self.initTurn = True
        self.robberSelected = False
        self.currentPlayer = 1  # 1 for User 1 (cops), 2 for User 2 (robber)
        
        # Cop Number calculation results
        self.copNumberResult = None

        # Styling for control panel
        self.control_panel.setStyleSheet("QFrame{background-color: #f5f5f5;} QGroupBox{font-weight: bold}")

        # Provide nicer default size and show
        screen = QtWidgets.QDesktopWidget().screenGeometry()
        self.borderX = screen.width()
        self.borderY = screen.height()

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
        try:
            self.status.showMessage(f"added graph [{G.Name}]")
        except Exception:
            pass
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
            # Display edge count
            if self.GraphsCount > 0 and len(self.Data) > 0:
                edge_count = self.Current.G.get_edges_count()
                vertex_count = len(self.Current.G.get_vertices())
                painter.drawText(self.borderX-180, 120, f"Vertices: {vertex_count}")
                painter.drawText(self.borderX-180, 140, f"Edges: {edge_count}")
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
        # Use thicker pen for edges in Cops & Robbers mode for better visibility
        if self.Window == 1:
            edge_pen = QtGui.QPen(QtGui.QColor(0,0,0))
            edge_pen.setWidth(2)
            painter.setPen(edge_pen)
        else:
            painter.setPen(self.pen)
        # Determine which vertices are selectable in Cops & Robbers mode
        allowed = None
        try:
            if self.Window == 1:
                allowed = self.allowed_vertices_for_selection()
        except Exception:
            allowed = None
        for i in range(0, len(self.Current.edgesData)):
            painter.drawLine(self.Current.edgesData[i][0],
                             self.Current.edgesData[i][1],
                             self.Current.edgesData[i][2],
                             self.Current.edgesData[i][3])
        # Reset pen for vertices
        painter.setPen(self.pen)
        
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
            # Draw vertex circle
            painter.drawEllipse(int(pos_x-svs/2), int(pos_y-svs/2), int(svs), int(svs))
            painter.drawText(int(pos_x -((svs/20)*len(ID))), int(pos_y+(svs/15)), ID)

            # If in Cops & Robbers mode, draw a ring to indicate whether the vertex is selectable
            try:
                vid = self.Current.verticesData[i][0]
                if allowed is not None:
                    if vid in allowed:
                        # selectable -> green thin ring
                        ring_pen = QtGui.QPen(QtGui.QColor(0,180,0))
                        ring_pen.setWidth(2)
                        painter.setPen(ring_pen)
                        painter.drawEllipse(int(pos_x-svs/2)-3, int(pos_y-svs/2)-3, int(svs)+6, int(svs)+6)
                        painter.setPen(self.pen)
                    else:
                        # not selectable -> light red ring
                        ring_pen = QtGui.QPen(QtGui.QColor(200,80,80))
                        ring_pen.setWidth(1)
                        painter.setPen(ring_pen)
                        painter.drawEllipse(int(pos_x-svs/2)-2, int(pos_y-svs/2)-2, int(svs)+4, int(svs)+4)
                        painter.setPen(self.pen)
            except Exception:
                pass
            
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

    def allowed_vertices_for_selection(self):
        """Return a set of vertex ids that are selectable for the current player in CR mode."""
        verts = set(self.Current.G.get_vertices())
        # Default: all vertices
        if self.currentPlayer == 1:
            # Cops: initial placement allows any vertex
            if self.initTurn or not self.CopsOld:
                return set(verts)
            # Determine which cop is being placed (by number already placed)
            cop_index = len(self.Cops)
            
            # If this cop has a previous position, only allow that position and its neighbors
            if cop_index < len(self.CopsOld):
                old_cop_position = self.CopsOld[cop_index]
                allowed = set()
                allowed.add(old_cop_position)  # Same position allowed
                try:
                    for e in self.Current.G.get_incident_edges(old_cop_position):
                        # e is [old, neighbor]
                        allowed.add(e[1])
                except Exception:
                    return set(verts)
                return allowed
            else:
                # More cops than before - allow all (shouldn't happen in normal gameplay)
                return set(verts)

        if self.currentPlayer == 2:
            # Robber: initial placement any vertex allowed
            if self.initTurn or self.RobberOld is None:
                return set(verts)
            allowed = set()
            allowed.add(self.RobberOld)
            try:
                for e in self.Current.G.get_incident_edges(self.RobberOld):
                    allowed.add(e[1])
            except Exception:
                return set(verts)
            return allowed

        return set(verts)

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
            # If not the initial placement phase, enforce adjacency to previous cop positions
            if not self.initTurn and len(self.CopsOld) > 0:
                # Determine which cop slot is being filled (by current number of cops placed)
                cop_index = len(self.Cops)
                
                # Check if this cop slot has a previous position
                if cop_index < len(self.CopsOld):
                    # This cop should only move adjacent to its own previous position
                    old_cop_position = self.CopsOld[cop_index]
                    allowed_positions = set()
                    allowed_positions.add(old_cop_position)  # Same position is allowed
                    try:
                        # Add adjacent positions
                        for e in self.Current.G.get_incident_edges(old_cop_position):
                            allowed_positions.add(e[1])
                    except Exception:
                        # If graph API isn't available, fallback to allowing all
                        allowed_positions = None

                    if allowed_positions is not None and name not in allowed_positions:
                        self.status.showMessage(f'Invalid move: Cop {cop_index + 1} must move to the same or an adjacent vertex to its previous position ({old_cop_position}).')
                        return None
                else:
                    # More cops than before - this shouldn't happen in normal gameplay
                    # But allow it for flexibility
                    pass

            if name in self.Cops:
                # Find which cop slot this is (by index in self.Cops)
                cop_slot_index = self.Cops.index(name)
                self.Cops.pop(cop_slot_index)
                self.CopsSelectedCount -= 1
                remaining = self.CopsCount - self.CopsSelectedCount
                self.status.showMessage(f"Removed cop from vertex {name}. {remaining} cop(s) remaining to place.")
                # Update instruction
                if self.initTurn:
                    try:
                        self.InstructionLabel.setText(f"<b>User 1 (Cops):</b><br>Removed cop from vertex {name}.<br>Click on any vertex to place {remaining} more cop(s). Green rings show valid positions.")
                    except Exception:
                        pass
                else:
                    try:
                        cop_num = cop_slot_index + 1
                        old_pos = self.CopsOld[cop_slot_index] if cop_slot_index < len(self.CopsOld) else "?"
                        self.InstructionLabel.setText(f"<b>User 1 (Cops):</b><br>Removed cop {cop_num} from vertex {name}.<br>Click on a green vertex (adjacent to cop {cop_num}'s old position {old_pos}) to place it again.")
                    except Exception:
                        pass
            else:
                if self.CopsSelectedCount < self.CopsCount:
                    self.Cops.append(name)
                    self.CopsSelectedCount += 1
                    remaining = self.CopsCount - self.CopsSelectedCount
                    self.status.showMessage(f"Placed cop {self.CopsSelectedCount} on vertex {name} ({self.CopsSelectedCount}/{self.CopsCount})")
                    # Update instruction label with detailed guidance
                    if self.initTurn:
                        if remaining > 0:
                            try:
                                self.InstructionLabel.setText(f"<b>User 1 (Cops):</b><br>✓ Cop {self.CopsSelectedCount} placed on vertex {name}.<br>Place {remaining} more cop(s). Click any vertex. Click a placed cop again to remove it.")
                            except Exception:
                                pass
                        else:
                            try:
                                self.InstructionLabel.setText(f"<b>User 1 (Cops):</b><br>✓ All {self.CopsCount} cop(s) placed!<br>Waiting for User 2 to place the robber...")
                            except Exception:
                                pass
                    else:
                        # Not initial turn - show which cop was placed
                        cop_num = self.CopsSelectedCount
                        old_pos = self.CopsOld[cop_num - 1] if (cop_num - 1) < len(self.CopsOld) else "?"
                        if remaining > 0:
                            try:
                                self.InstructionLabel.setText(f"<b>User 1 (Cops):</b><br>✓ Cop {cop_num} moved to vertex {name} (was at {old_pos}).<br>Place {remaining} more cop(s). Green rings show valid positions for each cop.")
                            except Exception:
                                pass
                        else:
                            try:
                                self.InstructionLabel.setText(f"<b>User 1 (Cops):</b><br>✓ All {self.CopsCount} cop(s) moved!<br>Waiting for User 2 to move the robber...")
                            except Exception:
                                pass
                    # Once all cops are selected, switch to User 2
                    if self.CopsSelectedCount == self.CopsCount:
                        self.currentPlayer = 2
                        self.Debug.setText("User 1 (Cops) done. User 2: Select the robber's position.")
                        if self.initTurn:
                            try:
                                self.InstructionLabel.setText('<b>User 2 (Robber):</b><br>All cops are placed!<br>Click on any vertex to place the robber, then press the "Catch!" button to start the game.')
                            except Exception:
                                pass
                        else:
                            try:
                                self.InstructionLabel.setText('<b>User 2 (Robber):</b><br>All cops have moved!<br>Click on a green vertex (adjacent to robber\'s current position) to move the robber, then press "Catch!"')
                            except Exception:
                                pass
        
        # User 2 selects robber
        elif self.currentPlayer == 2 and not self.robberSelected:
            # Enforce adjacency for robber moves if this is not the initial placement
            if (not self.initTurn) and (self.RobberOld is not None):
                allowed = False
                try:
                    # same vertex allowed
                    if self.RobberOld == name:
                        allowed = True
                    # adjacent allowed
                    if self.Current.G.exists_edge(self.RobberOld, name):
                        allowed = True
                except Exception:
                    # if graph API fails, allow by default
                    allowed = True

                if not allowed:
                    self.status.showMessage(f'Invalid move: Robber must move to the same vertex or an adjacent vertex to its current position ({self.RobberOld}).')
                    try:
                        self.InstructionLabel.setText(f'<b>User 2 (Robber):</b><br>❌ Invalid move!<br>Robber must move to vertex {self.RobberOld} (stay) or an adjacent vertex. Green rings show valid positions.')
                    except Exception:
                        pass
                    return None

            self.Robber = name
            self.robberSelected = True
            if self.initTurn:
                self.status.showMessage(f"Robber placed on vertex {name}. Ready to start!")
                self.Debug.setText("User 2 (Robber) selected. Click 'Catch!' to start the game.")
                try:
                    self.InstructionLabel.setText(f'<b>User 2 (Robber):</b><br>✓ Robber placed on vertex {name}.<br>Press the "Catch!" button to execute the first round and see if cops can catch the robber!')
                except Exception:
                    pass
            else:
                self.status.showMessage(f"Robber moved to vertex {name}. Ready to execute round!")
                self.Debug.setText(f"Robber moved from {self.RobberOld} to {name}. Click 'Catch!' to execute.")
                try:
                    self.InstructionLabel.setText(f'<b>User 2 (Robber):</b><br>✓ Robber moved to vertex {name} (was at {self.RobberOld}).<br>Press "Catch!" to execute this round and check if cops caught the robber!')
                except Exception:
                    pass
                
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
        # Check if graph has vertices using current graph
        if self.GraphsCount == 0 or len(self.Data) == 0 or len(self.Current.G.get_vertices()) == 0:
            self.Debug.setText("Graph has no vertices!")
            return None
        
        # Check if both cops and robber are selected before starting
        if not self.robberSelected or self.CopsSelectedCount < self.CopsCount:
            missing_cops = self.CopsCount - self.CopsSelectedCount
            error_msg = f"Not ready! "
            if self.CopsSelectedCount < self.CopsCount:
                error_msg += f"Place {missing_cops} more cop(s). "
            if not self.robberSelected:
                error_msg += "Place the robber."
            self.Debug.setText(error_msg)
            try:
                self.status.showMessage(error_msg)
            except Exception:
                pass
            try:
                instruction_text = '<b>⚠ Not Ready to Execute:</b><br>'
                if self.CopsSelectedCount < self.CopsCount:
                    instruction_text += f'• Place {missing_cops} more cop(s) first.<br>'
                if not self.robberSelected:
                    instruction_text += '• Place the robber first.<br>'
                instruction_text += 'Then press "Catch!" to execute the round.'
                self.InstructionLabel.setText(instruction_text)
            except Exception:
                pass
            return None
        # We're moving from selection to evaluation: record that we've left the initial placement phase
        self.initTurn = False
        intersection = SetOp.intersection(self.CopsOld, self.Cops)

        tmp1_graph = copy.deepcopy(self.Current.G)
        tmp1_graph.delete_vertices(intersection)
        tmp2_graph = copy.deepcopy(self.Current.G)
        tmp2_graph.delete_vertices(self.CopsOld)

        comp_new = tmp1_graph.get_components_DFS()
        comp_old = tmp2_graph.get_components_DFS()

        # Find the robber's component in the old graph (before cop moves)
        robber_found_old = False
        for i in range(0, len(comp_old)):
            if self.Robber in comp_old[i]:
                comp_old = SetOp.sort(comp_old[i])
                robber_found_old = True
                break

        # Find the robber's component in the new graph (after cop moves)
        robber_found_new = False
        for i in range(0, len(comp_new)):
            if self.Robber in comp_new[i]:
                comp_new = SetOp.sort(comp_new[i])
                robber_found_new = True
                
                # Check if move is monotone (robber's component didn't grow)
                if robber_found_old and comp_new == comp_old:
                    self.isMonotone = True
                else:
                    self.isMonotone = False

                # Remove cop positions from the robber's component
                comp_new = SetOp.difference(comp_new, self.Cops)
                # Check if robber is caught: component should be empty after removing cop positions
                if SetOp.isEmpty(comp_new):
                    self.CopsWon = True
                    cops_positions = ", ".join([f"Cop {i+1} at {pos}" for i, pos in enumerate(self.Cops)])
                    try:
                        self.status.showMessage(f"🎉 Cops won! Robber captured at vertex {self.Robber}!")
                    except Exception:
                        pass
                    try:
                        instruction_text = '<b>🎉 Game Over - Cops Win!</b><br>'
                        instruction_text += f'The robber was caught at vertex {self.Robber}.<br>'
                        instruction_text += f'Cop positions: {cops_positions}<br><br>'
                        instruction_text += 'Press "Reset" to play again with the same graph, or create a new graph.'
                        self.InstructionLabel.setText(instruction_text)
                    except Exception:
                        pass
                    self.repaint()
                    # Show modal game-over dialog
                    try:
                        QtWidgets.QMessageBox.information(
                            self, 
                            'Game Over - Cops Win!', 
                            f'Cops have successfully captured the robber at vertex {self.Robber}!\n\n'
                            f'Cop positions: {cops_positions}\n\n'
                            'Press "Reset" to play again.'
                        )
                    except Exception:
                        pass
                    return None
                break
        
        # If robber not found in components, there might be an error
        if not robber_found_new:
            self.Debug.setText("Warning: Could not find robber in graph components. Check graph structure.")
            try:
                self.status.showMessage("Warning: Could not find robber in graph components.")
            except Exception:
                pass

        # Not a capture: prepare for the next round
        # Remember previous placements to enforce adjacency rules next round
        try:
            self.RobberOld = copy.deepcopy(self.Robber)
        except Exception:
            self.RobberOld = self.Robber
        self.CopsOld = copy.deepcopy(self.Cops)
        self.Cops = list()
        self.Robber = str()
        self.robberSelected = False
        self.CopsSelectedCount = 0
        self.currentPlayer = 1

        # Explain the result and instruct the user to move cops to adjacent vertices
        move_type = "monotone" if self.isMonotone else "non-monotone"
        try:
            comp_size = len(comp_new) if isinstance(comp_new, list) else 0
        except Exception:
            comp_size = 0

        # Create detailed instruction message
        cops_positions_str = ", ".join([f"Cop {i+1} at {pos}" for i, pos in enumerate(self.CopsOld)])
        try:
            move_result_msg = f"Round completed: {move_type} move. "
            if self.isMonotone:
                move_result_msg += "The robber's escape area did not grow (good for cops!). "
            else:
                move_result_msg += "The robber's escape area grew (robber gained advantage). "
            move_result_msg += f"Robber component size: {comp_size} vertices."
            self.status.showMessage(move_result_msg)
        except Exception:
            pass
        
        try:
            instruction_text = f'<b>Round Result:</b><br>'
            instruction_text += f'✓ {move_type.capitalize()} move executed.<br>'
            instruction_text += f'Previous cop positions: {cops_positions_str}<br><br>'
            instruction_text += f'<b>Next: User 1 (Cops)</b><br>'
            instruction_text += f'Move each cop to the same or adjacent vertex to its previous position.<br>'
            instruction_text += f'• Green rings show valid positions for each cop.<br>'
            instruction_text += f'• Place all {self.CopsCount} cop(s), then User 2 will move the robber.'
            self.InstructionLabel.setText(instruction_text)
        except Exception:
            pass
        self.Debug.setText(f"User 1: Move {self.CopsCount} cop(s). Each cop can only move to its own previous position or adjacent vertices.")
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
            prompt = f"User 1: Select {self.CopsCount} cop position(s)."
            self.Debug.setText(prompt)
            try:
                instruction_text = f'<b>Welcome to Cops and Robbers!</b><br>'
                instruction_text += f'<b>User 1 (Cops):</b> Place {self.CopsCount} cop(s) on the graph.<br>'
                instruction_text += f'• Click on any vertex to place a cop (blue circle).<br>'
                instruction_text += f'• Click a placed cop again to remove it.<br>'
                instruction_text += f'• After placing all cops, User 2 will place the robber.'
                self.InstructionLabel.setText(instruction_text)
            except Exception:
                pass
        else:
            self.Debug.setText("")
            try:
                self.InstructionLabel.setText("")
            except Exception:
                pass
        self.repaint()
    
    def onActivatedCopsCount(self, text):
        cnt = int(text)
        self.CopsCount = cnt
        self.onActivatedReset()
        if self.Window == 1:
            prompt = f"User 1: Select {self.CopsCount} cop position(s)."
            self.Debug.setText(prompt)
            try:
                instruction_text = f'<b>Cops count changed to {self.CopsCount}</b><br>'
                instruction_text += f'<b>User 1 (Cops):</b> Place {self.CopsCount} cop(s) on the graph.<br>'
                instruction_text += '• Click on any vertex to place a cop.<br>'
                instruction_text += '• Click a placed cop again to remove it.<br>'
                instruction_text += '• After placing all cops, User 2 will place the robber.'
                self.InstructionLabel.setText(instruction_text)
            except Exception:
                pass
    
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
            # Enter Cops & Robbers mode: reset and show instructions
            self.Window = 1
            self.pic.hide()
            # Update Vertices when switching to this mode
            if self.GraphsCount > 0 and len(self.Data) > 0:
                self.Vertices = self.Current.G.get_vertices()
            try:
                self.onActivatedReset()
            except Exception:
                pass
            msg = f"Cops & Robbers mode: Place {self.CopsCount} cop(s) to start the game."
            try:
                self.status.showMessage(msg)
            except Exception:
                pass
            try:
                instruction_text = '<b>How to Play Cops and Robbers:</b><br>'
                instruction_text += '1. <b>User 1 (Cops):</b> Place cops on vertices (blue circles).<br>'
                instruction_text += '2. <b>User 2 (Robber):</b> Place robber on a vertex (red circle).<br>'
                instruction_text += '3. Press <b>"Catch!"</b> to execute a round.<br>'
                instruction_text += '4. Cops win if they catch the robber on the same vertex.<br>'
                instruction_text += '5. Each player can only move to adjacent vertices (or stay).<br><br>'
                instruction_text += f'<b>Start:</b> User 1, place {self.CopsCount} cop(s) by clicking vertices!'
                self.InstructionLabel.setText(instruction_text)
            except Exception:
                pass
        if self.RadioSwitch3.isChecked():
            self.Window = 3
            self.pic.hide()
            self.copNumberResult = None  # Reset previous results
            try:
                self.InstructionLabel.setText('Cop Number mode: Click "Calculate Cop Number" to compute the minimum cops. Load or create a graph first.')
            except Exception:
                pass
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

