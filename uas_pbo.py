import pygame
import random
import time

pygame.init()

WIDTH, HEIGHT = 800, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Typing Rush - OOP Edition")

FONT_TITLE = pygame.font.Font(None, 80)
FONT_BIG = pygame.font.Font(None, 64)
FONT = pygame.font.Font(None, 40)
FONT_SMALL = pygame.font.Font(None, 28)

BG_DARK = (15, 15, 25)
ACCENT = (100, 200, 255)
ACCENT_GLOW = (150, 220, 255)
SUCCESS = (80, 255, 150)
DANGER = (255, 80, 100)
WHITE = (255, 255, 255)
GRAY = (150, 150, 160)

# ENCAPSULATION - Private attributes dengan getter
class GameObject:
    def __init__(self, x, y):
        self.__x = x
        self.__y = y
    
    def get_position(self):
        return (self.__x, self.__y)

# INHERITANCE - Word mewarisi GameObject
class Word(GameObject):
    def __init__(self, difficulty_mode="normal"):
        super().__init__(WIDTH // 2, HEIGHT // 3)
        words = {
            "easy": ["cat", "dog", "sun", "moon", "star", "tree", "bird", "fish", "car", "book"],
            "normal": ["function", "python", "typing", "keyboard", "coding", "object", "class"],
            "hard": ["encapsulation", "inheritance", "polymorphism", "abstraction", "authentication"]
        }
        self.__text = random.choice(words.get(difficulty_mode, words["normal"]))
        self.__scale = 0
    
    def get_text(self):
        return self.__text
    
    def update(self):
        self.__scale += (1 - self.__scale) * 0.1
    
    def draw(self, win):
        if self.__scale < 0.1:
            return
        font = pygame.font.Font(None, int(64 * self.__scale))
        pos = self.get_position()
        text = font.render(self.__text, True, WHITE)
        rect = text.get_rect(center=pos)
        win.blit(text, rect)

# POLYMORPHISM - Override method calculate_time di subclass
class DifficultyLevel:
    def __init__(self, name, max_time, time_reduction):
        self._name = name
        self._max_time = max_time
        self._time_reduction = time_reduction
    
    def get_name(self):
        return self._name
    
    def calculate_time(self, difficulty_level):
        return max(3, self._max_time - (difficulty_level * self._time_reduction))

class EasyDifficulty(DifficultyLevel):
    def __init__(self):
        super().__init__("Easy", 12, 0.2)
    
    def calculate_time(self, difficulty_level):
        return max(5, self._max_time - (difficulty_level * self._time_reduction))

class HardDifficulty(DifficultyLevel):
    def __init__(self):
        super().__init__("Hard", 8, 0.4)
    
    def calculate_time(self, difficulty_level):
        return max(2, self._max_time - (difficulty_level * self._time_reduction))

# ENCAPSULATION - Private methods dan attributes
class Timer:
    def __init__(self, difficulty_system):
        self.__max_time = 10
        self.__time_left = self.__max_time
        self.__last_update = time.time()
        self.__difficulty_system = difficulty_system
    
    def get_time_left(self):
        return self.__time_left
    
    def update(self):
        now = time.time()
        self.__time_left -= (now - self.__last_update)
        self.__last_update = now
    
    def reset(self, difficulty_level):
        self.__max_time = self.__difficulty_system.calculate_time(difficulty_level)
        self.__time_left = self.__max_time
        self.__last_update = time.time()
    
    def get_percentage(self):
        return max(0, self.__time_left / self.__max_time)
    
    def draw(self, win):
        bar_x, bar_y, bar_width, bar_height = 50, HEIGHT - 60, WIDTH - 100, 30
        pygame.draw.rect(win, (25, 25, 40), (bar_x, bar_y, bar_width, bar_height), border_radius=15)
        
        fill_width = int(bar_width * self.get_percentage())
        if fill_width > 0:
            color = SUCCESS if self.get_percentage() > 0.5 else (DANGER if self.get_percentage() < 0.25 else (255, 200, 100))
            pygame.draw.rect(win, color, (bar_x, bar_y, fill_width, bar_height), border_radius=15)
        
        pygame.draw.rect(win, GRAY, (bar_x, bar_y, bar_width, bar_height), 2, border_radius=15)
        text = FONT_SMALL.render(f"{self.__time_left:.1f}s", True, WHITE)
        win.blit(text, text.get_rect(center=(bar_x + bar_width // 2, bar_y + bar_height // 2)))

class GameState:
    def __init__(self, difficulty_mode="normal"):
        self.__score = 0
        self.__lives = 3
        self.__difficulty = 0
        self.__difficulty_mode = difficulty_mode
        self.__highscore = self.__load_highscore()
    
    def get_score(self):
        return self.__score
    
    def get_lives(self):
        return self.__lives
    
    def get_difficulty(self):
        return self.__difficulty
    
    def get_highscore(self):
        return self.__highscore
    
    def add_score(self):
        self.__score += 1
        if self.__score > self.__highscore:
            self.__highscore = self.__score
            self.__save_highscore()
    
    def decrease_lives(self):
        self.__lives -= 1
    
    def increase_difficulty(self):
        self.__difficulty += 1
    
    def is_game_over(self):
        return self.__lives <= 0
    
    def __load_highscore(self):
        filename = f"highscore_{self.__difficulty_mode}.txt"
        try:
            with open(filename, "r") as f:
                return int(f.read())
        except:
            return 0
    
    def __save_highscore(self):
        try:
            with open(f"highscore_{self.__difficulty_mode}.txt", "w") as f:
                f.write(str(self.__highscore))
        except:
            pass

class SoundManager:
    def __init__(self):
        self.__sounds = {}
        for name in ['click', 'typing', 'correct', 'wrong', 'game_over']:
            try:
                self.__sounds[name] = pygame.mixer.Sound(f"{name}.mp3")
            except:
                self.__sounds[name] = None
    
    def play(self, sound_name):
        if self.__sounds.get(sound_name):
            self.__sounds[sound_name].play()

def draw_text(win, text, font, color, x, y, center=True):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(x, y)) if center else surf.get_rect(topleft=(x, y))
    win.blit(surf, rect)

class Game:
    def __init__(self, difficulty_mode="normal"):
        self.__word = Word(difficulty_mode)
        self.__game_state = GameState(difficulty_mode)
        self.__sound_manager = SoundManager()
        self.__input_text = ""
        self.__running = True
        self.__difficulty_mode = difficulty_mode
        
        # POLYMORPHISM - Menggunakan subclass yang berbeda
        if difficulty_mode == "easy":
            self.__difficulty_system = EasyDifficulty()
        elif difficulty_mode == "hard":
            self.__difficulty_system = HardDifficulty()
        else:
            self.__difficulty_system = DifficultyLevel("Normal", 10, 0)
        
        self.__timer = Timer(self.__difficulty_system)
        self.__timer.reset(self.__game_state.get_difficulty())
    
    def __spawn_word(self):
        self.__word = Word(self.__difficulty_mode)
        self.__timer.reset(self.__game_state.get_difficulty())
    
    def __check_input(self):
        if self.__input_text == self.__word.get_text():
            self.__sound_manager.play('correct')
            self.__game_state.add_score()
            self.__game_state.increase_difficulty()
            self.__spawn_word()
        else:
            self.__sound_manager.play('wrong')
            self.__game_state.decrease_lives()
        self.__input_text = ""
    
    def handle_keydown(self, event):
        if not self.__running and event.key == pygame.K_RETURN:
            return "restart"
        if self.__running:
            if event.key == pygame.K_RETURN:
                self.__check_input()
            elif event.key == pygame.K_BACKSPACE:
                self.__sound_manager.play('typing')
                self.__input_text = self.__input_text[:-1]
            elif event.unicode.isprintable():
                self.__sound_manager.play('typing')
                self.__input_text += event.unicode
        return None
    
    def update(self):
        self.__word.update()
        self.__timer.update()
        
        if self.__timer.get_time_left() <= 0:
            self.__sound_manager.play('wrong')  # Suara wrong saat timeout
            self.__game_state.decrease_lives()
            self.__input_text = ""
            self.__spawn_word()
        
        if self.__game_state.is_game_over():
            self.__sound_manager.play('game_over')  # Suara game over
            self.__running = False
    
    def draw(self):
        WIN.fill(BG_DARK)
        self.__word.draw(WIN)
        self.__timer.draw(WIN)
        
        # UI Panel
        pygame.draw.rect(WIN, (25, 25, 40), (20, 20, 220, 110), border_radius=10)
        pygame.draw.rect(WIN, ACCENT, (20, 20, 220, 110), 2, border_radius=10)
        draw_text(WIN, f"Score: {self.__game_state.get_score()}", FONT, WHITE, 30, 35, False)
        draw_text(WIN, f"Lives: {self.__game_state.get_lives()}", FONT, DANGER, 30, 70, False)
        draw_text(WIN, f"Mode: {self.__difficulty_system.get_name()}", FONT_SMALL, ACCENT_GLOW, 30, 100, False)
        draw_text(WIN, f"Best: {self.__game_state.get_highscore()}", FONT_SMALL, ACCENT, WIDTH - 100, 30, False)
        
        # Input Box
        input_rect = pygame.Rect(WIDTH // 2 - 200, HEIGHT // 2 + 80, 400, 60)
        pygame.draw.rect(WIN, (30, 30, 50), input_rect, border_radius=10)
        pygame.draw.rect(WIN, ACCENT, input_rect, 3, border_radius=10)
        
        if self.__input_text:
            color = SUCCESS if self.__word.get_text().startswith(self.__input_text) else DANGER
            draw_text(WIN, self.__input_text, FONT, color, WIDTH // 2, HEIGHT // 2 + 110)
        else:
            draw_text(WIN, "Type here...", FONT_SMALL, GRAY, WIDTH // 2, HEIGHT // 2 + 110)
    
    def draw_game_over(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        WIN.blit(overlay, (0, 0))
        
        pygame.draw.rect(WIN, (40, 20, 20), (WIDTH // 2 - 250, HEIGHT // 2 - 175, 500, 350), border_radius=15)
        pygame.draw.rect(WIN, DANGER, (WIDTH // 2 - 250, HEIGHT // 2 - 175, 500, 350), 3, border_radius=15)
        
        draw_text(WIN, "GAME OVER", FONT_TITLE, DANGER, WIDTH // 2, HEIGHT // 2 - 80)
        draw_text(WIN, f"Score: {self.__game_state.get_score()}", FONT_BIG, WHITE, WIDTH // 2, HEIGHT // 2)
        
        if self.__game_state.get_score() == self.__game_state.get_highscore() and self.__game_state.get_score() > 0:
            draw_text(WIN, "NEW RECORD!", FONT, SUCCESS, WIDTH // 2, HEIGHT // 2 + 60)
        else:
            draw_text(WIN, f"Best: {self.__game_state.get_highscore()}", FONT, GRAY, WIDTH // 2, HEIGHT // 2 + 60)
        
        draw_text(WIN, "PRESS ENTER", FONT_SMALL, WHITE, WIDTH // 2, HEIGHT // 2 + 125)
    
    def run(self):
        clock = pygame.time.Clock()
        while True:
            clock.tick(60)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    result = self.handle_keydown(event)
                    if result == "restart":
                        return "restart"
            
            if self.__running:
                self.update()
            self.draw()
            if not self.__running:
                self.draw_game_over()
            pygame.display.update()

def load_highscore(mode):
    try:
        with open(f"highscore_{mode}.txt", "r") as f:
            return int(f.read())
    except:
        return 0

def main_menu():
    sound_manager = SoundManager()
    
    while True:
        WIN.fill(BG_DARK)
        draw_text(WIN, "TYPING RUSH", FONT_TITLE, ACCENT_GLOW, WIDTH // 2, 150)
        mouse_pos = pygame.mouse.get_pos()
        
        buttons = [
            (WIDTH // 2 - 250, "EASY", "easy", SUCCESS),
            (WIDTH // 2 - 75, "NORMAL", "normal", ACCENT),
            (WIDTH // 2 + 100, "HARD", "hard", DANGER)
        ]
        
        button_rects = []
        for x, text, mode, color in buttons:
            rect = pygame.Rect(x, HEIGHT // 2 - 30, 150, 60)
            button_rects.append((rect, mode))
            thickness = 3 if rect.collidepoint(mouse_pos) else 2
            text_color = WHITE if rect.collidepoint(mouse_pos) else color
            pygame.draw.rect(WIN, color, rect, thickness, border_radius=15)
            draw_text(WIN, text, FONT, text_color, rect.centerx, rect.centery)
        
        quit_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 50, 200, 60)
        pygame.draw.rect(WIN, DANGER, quit_rect, 3 if quit_rect.collidepoint(mouse_pos) else 2, border_radius=15)
        draw_text(WIN, "QUIT", FONT_BIG, WHITE if quit_rect.collidepoint(mouse_pos) else DANGER, WIDTH // 2, HEIGHT // 2 + 80)
        
        # Tampilan Highscore
        draw_text(WIN, "Highscores:", FONT_SMALL, GRAY, WIDTH // 2, HEIGHT - 100)
        easy_hs = load_highscore("easy")
        normal_hs = load_highscore("normal")
        hard_hs = load_highscore("hard")
        draw_text(WIN, f"Easy: {easy_hs}  |  Normal: {normal_hs}  |  Hard: {hard_hs}", 
                 FONT_SMALL, ACCENT, WIDTH // 2, HEIGHT - 70)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.MOUSEBUTTONDOWN:
                for rect, mode in button_rects:
                    if rect.collidepoint(mouse_pos):
                        sound_manager.play('click')
                        if Game(mode).run() == "quit":
                            return
                if quit_rect.collidepoint(mouse_pos):
                    pygame.quit()
                    exit()
        
        pygame.display.update()
        pygame.time.Clock().tick(60)

main_menu()
pygame.quit()