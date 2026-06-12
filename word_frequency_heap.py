"""
Programming Lab 2 - Project 3
Word Frequency Counter using Dual-Key Heap

This program reads a text file, counts word frequencies, and outputs results
sorted by first letter (A-Z), then by frequency (highest to lowest) within each letter.
"""

class HeapNode:
    """
    Represents a node in the heap structure.
    Each node stores a word and its frequency count.
    """
    def __init__(self, word, key, count=1):
        self.word = word  # Original casing for display
        self.key = key    # Lowercase for comparison
        self.count = count
        self.first_letter = key[0].upper()
    
    def __repr__(self):
        return f"{self.word}({self.count})"


class DualKeyHeap:
    """
    Custom Heap implementation with two keys:
    - Key 1: First letter of word (min-heap behavior: A has highest priority)
    - Key 2: Frequency count (max-heap behavior within same letter: higher count has priority)
    
    The heap maintains the property that:
    1. Parent's first letter <= child's first letter (alphabetically)
    2. If parent and child have same first letter, parent's count >= child's count
    """
    
    def __init__(self):
        self.heap = []
        self.word_map = {}  # Maps lowercase key -> index in heap for O(1) lookup
    
    def _parent_index(self, i):
        """Return parent index of node at index i"""
        return (i - 1) // 2
    
    def _left_child_index(self, i):
        """Return left child index of node at index i"""
        return 2 * i + 1
    
    def _right_child_index(self, i):
        """Return right child index of node at index i"""
        return 2 * i + 2
    
    def _compare(self, node1, node2):
        """
        Compare two nodes based on dual-key logic.
        Returns:
        - Negative if node1 should be higher in heap than node2
        - Positive if node2 should be higher in heap than node1
        - Zero if they are equal priority
        """
        # First compare by letter (alphabetically - A comes before Z)
        if node1.first_letter < node2.first_letter:
            return -1
        elif node1.first_letter > node2.first_letter:
            return 1
        else:
            # Same letter: compare by count (higher count comes first)
            if node1.count > node2.count:
                return -1
            elif node1.count < node2.count:
                return 1
            else:
                return 0
    
    def _swap(self, i, j):
        """Swap two nodes in the heap and update the word_map"""
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
        self.word_map[self.heap[i].key] = i
        self.word_map[self.heap[j].key] = j
    
    def _bubble_up(self, index):
        """Move node at index up the heap to maintain heap property"""
        while index > 0:
            parent_idx = self._parent_index(index)
            # If current node should be higher priority than parent, swap
            if self._compare(self.heap[index], self.heap[parent_idx]) < 0:
                self._swap(index, parent_idx)
                index = parent_idx
            else:
                break
    
    def _bubble_down(self, index):
        """Move node at index down the heap to maintain heap property"""
        size = len(self.heap)
        
        while True:
            smallest = index
            left = self._left_child_index(index)
            right = self._right_child_index(index)
            
            # Find the node with highest priority among parent and children
            if left < size and self._compare(self.heap[left], self.heap[smallest]) < 0:
                smallest = left
            
            if right < size and self._compare(self.heap[right], self.heap[smallest]) < 0:
                smallest = right
            
            # If parent is not the highest priority, swap with child
            if smallest != index:
                self._swap(index, smallest)
                index = smallest
            else:
                break
    
    def word_exists(self, key):
        """Check if a word already exists in the heap (by lowercase key)"""
        return key in self.word_map
    
    def insert(self, word, key):
        """
        Insert a new word into the heap with count = 1.
        word: original casing for display
        key: lowercase for comparison
        """
        node = HeapNode(word, key, 1)
        self.heap.append(node)
        index = len(self.heap) - 1
        self.word_map[key] = index
        self._bubble_up(index)
    
    def update_count(self, key):
        """
        Increment the count of an existing word and re-heapify.
        key: lowercase key to find the word
        """
        index = self.word_map[key]
        self.heap[index].count += 1
        
        # After incrementing count, the node may need to move up
        # (higher count = higher priority within same letter)
        self._bubble_up(index)
    
    def process_word(self, word):
        """
        Main method to process a word from the file.
        word: original casing preserved
        If word exists: increment count and re-heapify
        If word is new: insert with count = 1
        """
        key = word.lower()  # Use lowercase for comparison
        if self.word_exists(key):
            self.update_count(key)
        else:
            self.insert(word, key)
    
    def extract_sorted(self):
        """
        Extract all elements from heap in sorted order.
        Returns list of (word, count) tuples sorted by:
        1. First letter (A-Z)
        2. Frequency (highest to lowest) within same letter
        """
        result = []
        
        # Extract all elements by repeatedly removing root
        while len(self.heap) > 0:
            # Remove root (highest priority element)
            root = self.heap[0]
            result.append((root.word, root.count))
            
            # Remove from word_map
            del self.word_map[root.key]
            
            # Move last element to root and re-heapify
            if len(self.heap) > 1:
                last_node = self.heap.pop()
                self.heap[0] = last_node
                self.word_map[last_node.key] = 0
                self._bubble_down(0)
            else:
                self.heap.pop()
        
        return result
    
    def size(self):
        """Return number of elements in heap"""
        return len(self.heap)


def clean_word(word):
    """
    Clean a word by removing punctuation.
    Preserves original casing for display.
    Returns None if the word is empty after cleaning.
    """
    # Remove punctuation from beginning and end
    cleaned = word.strip('.,!?;:"\'-()[]{}')
    
    # Return None if empty or contains no letters
    if not cleaned or not any(c.isalpha() for c in cleaned):
        return None
    
    return cleaned  # Keep original casing


def read_and_process_file(file_path):
    """
    Read file word by word and process each through the heap.
    Returns the DualKeyHeap with all words processed.
    """
    heap = DualKeyHeap()
    
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line in file:
                # Split line into words
                words = line.split()
                
                for word in words:
                    # Clean the word
                    cleaned_word = clean_word(word)
                    
                    if cleaned_word:
                        # Process word through heap (insert or update)
                        heap.process_word(cleaned_word)
                        
        return heap
    
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        return None
    except Exception as e:
        print(f"Error reading file: {e}")
        return None


def main():
    """
    Main program entry point.
    Prompts user for file path, processes the file, and displays results.
    """
    print("=" * 60)
    print("Word Frequency Counter - Programming Lab 2 Project 3")
    print("=" * 60)
    print()
    
    # Get file path from user
    file_path = input("Enter the path to the text file: ").strip()
    
    if not file_path:
        print("Error: No file path provided.")
        return
    
    print(f"\nProcessing file: {file_path}")
    print()
    
    # Read file and build heap
    heap = read_and_process_file(file_path)
    
    if heap is None:
        return
    
    if heap.size() == 0:
        print("No valid words found in the file.")
        return
    
    # Extract sorted results
    results = heap.extract_sorted()
    
    # Display results
    print("=" * 60)
    print("WORD FREQUENCY RESULTS")
    print("=" * 60)
    print(f"{'Word':<30} {'Frequency':>10}")
    print("-" * 60)
    
    current_letter = None
    for word, count in results:
        first_letter = word[0].upper()
        
        # Print separator when moving to new letter group
        if current_letter != first_letter:
            if current_letter is not None:
                print()
            current_letter = first_letter
        
        print(f"{word:<30} {count:>10}")
    
    print("-" * 60)
    print(f"Total unique words: {len(results)}")
    print("=" * 60)


if __name__ == "__main__":
    main()
