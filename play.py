import random
import cv2
import numpy as np
import pyautogui
from mss import mss

with open("wordle.txt", "r") as f:
    WORD_LIST = f.read().splitlines()
f.close()

def get_overlap(list1, list2):
    return [value for value in list1 if value in list2]

class Wordle:
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.word_list = [list(word) for word in WORD_LIST.copy()]
        
        self.green = [None] * 5 # correct and in the right place
        self.yellow_required = {} # correct but in the wrong place
        self.yellow_positions = {} # invalid positions
        self.gray = set() # incorrect
        
        self.guesses = []
        self.guess = random.choice(self.word_list)
        self.result = ""
    
    def process_result(self):
        for i, (g, r) in enumerate(zip(self.guess, self.result)):
            if r == 'G':
                self.green[i] = g

            elif r == 'Y':
                self.yellow_required[g] = self.yellow_required.get(g, 0) + 1
                self.yellow_positions.setdefault(g, set()).add(i)

            elif r == 'B':
                self.gray.add(g)
                
    def get_guess(self):
        # Filter out words that contain gray letters
        self.word_list = [word for word in self.word_list if len(get_overlap(word, self.gray)) == 0]
        
        # Filter words that match green letters in correct positions
        for i, letter in enumerate(self.green):
            if letter is not None:
                self.word_list = [word for word in self.word_list if word[i] == letter]
        
        # Filter words that contain yellow letters but not in invalid positions
        for letter, required_count in self.yellow_required.items():
            # Word must contain the letter at least the required number of times
            self.word_list = [word for word in self.word_list if word.count(letter) >= required_count]
            
            # Word must not contain the letter in invalid positions
            if letter in self.yellow_positions:
                for invalid_pos in self.yellow_positions[letter]:
                    self.word_list = [word for word in self.word_list if word[invalid_pos] != letter]
        
        # Return a random word from filtered list
        if self.word_list:
            self.guess = random.choice(self.word_list)
            return ''.join(self.guess)
        else:
            return None
    
    def play_game(self):
        """Main game loop to play Wordle"""
        print("Welcome to Wordle Bot!")
        print("Enter results using G (green), Y (yellow), B (black/gray)")
        print("Example: if the guess was 'CRANE' and results were C=correct, R=wrong place, A=not in word, N=wrong place, E=correct")
        print("You would enter: GYB YG")
        print()
        
        for attempt in range(1, 7):  # 6 attempts in Wordle
            print(f"Attempt {attempt}/6")
            print(f"Remaining possible words: {len(self.word_list)}")
            
            guess = self.get_guess()
            if not guess:
                print("No more possible words!")
                break
                
            print(f"Bot's guess: {guess.upper()}")
            
            # Get result from user
            while True:
                result_input = input("Enter result (G/Y/B for each letter, no spaces): ").strip().upper()
                if len(result_input) == 5 and all(c in 'GYB' for c in result_input):
                    break
                print("Invalid input! Please enter 5 characters using only G, Y, B")
            
            self.result = result_input
            self.guesses.append((guess, result_input))
            self.process_result()
            
            # Check if won
            if self.result == 'GGGGG':
                print(f"🎉 Congratulations! The bot won in {attempt} attempts!")
                print(f"The word was: {guess.upper()}")
                return True
                
            print(f"Result: {result_input}")
            print()
        
        print("Game over! The bot couldn't guess the word in 6 attempts.")
        return False
    
    def get_word_list_size(self):
        """Return the current size of possible words"""
        return len(self.word_list)

if __name__ == "__main__":
    # Create and play the game
    game = Wordle()
    game.play_game() 
            
