from mss import mss
import cv2
import numpy as np
import keyboard

COLORS = {
    "G": np.array([83, 141, 78]),
    "Y": np.array([181, 159, 59]),
    "B": np.array([58, 58, 60])
}

class WebReader:
    def __init__(self):
        self.x, self.y, self.w, self.h = 1020, 230, 540, 620
        self.tile_width = 100
        self.tile_height = 100
        self.gap = 10
        
    def capture_result(self):
        """Capture the Wordle game board area"""
        with mss() as sct:
            # Define the area to capture (game board)
            monitor = {
                "top": self.y,
                "left": self.x, 
                "width": self.w,
                "height": self.h
            }
            self.screenshot = np.array(sct.grab(monitor))
            self.screenshot = self.screenshot[:, :, :3]  # Remove alpha channel
            cv2.imwrite("screenshot.png", self.screenshot)
            return self.screenshot
            
    def classify_tile(self, avg_rgb, tolerance=85):
        avg = np.array(avg_rgb)
        d = {k: np.linalg.norm(avg - v) for k,v in COLORS.items()}
        min_distance = min(d.values())
        if min_distance > tolerance:
            return 'B'
        return min(d, key=d.get)
    
    def get_latest_completed_row(self):
        """Find the most recent row that has been played"""
        if not hasattr(self, 'screenshot'):
            self.capture_result()
            
        for row in range(5, -1, -1):  # Check from bottom to top
            result = self.read_row_result(row)
            # Check if the row has valid colors (not all black/empty)
            if any(color in 'GY' for color in result):
                return row, result
        return None, None
    
    def get_row_tiles(self, board, row):
        TILE_W = self.tile_width
        TILE_H = self.tile_height

        tiles = []
        for c in range(5):
            tile = board[row*TILE_H:(row+1)*TILE_H + self.gap, c*TILE_W:(c+1)*TILE_W + self.gap]
            tiles.append(tile)
        return tiles
        
    def read_tile_color(self, tile):
        avg_rgb = tile.mean(axis=(0,1))
        return self.classify_tile(avg_rgb)
    
    def read_row_result(self, row_num):
        """Read the complete result for a row (5 tiles)"""
        if not hasattr(self, 'screenshot'):
            self.capture_result()
            
        tiles = self.get_row_tiles(self.screenshot, row_num)
        result = ""
        
        for tile in tiles:
            color = self.read_tile_color(tile)
            result += color
            
        return result
    
if __name__ == '__main__':
    print("Press Enter to capture and analyze Wordle board...")
    keyboard.wait('enter')
    
    reader = WebReader()
    reader.capture_result()
    
    result = reader.read_row_result(0)
    print(f"Row 0 result: {result}")
    
    for i in range(6):
        result = reader.read_row_result(i)
        print(f"Row {i} result: {result}")