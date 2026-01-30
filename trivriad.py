import arcade
import random
import json
import os

SCREEN_WIDTH = 600
SCREEN_HEIGHT = 700
SCREEN_TITLE = "Три в ряд"

GRID_SIZE = 8
CELL_SIZE = 60
GRID_X_OFFSET = 90
GRID_Y_OFFSET = 100

COLORS = [
    (arcade.color.RED, "circle"),
    (arcade.color.BLUE, "square"),
    (arcade.color.GREEN, "triangle"),
    (arcade.color.YELLOW, "diamond"),
    (arcade.color.PURPLE, "hexagon"),
    (arcade.color.ORANGE, "star")
]


class Gem:
    def __init__(self, row, col, color_shape):
        self.row = row
        self.col = col
        self.color, self.shape = color_shape
        self.x = GRID_X_OFFSET + col * CELL_SIZE + CELL_SIZE // 2
        self.y = GRID_Y_OFFSET + row * CELL_SIZE + CELL_SIZE // 2
        self.target_y = self.y
        self.falling = False

    def draw(self):
        size = CELL_SIZE // 2 - 5

        if self.shape == "circle":
            arcade.draw_circle_filled(self.x, self.y, size, self.color)
            arcade.draw_circle_outline(self.x, self.y, size, arcade.color.WHITE, 2)

        elif self.shape == "square":
            arcade.draw_lrbt_rectangle_filled(
                self.x - size, self.x + size, self.y - size, self.y + size,
                self.color
            )
            arcade.draw_lrbt_rectangle_outline(
                self.x - size, self.x + size, self.y - size, self.y + size,
                arcade.color.WHITE, 2
            )

        elif self.shape == "triangle":
            points = [
                (self.x, self.y + size),
                (self.x - size, self.y - size),
                (self.x + size, self.y - size)
            ]
            arcade.draw_polygon_filled(points, self.color)
            arcade.draw_polygon_outline(points, arcade.color.WHITE, 2)

        elif self.shape == "diamond":
            points = [
                (self.x, self.y + size),
                (self.x - size, self.y),
                (self.x, self.y - size),
                (self.x + size, self.y)
            ]
            arcade.draw_polygon_filled(points, self.color)
            arcade.draw_polygon_outline(points, arcade.color.WHITE, 2)

        elif self.shape == "hexagon":
            import math
            points = []
            for i in range(6):
                angle = math.radians(60 * i)
                px = self.x + size * math.cos(angle)
                py = self.y + size * math.sin(angle)
                points.append((px, py))
            arcade.draw_polygon_filled(points, self.color)
            arcade.draw_polygon_outline(points, arcade.color.WHITE, 2)

        elif self.shape == "star":
            import math
            points = []
            for i in range(10):
                angle = math.radians(36 * i - 90)
                r = size if i % 2 == 0 else size * 0.4
                px = self.x + r * math.cos(angle)
                py = self.y + r * math.sin(angle)
                points.append((px, py))
            arcade.draw_polygon_filled(points, self.color)
            arcade.draw_polygon_outline(points, arcade.color.WHITE, 2)

    def update(self):
        if self.falling:
            if self.y > self.target_y:
                self.y -= 10
                if self.y <= self.target_y:
                    self.y = self.target_y
                    self.falling = False


class Game(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.DARK_BLUE_GRAY)

        self.grid = []
        self.selected_gem = None
        self.score = 0
        self.best_score = self.load_best_score()
        self.animating = False
        self.shuffling = False
        self.shuffle_timer = 0
        self.game_state = "MENU"

        self.play_button = None
        self.exit_button = None
        self.menu_button = None

        self.setup_menu()

    def load_best_score(self):
        try:
            if os.path.exists('best_score.json'):
                with open('best_score.json', 'r') as f:
                    data = json.load(f)
                    return data.get('best_score', 0)

        except:
            pass
        return 0

    def save_best_score(self):
        try:
            with open('best_score.json', 'w') as f:
                json.dump({'best_score': self.best_score}, f)
        except:
            pass

    def setup_menu(self):
        center_x = SCREEN_WIDTH // 2
        self.play_button = {
            'x': center_x - 100,
            'y': SCREEN_HEIGHT // 2,
            'width': 200,
            'height': 60,
            'text': 'ИГРАТЬ'
        }
        self.exit_button = {
            'x': center_x - 100,
            'y': SCREEN_HEIGHT // 2 - 100,
            'width': 200,
            'height': 60,
            'text': 'ВЫХОД'
        }
        self.menu_button = {
            'x': SCREEN_WIDTH - 120,
            'y': SCREEN_HEIGHT - 50,
            'width': 100,
            'height': 40,
            'text': 'МЕНЮ'
        }

    def setup(self):
        self.grid = []
        for _ in range(GRID_SIZE):
            self.grid.append([None] * GRID_SIZE)

        self.score = 0
        self.selected_gem = None
        self.animating = False
        self.shuffling = False
        self.shuffle_timer = 0

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                valid_colors = COLORS.copy()

                if col >= 2:
                    if (self.grid[row][col - 1] and self.grid[row][col - 2] and
                            self.grid[row][col - 1].shape == self.grid[row][col - 2].shape):
                        color_to_remove = None
                        for cs in valid_colors:
                            if cs[1] == self.grid[row][col - 1].shape:
                                color_to_remove = cs
                                break
                        if color_to_remove:
                            valid_colors.remove(color_to_remove)

                if row >= 2:
                    if (self.grid[row - 1][col] and self.grid[row - 2][col] and
                            self.grid[row - 1][col].shape == self.grid[row - 2][col].shape):
                        color_to_remove = None
                        for cs in valid_colors:
                            if cs[1] == self.grid[row - 1][col].shape:
                                color_to_remove = cs
                                break
                        if color_to_remove:
                            valid_colors.remove(color_to_remove)

                if not valid_colors:
                    valid_colors = COLORS.copy()

                color_shape = random.choice(valid_colors)
                self.grid[row][col] = Gem(row, col, color_shape)

    def on_draw(self):
        self.clear()

        if self.game_state == "MENU":
            self.draw_menu()
        else:
            self.draw_game()

    def draw_menu(self):
        arcade.draw_text("ТРИ В РЯД", SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100,
                         arcade.color.WHITE, 50, anchor_x="center", bold=True)

        arcade.draw_text(f"Лучший результат: {self.best_score}",
                         SCREEN_WIDTH // 2, SCREEN_HEIGHT - 160,
                         arcade.color.GOLD, 24, anchor_x="center", bold=True)

        btn = self.play_button
        arcade.draw_lrbt_rectangle_filled(
            btn['x'], btn['x'] + btn['width'],
            btn['y'], btn['y'] + btn['height'],
            arcade.color.GREEN
        )
        arcade.draw_lrbt_rectangle_outline(
            btn['x'], btn['x'] + btn['width'],
            btn['y'], btn['y'] + btn['height'],
            arcade.color.WHITE, 3
        )
        arcade.draw_text(btn['text'], btn['x'] + btn['width'] // 2,
                         btn['y'] + btn['height'] // 2 - 10,
                         arcade.color.WHITE, 24, anchor_x="center", bold=True)

        btn = self.exit_button
        arcade.draw_lrbt_rectangle_filled(
            btn['x'], btn['x'] + btn['width'],
            btn['y'], btn['y'] + btn['height'],
            arcade.color.RED
        )
        arcade.draw_lrbt_rectangle_outline(
            btn['x'], btn['x'] + btn['width'],
            btn['y'], btn['y'] + btn['height'],
            arcade.color.WHITE, 3
        )
        arcade.draw_text(btn['text'], btn['x'] + btn['width'] // 2,
                         btn['y'] + btn['height'] // 2 - 10,
                         arcade.color.WHITE, 24, anchor_x="center", bold=True)

    def draw_game(self):

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = GRID_X_OFFSET + col * CELL_SIZE
                y = GRID_Y_OFFSET + row * CELL_SIZE
                arcade.draw_lrbt_rectangle_outline(
                    x,
                    x + CELL_SIZE,
                    y,
                    y + CELL_SIZE,
                    arcade.color.WHITE,
                    2
                )

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col]:
                    self.grid[row][col].draw()

        if self.selected_gem:
            row, col = self.selected_gem
            x = GRID_X_OFFSET + col * CELL_SIZE + CELL_SIZE // 2
            y = GRID_Y_OFFSET + row * CELL_SIZE + CELL_SIZE // 2
            arcade.draw_circle_outline(x, y, CELL_SIZE // 2, arcade.color.YELLOW, 3)

        arcade.draw_text(f"Счёт: {self.score}", 10, SCREEN_HEIGHT - 30,
                         arcade.color.WHITE, 20, bold=True)

        arcade.draw_text(f"Рекорд: {self.best_score}", 10, SCREEN_HEIGHT - 60,
                         arcade.color.GOLD, 16, bold=True)

        btn = self.menu_button
        arcade.draw_lrbt_rectangle_filled(
            btn['x'], btn['x'] + btn['width'],
            btn['y'], btn['y'] + btn['height'],
            arcade.color.ORANGE
        )
        arcade.draw_lrbt_rectangle_outline(
            btn['x'], btn['x'] + btn['width'],
            btn['y'], btn['y'] + btn['height'],
            arcade.color.WHITE, 2
        )
        arcade.draw_text(btn['text'], btn['x'] + btn['width'] // 2,
                         btn['y'] + btn['height'] // 2 - 8,
                         arcade.color.WHITE, 16, anchor_x="center", bold=True)

        if self.shuffling:
            arcade.draw_text("Нет ходов! Перемешиваю...",
                             SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2,
                             arcade.color.YELLOW, 20, bold=True)

    def on_update(self, delta_time):
        if self.game_state != "GAME":
            return

        if self.shuffle_timer > 0:
            self.shuffle_timer -= delta_time
            if self.shuffle_timer <= 0:
                self.shuffling = False

        if self.animating:
            any_falling = False
            for row in range(GRID_SIZE):
                for col in range(GRID_SIZE):
                    if self.grid[row][col] and self.grid[row][col].falling:
                        self.grid[row][col].update()
                        any_falling = True

            if not any_falling:
                self.animating = False
                if self.find_matches():
                    self.remove_matches()
                else:
                    if not self.check_possible_moves():
                        self.shuffling = True
                        self.shuffle_timer = 1.5
                        self.shuffle_board()
                        attempts = 0
                        while not self.check_possible_moves() and attempts < 10:
                            self.shuffle_board()
                            attempts += 1

    def on_mouse_press(self, x, y, button, modifiers):
        if self.game_state == "MENU":
            self.handle_menu_click(x, y)
        else:
            self.handle_game_click(x, y)

    def handle_menu_click(self, x, y):
        btn = self.play_button
        if (btn['x'] <= x <= btn['x'] + btn['width'] and
                btn['y'] <= y <= btn['y'] + btn['height']):
            self.game_state = "GAME"
            self.setup()

        btn = self.exit_button
        if (btn['x'] <= x <= btn['x'] + btn['width'] and
                btn['y'] <= y <= btn['y'] + btn['height']):
            arcade.close_window()

    def handle_game_click(self, x, y):
        btn = self.menu_button
        if (btn['x'] <= x <= btn['x'] + btn['width'] and
                btn['y'] <= y <= btn['y'] + btn['height']):
            self.game_state = "MENU"
            return

        if self.animating:
            return

        col = int((x - GRID_X_OFFSET) // CELL_SIZE)
        row = int((y - GRID_Y_OFFSET) // CELL_SIZE)

        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            if self.selected_gem is None:
                self.selected_gem = (row, col)
            else:
                prev_row, prev_col = self.selected_gem

                if self.are_adjacent(prev_row, prev_col, row, col):
                    self.swap_gems(prev_row, prev_col, row, col)

                    if self.find_matches():
                        self.remove_matches()
                    else:
                        self.swap_gems(prev_row, prev_col, row, col)

                self.selected_gem = None

    def are_adjacent(self, row1, col1, row2, col2):
        return (abs(row1 - row2) == 1 and col1 == col2) or \
            (abs(col1 - col2) == 1 and row1 == row2)

    def swap_gems(self, row1, col1, row2, col2):
        self.grid[row1][col1], self.grid[row2][col2] = \
            self.grid[row2][col2], self.grid[row1][col1]

        if self.grid[row1][col1]:
            self.grid[row1][col1].row = row1
            self.grid[row1][col1].col = col1
            self.grid[row1][col1].x = GRID_X_OFFSET + col1 * CELL_SIZE + CELL_SIZE // 2
            self.grid[row1][col1].y = GRID_Y_OFFSET + row1 * CELL_SIZE + CELL_SIZE // 2
            self.grid[row1][col1].target_y = self.grid[row1][col1].y

        if self.grid[row2][col2]:
            self.grid[row2][col2].row = row2
            self.grid[row2][col2].col = col2
            self.grid[row2][col2].x = GRID_X_OFFSET + col2 * CELL_SIZE + CELL_SIZE // 2
            self.grid[row2][col2].y = GRID_Y_OFFSET + row2 * CELL_SIZE + CELL_SIZE // 2
            self.grid[row2][col2].target_y = self.grid[row2][col2].y

    def find_matches(self):
        matches = set()

        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE - 2):
                if self.grid[row][col] and self.grid[row][col + 1] and self.grid[row][col + 2]:
                    if (self.grid[row][col].shape == self.grid[row][col + 1].shape ==
                            self.grid[row][col + 2].shape):
                        matches.add((row, col))
                        matches.add((row, col + 1))
                        matches.add((row, col + 2))

        for col in range(GRID_SIZE):
            for row in range(GRID_SIZE - 2):
                if self.grid[row][col] and self.grid[row + 1][col] and self.grid[row + 2][col]:
                    if (self.grid[row][col].shape == self.grid[row + 1][col].shape ==
                            self.grid[row + 2][col].shape):
                        matches.add((row, col))
                        matches.add((row + 1, col))
                        matches.add((row + 2, col))

        self.matches = matches
        return len(matches) > 0

    def remove_matches(self):
        for row, col in self.matches:
            self.grid[row][col] = None
            self.score += 10

        if self.score > self.best_score:
            self.best_score = self.score
            self.save_best_score()

        self.drop_gems()

    def drop_gems(self):
        for col in range(GRID_SIZE):
            empty_row = 0
            for row in range(GRID_SIZE):
                if self.grid[row][col] is not None:
                    if row != empty_row:
                        self.grid[empty_row][col] = self.grid[row][col]
                        self.grid[row][col] = None

                        self.grid[empty_row][col].row = empty_row
                        self.grid[empty_row][col].target_y = GRID_Y_OFFSET + empty_row * CELL_SIZE + CELL_SIZE // 2
                        self.grid[empty_row][col].falling = True

                    empty_row += 1

        for col in range(GRID_SIZE):
            for row in range(GRID_SIZE):
                if self.grid[row][col] is None:
                    color_shape = random.choice(COLORS)
                    self.grid[row][col] = Gem(row, col, color_shape)
                    self.grid[row][col].y = SCREEN_HEIGHT
                    self.grid[row][col].target_y = GRID_Y_OFFSET + row * CELL_SIZE + CELL_SIZE // 2
                    self.grid[row][col].falling = True

        self.animating = True

    def check_possible_moves(self):
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if col < GRID_SIZE - 1:
                    self.swap_gems(row, col, row, col + 1)
                    if self.find_matches():
                        self.swap_gems(row, col, row, col + 1)
                        return True
                    self.swap_gems(row, col, row, col + 1)

                if row < GRID_SIZE - 1:
                    self.swap_gems(row, col, row + 1, col)
                    if self.find_matches():
                        self.swap_gems(row, col, row + 1, col)
                        return True
                    self.swap_gems(row, col, row + 1, col)

        return False

    def shuffle_board(self):
        all_gems = []
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col]:
                    all_gems.append((self.grid[row][col].color, self.grid[row][col].shape))

        random.shuffle(all_gems)

        idx = 0
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                if self.grid[row][col]:
                    color, shape = all_gems[idx]
                    self.grid[row][col].color = color
                    self.grid[row][col].shape = shape
                    idx += 1


def main():
    game = Game()
    arcade.run()


if __name__ == "__main__":
    main()