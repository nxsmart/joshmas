import os
import sys

# If started with a Python that doesn't have pygame (e.g. VS Code's Run button
# using the system Python), restart using this project's .venv Python instead.
try:
    import pygame
except ModuleNotFoundError:
    venv_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".venv")
    venv_python = os.path.join(venv_dir, "bin", "python")
    if os.path.exists(venv_python) and os.path.realpath(sys.prefix) != os.path.realpath(venv_dir):
        os.execv(venv_python, [venv_python] + sys.argv)
    sys.exit("pygame is not installed. Run: games/.venv/bin/pip install pygame-ce")

# --- 1. GAME DATA & DICTIONARY ---
START_WORD = "HOHO"
TARGET_WORD = "JOSH"

# Base set of words + guaranteed valid paths from HOHO to JOSH
# Path 1 (4 steps): HOHO -> HOHS -> HOSS -> HOSH -> JOSH
# Path 2 (5 steps): HOHO -> HOMO -> HOME -> HOSE -> JOSE -> JOSH
# Path 3 (5 steps): HOHO -> HOMO -> HOME -> HOSE -> HOSH -> JOSH
VALID_WORDS = {
    "HOHO", "HOHS", "HOSS", "HOSH", "JOSH",
    "HOLO", "HOLD", "JOLD", "JOSE", "HOSE", "HOME", "HOMO",
    "HOST", "COST", "CAST", "FAST", "LAST", "LOST", "MOST", "POST",
    "HOPE", "ROPE", "COPE", "POPE", "MOPS", "HOPS", "TOPS", "POPS"
}

# Add every 4-letter word from the Mac's built-in dictionary, if it exists
try:
    with open("/usr/share/dict/words") as f:
        VALID_WORDS.update(w.strip().upper() for w in f
                           if len(w.strip()) == 4 and w.strip().isalpha())
except FileNotFoundError:
    pass

# --- 2. PYGAME SETUP ---
pygame.init()
WIDTH, HEIGHT = 500, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Christmas Word Ladder: HOHO to JOSH")

# Holiday Color Palette
BG_COLOR = (20, 45, 30)       # Deep Evergreen
TILE_EMPTY = (35, 70, 50)     # Dark Pine
TILE_FILLED = (180, 35, 35)   # Christmas Red
TILE_TARGET = (212, 175, 55)  # Gold
TEXT_COLOR = (255, 250, 240)  # Snow White
ERROR_COLOR = (255, 100, 100) # Light Red

FONT_LARGE = pygame.font.SysFont("arial", 36, bold=True)
FONT_MED = pygame.font.SysFont("arial", 22, bold=True)
FONT_SMALL = pygame.font.SysFont("arial", 18)

# --- 3. HELPER FUNCTIONS ---
def is_one_letter_diff(w1, w2):
    return len(w1) == len(w2) and sum(a != b for a, b in zip(w1, w2)) == 1

def draw_word_row(word, y_pos, box_color, outline=False):
    box_size = 65
    spacing = 12
    total_width = (box_size * 4) + (spacing * 3)
    start_x = (WIDTH - total_width) // 2

    for i in range(4):
        rect = pygame.Rect(start_x + i * (box_size + spacing), y_pos, box_size, box_size)
        pygame.draw.rect(screen, box_color, rect, border_radius=8)
        if outline:
            pygame.draw.rect(screen, TEXT_COLOR, rect, width=2, border_radius=8)
        
        if i < len(word):
            letter_surf = FONT_LARGE.render(word[i], True, TEXT_COLOR)
            letter_rect = letter_surf.get_rect(center=rect.center)
            screen.blit(letter_surf, letter_rect)

# --- 4. MAIN GAME LOOP ---
def main():
    history = [START_WORD]
    current_guess = ""
    message = "Change 1 letter at a time to reach JOSH!"
    msg_color = TEXT_COLOR
    won = False
    clock = pygame.time.Clock()

    while True:
        screen.fill(BG_COLOR)

        # Header
        for i, line in enumerate(["Warm up your brain first", "so that you can escape..."]):
            title = FONT_MED.render(line, True, TILE_TARGET)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, 22 + i * 26)))

        # Feedback Message
        msg_surf = FONT_SMALL.render(message, True, msg_color)
        screen.blit(msg_surf, msg_surf.get_rect(center=(WIDTH // 2, 75)))

        # Draw Word History (show last 5 words if list gets long)
        visible_history = history[-5:]
        y_offset = 115
        for word in visible_history:
            color = TILE_TARGET if word == TARGET_WORD else TILE_FILLED
            draw_word_row(word, y_offset, color)
            y_offset += 80

        # Draw Active Input Row (if not won yet)
        if not won:
            draw_word_row(current_guess, y_offset, TILE_EMPTY, outline=True)
            y_offset += 95
            
            # Draw Target Reminder at Bottom
            target_label = FONT_SMALL.render("GOAL:", True, TILE_TARGET)
            screen.blit(target_label, target_label.get_rect(center=(WIDTH // 2, HEIGHT - 105)))
            draw_word_row(TARGET_WORD, HEIGHT - 85, TILE_TARGET)
        else:
            win_msg = FONT_MED.render(f"Solved in {len(history) - 1} steps! Press R to replay.", True, TILE_TARGET)
            screen.blit(win_msg, win_msg.get_rect(center=(WIDTH // 2, y_offset + 30)))

        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if won:
                    if event.key == pygame.K_r:
                        history = [START_WORD]
                        current_guess = ""
                        message = "Change 1 letter at a time to reach JOSH!"
                        msg_color = TEXT_COLOR
                        won = False
                    continue

                if event.key == pygame.K_BACKSPACE:
                    current_guess = current_guess[:-1]
                
                elif event.key == pygame.K_RETURN:
                    if len(current_guess) != 4:
                        message = "Word must be 4 letters!"
                        msg_color = ERROR_COLOR
                    elif current_guess not in VALID_WORDS:
                        message = f"'{current_guess}' is not in the word list!"
                        msg_color = ERROR_COLOR
                    elif not is_one_letter_diff(history[-1], current_guess):
                        message = "Must change exactly ONE letter!"
                        msg_color = ERROR_COLOR
                    else:
                        history.append(current_guess)
                        current_guess = ""
                        if history[-1] == TARGET_WORD:
                            won = True
                            message = "YOU DID IT! MERRY CHRISTMAS!"
                            msg_color = TILE_TARGET
                        else:
                            message = "Nice! Keep going..."
                            msg_color = TEXT_COLOR

                elif event.unicode.isalpha() and len(current_guess) < 4:
                    current_guess += event.unicode.upper()

        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()
