
import pygame
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Create the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Angry Kitty")

# Player class
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load("assets/images/cat/idle.png").convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50)
        self.change_x = 0
        self.change_y = 0
        self.level = None
        self.health = 3
        self.invincible = False
        self.last_hit_time = 0

    def update(self):
        # Check if invincibility has worn off
        if self.invincible:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_hit_time > 1000: # 1000 milliseconds = 1 second
                self.invincible = False

        self.calc_grav()
        self.rect.x += self.change_x

        self.rect.y += self.change_y

    def calc_grav(self):
        if self.change_y == 0:
            self.change_y = 1
        else:
            self.change_y += .35

        if self.rect.y >= SCREEN_HEIGHT - self.rect.height and self.change_y >= 0:
            self.change_y = 0
            self.rect.y = SCREEN_HEIGHT - self.rect.height

    def jump(self):
        self.rect.y += 2
        self.rect.y -= 2

        if self.rect.y >= SCREEN_HEIGHT - self.rect.height:
            self.change_y = -10

    def go_left(self):
        self.change_x = -6

    def go_right(self):
        self.change_x = 6

    def stop(self):
        self.change_x = 0

class Collectible(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        sprite_sheet = pygame.image.load("assets/images/items.png").convert_alpha()
        self.image = pygame.Surface([16, 16]).convert_alpha()
        self.image.blit(sprite_sheet, (0, 0), (0, 16, 16, 16))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface([20, 20])
        self.image.fill(BLACK)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.change_x = 2

    def update(self):
        self.rect.x += self.change_x
        if self.rect.right > SCREEN_WIDTH or self.rect.left < 0:
            self.change_x *= -1

# Main game loop
def main():
    game_over = False
    win = False

    player = Player()
    all_sprites = pygame.sprite.Group()
    all_sprites.add(player)

    collectible_list = pygame.sprite.Group()
    for i in range(10):
        collectible = Collectible(i * 70 + 50, 400)
        collectible_list.add(collectible)
        all_sprites.add(collectible)

    enemy_list = pygame.sprite.Group()
    for i in range(3):
        enemy = Enemy(i * 200 + 100, 200)
        enemy_list.add(enemy)
        all_sprites.add(enemy)

    score = 0
    font = pygame.font.Font(None, 36)

    start_time = pygame.time.get_ticks()
    game_duration = 60  # 60 seconds

    running = True
    clock = pygame.time.Clock()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    player.go_left()
                if event.key == pygame.K_RIGHT:
                    player.go_right()
                if event.key == pygame.K_UP:
                    player.jump()

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT and player.change_x < 0:
                    player.stop()
                if event.key == pygame.K_RIGHT and player.change_x > 0:
                    player.stop()

        all_sprites.update()

        # See if the player block has collided with anything.
        collectibles_hit_list = pygame.sprite.spritecollide(player, collectible_list, True)

        # Check the list of collisions.
        for collectible in collectibles_hit_list:
            score += 1
            print(f"Score: {score}")
            if score >= 10:
                win = True
                running = False

        # See if the player block has collided with anything.
        enemies_hit_list = pygame.sprite.spritecollide(player, enemy_list, False)

        # Check the list of collisions.

        # remove enemies from all_sprites and enemy_list when they are hit by the player
        for enemy in enemies_hit_list:
            if not player.invincible:
                player.health -= 1
                player.invincible = True
                player.last_hit_time = pygame.time.get_ticks()
                print(f"Health: {player.health}")
                if player.health <= 0:
                    game_over = True
                    running = False

        # Drawing code here
        screen.fill(WHITE)
        all_sprites.draw(screen)

        # Draw the score
        score_text = font.render(f"Score: {score}", True, BLACK)
        screen.blit(score_text, (10, 10))

        # Calculate remaining time
        seconds = (pygame.time.get_ticks() - start_time) / 1000
        countdown = game_duration - seconds
        if countdown <= 0:
            game_over = True
            running = False

        # Draw the health
        health_text = font.render(f"Health: {player.health}", True, BLACK)
        screen.blit(health_text, (10, 40))

        # Draw the timer
        timer_text = font.render(f"Time: {int(countdown)}", True, BLACK)
        screen.blit(timer_text, (10, 70))

        # Update the display
        pygame.display.flip()

        clock.tick(60)

    return win

def show_end_screen(screen, message):
    font = pygame.font.Font(None, 74)
    text = font.render(message, True, BLACK)
    text_rect = text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2))
    screen.fill(WHITE)
    screen.blit(text, text_rect)
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                waiting = False
            if event.type == pygame.KEYUP:
                waiting = False

if __name__ == "__main__":
    win = main()
    if win:
        show_end_screen(screen, "You Win!")
    else:
        show_end_screen(screen, "Game Over")

    pygame.quit()
    sys.exit()
