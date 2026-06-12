"""
Programming Lab 2 - Project 3
Word Frequency Heap Visualizer with GUI

This program provides a graphical interface to visualize the dual-key heap
structure as words are processed from a text file.
"""

import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                             QTextEdit, QScrollArea, QSplitter)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter, QPen, QFont, QColor
from word_frequency_heap import DualKeyHeap, clean_word


class HeapVisualizerWidget(QWidget):
    """Widget to draw the heap structure visually"""
    
    def __init__(self):
        super().__init__()
        self.heap = None
        self.setMinimumSize(800, 600)
        
    def set_heap(self, heap):
        """Update the heap to visualize"""
        self.heap = heap
        self.update()  # Trigger repaint
        
    def paintEvent(self, event):
        """Draw the heap structure"""
        if not self.heap or len(self.heap.heap) == 0:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Calculate layout
        node_width = 120
        node_height = 40
        level_height = 100
        start_x = self.width() // 2
        start_y = 50
        
        # Draw nodes level by level
        self._draw_heap_recursive(painter, 0, start_x, start_y, 
                                 self.width() // 4, node_width, node_height, level_height)
    
    def _draw_heap_recursive(self, painter, index, x, y, offset, 
                            node_width, node_height, level_height):
        """Recursively draw heap nodes"""
        if index >= len(self.heap.heap):
            return
            
        node = self.heap.heap[index]
        
        # Draw connections to children first (so they appear behind nodes)
        left_idx = self.heap._left_child_index(index)
        right_idx = self.heap._right_child_index(index)
        
        pen = QPen(QColor(100, 100, 100))
        pen.setWidth(2)
        painter.setPen(pen)
        
        if left_idx < len(self.heap.heap):
            left_x = x - offset
            left_y = y + level_height
            painter.drawLine(x, y + node_height // 2, left_x, left_y)
            self._draw_heap_recursive(painter, left_idx, left_x, left_y, 
                                     offset // 2, node_width, node_height, level_height)
        
        if right_idx < len(self.heap.heap):
            right_x = x + offset
            right_y = y + level_height
            painter.drawLine(x, y + node_height // 2, right_x, right_y)
            self._draw_heap_recursive(painter, right_idx, right_x, right_y, 
                                     offset // 2, node_width, node_height, level_height)
        
        # Draw the node itself
        node_x = x - node_width // 2
        node_y = y - node_height // 2
        
        # Node background
        if index == 0:
            painter.setBrush(QColor(100, 200, 100))  # Root is green
        else:
            painter.setBrush(QColor(200, 200, 255))  # Other nodes are light blue
        
        pen = QPen(QColor(0, 0, 0))
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawRoundedRect(node_x, node_y, node_width, node_height, 5, 5)
        
        # Node text
        painter.setPen(QColor(0, 0, 0))
        font = QFont("Arial", 10, QFont.Bold)
        painter.setFont(font)
        text = f"{node.word} ({node.count})"
        painter.drawText(node_x, node_y, node_width, node_height, 
                        Qt.AlignCenter, text)


class HeapVisualizerApp(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.heap = DualKeyHeap()
        self.words_list = []
        self.current_step = 0
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("Heap Görselleştirici - Programlama Lab 2 Proje 3")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Top controls
        controls_layout = QHBoxLayout()
        
        self.select_file_btn = QPushButton("📁 Dosya Seç")
        self.select_file_btn.clicked.connect(self.select_file)
        controls_layout.addWidget(self.select_file_btn)
        
        self.file_label = QLabel("Dosya seçilmedi")
        controls_layout.addWidget(self.file_label)
        
        controls_layout.addStretch()
        
        main_layout.addLayout(controls_layout)
        
        # Step controls
        step_layout = QHBoxLayout()
        
        self.step_label = QLabel("Adım: 0 / 0")
        step_layout.addWidget(self.step_label)
        
        self.prev_btn = QPushButton("← Önceki")
        self.prev_btn.clicked.connect(self.previous_step)
        self.prev_btn.setEnabled(False)
        step_layout.addWidget(self.prev_btn)
        
        self.next_btn = QPushButton("Sonraki →")
        self.next_btn.clicked.connect(self.next_step)
        self.next_btn.setEnabled(False)
        step_layout.addWidget(self.next_btn)
        
        self.reset_btn = QPushButton("🔄 Başa Dön")
        self.reset_btn.clicked.connect(self.reset_visualization)
        self.reset_btn.setEnabled(False)
        step_layout.addWidget(self.reset_btn)
        
        self.show_result_btn = QPushButton("📊 Sonuçları Göster")
        self.show_result_btn.clicked.connect(self.show_final_results)
        self.show_result_btn.setEnabled(False)
        step_layout.addWidget(self.show_result_btn)
        
        step_layout.addStretch()
        
        main_layout.addLayout(step_layout)
        
        # Splitter for visualization and info
        splitter = QSplitter(Qt.Horizontal)
        
        # Left side - heap visualization
        self.heap_widget = HeapVisualizerWidget()
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.heap_widget)
        scroll_area.setWidgetResizable(True)
        splitter.addWidget(scroll_area)
        
        # Right side - information panel
        info_widget = QWidget()
        info_layout = QVBoxLayout()
        info_widget.setLayout(info_layout)
        
        info_layout.addWidget(QLabel("<b>Mevcut Adım Bilgisi:</b>"))
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        info_layout.addWidget(self.info_text)
        
        info_layout.addWidget(QLabel("<b>Heap İçeriği:</b>"))
        self.heap_contents = QTextEdit()
        self.heap_contents.setReadOnly(True)
        info_layout.addWidget(self.heap_contents)
        
        splitter.addWidget(info_widget)
        splitter.setSizes([700, 500])
        
        main_layout.addWidget(splitter)
        
        # Status bar
        self.statusBar().showMessage("Hazır. Lütfen bir metin dosyası seçin.")
        
    def select_file(self):
        """Open file dialog to select text file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Metin Dosyası Seç", "", "Metin Dosyaları (*.txt);;Tüm Dosyalar (*)"
        )
        
        if file_path:
            self.load_file(file_path)
            
    def load_file(self, file_path):
        """Load and process the text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                
            # Extract all words
            self.words_list = []
            for line in content.split('\n'):
                words = line.split()
                for word in words:
                    cleaned = clean_word(word)
                    if cleaned:
                        self.words_list.append(cleaned)
            
            if len(self.words_list) == 0:
                self.statusBar().showMessage("Dosyada geçerli kelime bulunamadı!")
                return
                
            # Reset for visualization
            self.current_step = 0
            self.heap = DualKeyHeap()
            self.file_label.setText(f"Dosya: {file_path.split('/')[-1]} ({len(self.words_list)} kelime)")
            
            # Enable controls
            self.next_btn.setEnabled(True)
            self.reset_btn.setEnabled(True)
            self.show_result_btn.setEnabled(True)
            
            self.update_step_display()
            self.statusBar().showMessage(f"{len(self.words_list)} kelime yüklendi. İlerlemek için 'Sonraki' tuşuna basın.")
            
        except Exception as e:
            self.statusBar().showMessage(f"Dosya yükleme hatası: {e}")
            
    def next_step(self):
        """Process next word and update visualization"""
        if self.current_step >= len(self.words_list):
            return
            
        word = self.words_list[self.current_step]
        key = word.lower()
        
        # Check if word exists before processing
        word_existed = self.heap.word_exists(key)
        old_count = 0
        if word_existed:
            old_count = self.heap.heap[self.heap.word_map[key]].count
        
        # Process the word
        self.heap.process_word(word)
        
        self.current_step += 1
        
        # Update display
        self.update_step_display()
        
        # Update info
        if word_existed:
            info = f"<b>Adım {self.current_step}:</b> '{word}' işleniyor<br>"
            info += f"→ Kelime heap'te zaten var<br>"
            info += f"→ Sayı artırılıyor: {old_count} → {old_count + 1}<br>"
            info += f"→ Yeniden sıralanıyor (bubble up)"
        else:
            info = f"<b>Adım {self.current_step}:</b> '{word}' işleniyor<br>"
            info += f"→ Yeni kelime!<br>"
            info += f"→ Sayı = 1 ile ekleniyor<br>"
            info += f"→ Doğru konuma taşınıyor (bubble up)"
        
        self.info_text.setHtml(info)
        
        # Update heap visualization
        self.heap_widget.set_heap(self.heap)
        
        # Update heap contents
        self.update_heap_contents()
        
        # Update buttons
        self.prev_btn.setEnabled(self.current_step > 0)
        self.next_btn.setEnabled(self.current_step < len(self.words_list))
        
        self.statusBar().showMessage(f"İşlendi: {word}")
        
    def previous_step(self):
        """Go back to previous step (requires rebuilding heap)"""
        if self.current_step <= 0:
            return
            
        self.current_step -= 1
        
        # Rebuild heap from scratch up to current step
        self.heap = DualKeyHeap()
        for i in range(self.current_step):
            self.heap.process_word(self.words_list[i])
        
        self.update_step_display()
        self.heap_widget.set_heap(self.heap)
        self.update_heap_contents()
        
        if self.current_step > 0:
            word = self.words_list[self.current_step - 1]
            self.info_text.setHtml(f"<b>Geri gidildi:</b> '{word}' işlendikten sonra")
        else:
            self.info_text.setHtml("<b>Başlangıca dönüldü</b><br>İşlemeye başlamak için 'Sonraki' tuşuna basın.")
        
        self.prev_btn.setEnabled(self.current_step > 0)
        self.next_btn.setEnabled(True)
        
    def reset_visualization(self):
        """Reset to beginning"""
        self.current_step = 0
        self.heap = DualKeyHeap()
        self.update_step_display()
        self.heap_widget.set_heap(self.heap)
        self.info_text.clear()
        self.heap_contents.clear()
        self.prev_btn.setEnabled(False)
        self.next_btn.setEnabled(True)
        self.statusBar().showMessage("Sıfırlandı. Başlamak için 'Sonraki' tuşuna basın.")
        
    def update_step_display(self):
        """Update step counter label"""
        self.step_label.setText(f"Adım: {self.current_step} / {len(self.words_list)}")
        
    def update_heap_contents(self):
        """Update the heap contents display"""
        if len(self.heap.heap) == 0:
            self.heap_contents.setText("Heap boş")
            return
            
        contents = "<b>Heap Dizisi:</b><br>"
        for i, node in enumerate(self.heap.heap):
            if i == 0:
                contents += f"[{i}] <b style='color:green'>{node.word}({node.count})</b> - ROOT<br>"
            else:
                parent_idx = self.heap._parent_index(i)
                contents += f"[{i}] {node.word}({node.count}) - parent:[{parent_idx}]<br>"
        
        contents += "<br><b>Harflere Göre Gruplandırılmış:</b><br>"
        letter_groups = {}
        for node in self.heap.heap:
            letter = node.first_letter
            if letter not in letter_groups:
                letter_groups[letter] = []
            letter_groups[letter].append(node)
        
        for letter in sorted(letter_groups.keys()):
            nodes_str = ", ".join(f"{n.word}({n.count})" for n in letter_groups[letter])
            contents += f"<b>{letter}:</b> {nodes_str}<br>"
        
        self.heap_contents.setHtml(contents)
        
    def show_final_results(self):
        """Show the final sorted output"""
        if len(self.words_list) == 0:
            return
            
        # Process all remaining words
        while self.current_step < len(self.words_list):
            word = self.words_list[self.current_step]
            self.heap.process_word(word)
            self.current_step += 1
        
        # Extract sorted results
        results = self.heap.extract_sorted()
        
        # Display results
        output = "<h2>Son Sonuçlar - Sıralı Çıktı</h2>"
        output += "<table border='1' cellpadding='5' style='border-collapse: collapse;'>"
        output += "<tr><th>Kelime</th><th>Frekans</th></tr>"
        
        current_letter = None
        for word, count in results:
            first_letter = word[0].upper()
            if current_letter != first_letter:
                if current_letter is not None:
                    output += "<tr><td colspan='2'>&nbsp;</td></tr>"
                current_letter = first_letter
            
            output += f"<tr><td><b>{word}</b></td><td style='text-align:center'>{count}</td></tr>"
        
        output += "</table>"
        output += f"<br><b>Toplam benzersiz kelime: {len(results)}</b>"
        
        self.info_text.setHtml(output)
        
        # Note: heap is now empty after extraction
        self.heap_widget.set_heap(None)
        self.heap_contents.setHtml("<i>Heap çıkarıldı ve artık boş</i>")
        
        self.statusBar().showMessage("Son sonuçlar gösteriliyor!")


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    window = HeapVisualizerApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
