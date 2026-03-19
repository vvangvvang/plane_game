"""
打飞机游戏 - 完整源码
=============================
玩家控制：WASD 移动，空格发射子弹
敌人类型：方形、圆形、矩形、菱形
"""

import pygame
import random
import math
import os

# ==================== 初始化 ====================
pygame.init()

# 屏幕设置
WIDTH = 800      # 屏幕宽度
HEIGHT = 600     # 屏幕高度
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("打飞机游戏")

# ==================== 字体设置 ====================
def get_font(size):
    """获取支持中文的字体"""
    font_names = [
        "Microsoft YaHei",
        "SimHei",
        "SimSun",
        "PingFang SC",
        "STHeiti",
        "WenQuanYi Micro Hei",
    ]
    for font_name in font_names:
        try:
            font = pygame.font.SysFont(font_name, size)
            test_surf = font.render("测试", True, (255, 255, 255))
            if test_surf.get_width() > 0:
                return font
        except:
            continue
    return pygame.font.Font(None, size)

font = get_font(36)
big_font = get_font(72)
small_font = get_font(24)

# ==================== 颜色定义 ====================
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 50, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
GRAY = (100, 100, 100)
LIGHT_GRAY = (150, 150, 150)
PINK = (255, 192, 203)  # 粉色 - 血包底色

# ==================== 地形背景颜色 ====================
SKY_BLUE = (135, 206, 235)    # 天空蓝
DEEP_BLUE = (0, 105, 148)      # 深海蓝
SEA_BLUE = (30, 144, 255)      # 海洋蓝
SAND_COLOR = (238, 214, 175)  # 沙滩色
LAND_GREEN = (34, 139, 34)    # 陆地绿
PLAINS_GREEN = (107, 142, 35) # 平原绿
HIGHLAND_BROWN = (139, 90, 43) # 高原棕色
MOUNTAIN_GRAY = (105, 105, 105) # 山地灰
SNOW_WHITE = (245, 245, 245)  # 雪顶白


# ==================== 地形背景类 ====================
class Terrain:
    """瓦楞地图"""
    
    def __init__(self):
        self.tile_size = 40
        self.scroll_speed = 2
        self.map_cols = WIDTH // self.tile_size + 1
        
        # 每一行的 y 坐标
        self.rows = []  # [(y坐标, 地形数据), ...]
        
        # 初始化：从屏幕上方开始，填满屏幕
        y = -self.tile_size
        while y < HEIGHT + self.tile_size:
            self.rows.append([y, self.generate_row()])
            y += self.tile_size
    
    def generate_row(self):
        """生成一行地形"""
        t = random.choice([0, 0, 0, 4, 4, 1, 1, 2])  # 0=平地,1=树,2=山,4=水
        row = []
        for col in range(self.map_cols):
            if t == 4:
                row.append(4)
            elif t == 0:
                row.append(1 if random.random() < 0.1 else 0)
            elif t == 2:
                row.append(1 if random.random() < 0.15 else 2)
            else:
                row.append(1)
        return row
    
    def update(self):
        # 所有行向下移动
        for row in self.rows:
            row[0] += self.scroll_speed
        
        # 移除屏幕下方的行
        while self.rows and self.rows[-1][0] > HEIGHT + self.tile_size:
            self.rows.pop()
        
        # 在屏幕上方添加新行
        while self.rows[0][0] > -self.tile_size:
            new_y = self.rows[0][0] - self.tile_size
            self.rows.insert(0, [new_y, self.generate_row()])
    
    def draw(self):
        screen.fill((200, 230, 255))
        
        for y, row_data in self.rows:
            if y < -self.tile_size or y > HEIGHT:
                continue
            
            for col_idx, tile in enumerate(row_data):
                x = col_idx * self.tile_size
                
                if tile == 4:
                    self.draw_water(x, y)
                elif tile == 2:
                    self.draw_mountain(x, y)
                elif tile == 1:
                    self.draw_tree(x, y)
    
    def draw_water(self, x, y):
        for i in range(2):
            wx = x + 5 + i * 12
            wy = y + 15 + math.sin(wx * 0.15 + pygame.time.get_ticks() * 0.005) * 4
            pygame.draw.line(screen, (50, 150, 200), (wx, wy), (wx + 8, wy), 2)
    
    def draw_mountain(self, x, y):
        points = [(x + 20, y + 5), (x + 4, y + 38), (x + 36, y + 38)]
        pygame.draw.polygon(screen, (139, 90, 43), points)
        pygame.draw.polygon(screen, (100, 60, 20), points, 2)
    
    def draw_tree(self, x, y):
        pygame.draw.line(screen, (139, 69, 19), (x + 20, y + 22), (x + 20, y + 36), 3)
        pygame.draw.line(screen, (34, 139, 34), (x + 10, y + 10), (x + 20, y + 20), 3)
        pygame.draw.line(screen, (34, 139, 34), (x + 30, y + 10), (x + 20, y + 20), 3)
        pygame.draw.line(screen, (34, 139, 34), (x + 10, y + 18), (x + 20, y + 28), 3)
        pygame.draw.line(screen, (34, 139, 34), (x + 30, y + 18), (x + 20, y + 28), 3)


# ==================== 玩家类 ====================
class Player:
    """玩家飞船类"""
    
    def __init__(self):
        """初始化玩家位置和属性"""
        self.x = WIDTH // 2
        self.y = HEIGHT - 80
        self.width = 40
        self.height = 50
        self.speed = 5
        self.color = CYAN
        self.bullets = []
        self.shoot_delay = 0
        self.shoot_cooldown = 10
        
        # 血量系统
        self.max_health = 5      # 最大血量
        self.health = 5          # 当前血量
        self.invincible = 0      # 无敌时间（帧数）
        self.invincible_duration = 60  # 受伤后无敌60帧（1秒）
    
    def draw(self):
        """绘制玩家（箭头形状）"""
        # 无敌时闪烁
        if self.invincible > 0 and self.invincible % 10 < 5:
            return  # 闪烁时不绘制
        
        points = [
            (self.x, self.y - self.height // 2),
            (self.x - self.width // 2, self.y + self.height // 2),
            (self.x, self.y + self.height // 4),
            (self.x + self.width // 2, self.y + self.height // 2),
        ]
        pygame.draw.polygon(screen, self.color, points)
    
    def draw_health(self):
        """在玩家旁边绘制血量（心形）"""
        heart_size = 12
        for i in range(self.max_health):
            hx = self.x - 30 + i * 15
            hy = self.y + self.height // 2 + 10
            
            if i < self.health:
                color = RED  # 红色 - 有血
            else:
                color = GRAY  # 灰色 - 空血
            
            # 绘制小心形（两个圆+一个三角形）
            pygame.draw.circle(screen, color, (hx - heart_size//2, hy), heart_size//2)
            pygame.draw.circle(screen, color, (hx + heart_size//2, hy), heart_size//2)
            pygame.draw.polygon(screen, color, [
                (hx - heart_size, hy),
                (hx + heart_size, hy),
                (hx, hy + heart_size)
            ])
    
    def move(self, keys):
        """根据按键移动玩家"""
        if keys[pygame.K_a] and self.x > self.width // 2:
            self.x -= self.speed
        if keys[pygame.K_d] and self.x < WIDTH - self.width // 2:
            self.x += self.speed
        if keys[pygame.K_w] and self.y > self.height // 2:
            self.y -= self.speed
        if keys[pygame.K_s] and self.y < HEIGHT - self.height // 2:
            self.y += self.speed
    
    def shoot(self):
        """发射子弹"""
        if self.shoot_delay == 0:
            bullet = Bullet(self.x, self.y - self.height // 2)
            self.bullets.append(bullet)
            self.shoot_delay = self.shoot_cooldown
    
    def update(self):
        """更新玩家状态"""
        if self.shoot_delay > 0:
            self.shoot_delay -= 1
        
        # 更新无敌时间
        if self.invincible > 0:
            self.invincible -= 1
    
    def update_bullets(self):
        """更新所有子弹的位置"""
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.y < 0:
                self.bullets.remove(bullet)
    
    def draw_bullets(self):
        """绘制所有子弹"""
        for bullet in self.bullets:
            bullet.draw()
    
    def take_damage(self):
        """受到伤害"""
        if self.invincible == 0:
            self.health -= 1
            self.invincible = self.invincible_duration
            return True  # 扣血成功
        return False  # 无敌中
    
    def heal(self):
        """加血"""
        if self.health < self.max_health:
            self.health += 1
            return True
        return False
    
    def is_alive(self):
        """是否存活"""
        return self.health > 0


# ==================== 子弹类 ====================
class Bullet:
    """玩家子弹类"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 10
        self.radius = 5
    
    def update(self):
        self.y -= self.speed
    
    def draw(self):
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)


# ==================== 敌人子弹类 ====================
class EnemyBullet:
    """敌人子弹类"""
    
    def __init__(self, x, y, vx, vy, color=RED):
        self.x = x
        self.y = y
        self.vx = vx  # x方向速度
        self.vy = vy  # y方向速度
        self.radius = 4
        self.color = color
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
    
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)


# ==================== 敌人类 ====================
class Enemy:
    """敌机类"""
    
    def __init__(self, shape_type):
        self.x = random.randint(30, WIDTH - 30)
        self.y = -30
        self.speed = random.randint(2, 4)
        self.shape_type = shape_type
        
        # 射击相关
        self.shoot_timer = 0
        self.shoot_delay = random.randint(60, 120)  # 射击间隔
        
        if shape_type == "square":
            self.size = 30
            self.color = RED
        elif shape_type == "circle":
            self.radius = 20
            self.color = ORANGE
        elif shape_type == "rectangle":
            self.width = 40
            self.height = 25
            self.color = PURPLE
        elif shape_type == "diamond":
            self.size = 25
            self.color = GREEN
    
    def update(self):
        self.y += self.speed
        self.shoot_timer += 1
    
    def can_shoot(self):
        """检查是否可以射击"""
        if self.shoot_timer >= self.shoot_delay:
            self.shoot_timer = 0
            return True
        return False
    
    def shoot_at_player(self, player_x, player_y):
        """向玩家发射子弹（方形敌人）"""
        # 计算指向玩家的方向
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        if dist == 0:
            dist = 1
        
        # 子弹速度
        bullet_speed = 5
        vx = (dx / dist) * bullet_speed
        vy = (dy / dist) * bullet_speed
        
        return EnemyBullet(self.x, self.y + 15, vx, vy, RED)
    
    def shoot_ring(self):
        """发射环形弹幕（菱形敌人）"""
        bullets = []
        bullet_speed = 3
        num_bullets = 8  # 8方向
        
        for i in range(num_bullets):
            angle = (2 * math.pi / num_bullets) * i
            vx = math.cos(angle) * bullet_speed
            vy = math.sin(angle) * bullet_speed
            bullets.append(EnemyBullet(self.x, self.y, vx, vy, GREEN))
        
        return bullets
    
    def draw(self):
        if self.shape_type == "square":
            pygame.draw.rect(screen, self.color, 
                           (self.x - self.size//2, self.y - self.size//2, 
                            self.size, self.size))
        elif self.shape_type == "circle":
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        elif self.shape_type == "rectangle":
            pygame.draw.rect(screen, self.color,
                           (self.x - self.width//2, self.y - self.height//2, 
                            self.width, self.height))
        elif self.shape_type == "diamond":
            points = [
                (self.x, self.y - self.size),
                (self.x + self.size, self.y),
                (self.x, self.y + self.size),
                (self.x - self.size, self.y)
            ]
            pygame.draw.polygon(screen, self.color, points)
    
    def get_rect(self):
        if self.shape_type == "square":
            return pygame.Rect(self.x - self.size//2, self.y - self.size//2, self.size, self.size)
        elif self.shape_type == "circle":
            return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)
        elif self.shape_type == "rectangle":
            return pygame.Rect(self.x - self.width//2, self.y - self.height//2, self.width, self.height)
        elif self.shape_type == "diamond":
            return pygame.Rect(self.x - self.size, self.y - self.size, self.size*2, self.size*2)


# ==================== 血包类 ====================
class HealthPack:
    """血包类 - 红十字形状"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 2          # 掉落速度
        self.size = 20           # 大小
        self.rotation = 0       # 旋转角度（可选动画）
    
    def update(self):
        """更新位置（向下飘落）"""
        self.y += self.speed
        self.rotation += 2      # 缓慢旋转
    
    def draw(self):
        """绘制红十字"""
        # 白色圆形背景
        pygame.draw.circle(screen, WHITE, (self.x, self.y), self.size)
        
        # 红色十字（竖条）
        bar_width = 8
        bar_height = 24
        pygame.draw.rect(screen, RED, 
                        (self.x - bar_width//2, self.y - bar_height//2, 
                         bar_width, bar_height))
        
        # 红色十字（横条）
        pygame.draw.rect(screen, RED,
                        (self.x - bar_height//2, self.y - bar_width//2,
                         bar_height, bar_width))
        
        # 红色边框
        pygame.draw.circle(screen, RED, (self.x, self.y), self.size, 2)
    
    def get_rect(self):
        """获取碰撞矩形"""
        return pygame.Rect(
            self.x - self.size, 
            self.y - self.size, 
            self.size * 2, 
            self.size * 2)


# ==================== 爆炸效果类 ====================
class Explosion:
    """爆炸特效类"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 5
        self.alpha = 255
    
    def update(self):
        self.radius += 3
        self.alpha -= 15
        return self.alpha > 0
    
    def draw(self):
        if self.alpha > 0:
            surf = pygame.Surface((self.radius*2, self.radius*2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 100, 0, self.alpha), 
                             (self.radius, self.radius), self.radius)
            screen.blit(surf, (self.x - self.radius, self.y - self.radius))


# ==================== 按钮类 ====================
class Button:
    """按钮类"""
    
    def __init__(self, x, y, width, height, text, color, hover_color, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
    
    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def draw(self):
        current_color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, current_color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        text_surf = small_font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def is_clicked(self, mouse_pos, mouse_clicked):
        return self.rect.collidepoint(mouse_pos) and mouse_clicked


# ==================== 辅助函数 ====================
def draw_text(text, font_obj, color, x, y, center=False):
    surf = font_obj.render(text, True, color)
    if center:
        rect = surf.get_rect(center=(x, y))
        screen.blit(surf, rect)
    else:
        screen.blit(surf, (x, y))


# ==================== 主游戏循环 ====================
def main():
    """游戏主函数"""
    
    clock = pygame.time.Clock()
    
    # 创建地形背景
    terrain = Terrain()
    
    # 创建玩家
    player = Player()
    
    # 敌机列表
    enemies = []
    
    # 敌人子弹列表
    enemy_bullets = []
    
    # 血包列表
    health_packs = []
    
    # 爆炸效果列表
    explosions = []
    
    # 分数
    score = 0
    
    # 游戏结束标志
    game_over = False
    
    # 敌机生成计时器
    enemy_spawn_timer = 0
    
    # 创建重启按钮
    restart_button = Button(
        WIDTH // 2 - 60,
        HEIGHT // 2 + 80,
        120, 40,
        "Restart",
        GRAY,
        LIGHT_GRAY,
        WHITE
    )
    
    # 鼠标点击状态
    mouse_clicked = False
    mouse_clicked_prev = False
    
    # 游戏主循环
    running = True
    while running:
        # 1. 清屏（防止拖影）
        screen.fill(BLACK)
        
        # 2. 绘制背景（地形）
        terrain.update()  # 更新地形滚动
        terrain.draw()    # 绘制地形
        
        # 获取鼠标位置
        mouse_pos = pygame.mouse.get_pos()
        
        # 2. 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_clicked = True
            
            if event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    mouse_clicked = False
        
        mouse_clicked_now = mouse_clicked and not mouse_clicked_prev
        mouse_clicked_prev = mouse_clicked
        
        keys = pygame.key.get_pressed()
        
        # 3. 游戏逻辑更新
        if not game_over:
            # 玩家移动
            player.move(keys)
            player.update()
            player.update_bullets()
            
            # 连续发射子弹
            if keys[pygame.K_SPACE]:
                player.shoot()
            
            # 生成敌机
            enemy_spawn_timer += 1
            if enemy_spawn_timer >= 40:
                shape_type = random.choice(["square", "circle", "rectangle", "diamond"])
                enemies.append(Enemy(shape_type))
                enemy_spawn_timer = 0
            
            # 更新敌机
            for enemy in enemies[:]:
                enemy.update()
                if enemy.y > HEIGHT + 50:
                    enemies.remove(enemy)
                    continue
                
                # 敌人射击
                if enemy.can_shoot():
                    if enemy.shape_type == "square":
                        # 方形敌人：朝玩家发射子弹
                        bullet = enemy.shoot_at_player(player.x, player.y)
                        enemy_bullets.append(bullet)
                    elif enemy.shape_type == "diamond":
                        # 菱形敌人：发射环形弹幕
                        bullets = enemy.shoot_ring()
                        enemy_bullets.extend(bullets)
            
            # 更新敌人子弹
            for bullet in enemy_bullets[:]:
                bullet.update()
                # 移除超出屏幕的子弹
                if bullet.y > HEIGHT + 20 or bullet.y < -20 or bullet.x < -20 or bullet.x > WIDTH + 20:
                    enemy_bullets.remove(bullet)
                    continue
                
                # 检测子弹是否击中玩家
                bullet_rect = pygame.Rect(bullet.x - bullet.radius, bullet.y - bullet.radius, 
                                         bullet.radius * 2, bullet.radius * 2)
                player_rect = pygame.Rect(player.x - player.width//4, player.y - player.height//2, 
                                         player.width//2, player.height)
                if bullet_rect.colliderect(player_rect):
                    enemy_bullets.remove(bullet)
                    player.take_damage()
                    if not player.is_alive():
                        game_over = True
            
            # 更新血包
            for hp in health_packs[:]:
                hp.update()
                if hp.y > HEIGHT + 50:
                    health_packs.remove(hp)
            
            # 碰撞检测
            player_rect = pygame.Rect(
                player.x - player.width//4, 
                player.y - player.height//2, 
                player.width//2, 
                player.height)
            
            for enemy in enemies[:]:
                enemy_rect = enemy.get_rect()
                
                # 子弹击中敌机
                for bullet in player.bullets[:]:
                    bullet_rect = pygame.Rect(
                        bullet.x - bullet.radius, 
                        bullet.y - bullet.radius,
                        bullet.radius*2, 
                        bullet.radius*2)
                    
                    if bullet_rect.colliderect(enemy_rect):
                        if bullet in player.bullets:
                            player.bullets.remove(bullet)
                        
                        # 敌人死亡，可能掉落血包（20%概率）
                        if random.random() < 0.2:
                            health_packs.append(HealthPack(enemy.x, enemy.y))
                        
                        explosions.append(Explosion(enemy.x, enemy.y))
                        
                        # 敌人已被移除，跳出子弹循环，继续下一个敌人
                        if enemy in enemies:
                            enemies.remove(enemy)
                        score += 10
                        break
                
                # 检查敌人是否还存在（可能已被子弹销毁）
                if enemy not in enemies:
                    continue
                
                # 敌机撞玩家 → 扣血
                if player_rect.colliderect(enemy_rect):
                    # 移除敌机
                    if enemy in enemies:
                        enemies.remove(enemy)
                    
                    # 玩家受伤
                    player.take_damage()
                    
                    # 检查是否死亡
                    if not player.is_alive():
                        game_over = True
            
            # 玩家吃血包检测
            for hp in health_packs[:]:
                hp_rect = hp.get_rect()
                if player_rect.colliderect(hp_rect):
                    player.heal()  # 加血
                    health_packs.remove(hp)
        
        # 4. 绘制游戏画面
        player.draw()
        player.draw_bullets()
        
        for enemy in enemies:
            enemy.draw()
        
        # 绘制敌人子弹
        for bullet in enemy_bullets:
            bullet.draw()
        
        for hp in health_packs:
            hp.draw()
        
        for explosion in explosions[:]:
            if not explosion.update():
                explosions.remove(explosion)
            else:
                explosion.draw()
        
        # 绘制UI
        draw_text(f"Score: {score}", font, WHITE, 10, 10)
        
        # 绘制玩家血量
        player.draw_health()
        
        # 5. 游戏结束画面
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            
            draw_text("GAME OVER", big_font, RED, WIDTH//2, HEIGHT//2 - 80, center=True)
            draw_text(f"Final Score: {score}", font, WHITE, WIDTH//2, HEIGHT//2 - 20, center=True)
            
            restart_button.update(mouse_pos)
            restart_button.draw()
            
            if restart_button.is_clicked(mouse_pos, mouse_clicked_now):
                player = Player()
                enemies = []
                enemy_bullets = []
                health_packs = []
                explosions = []
                score = 0
                game_over = False
            
            draw_text("or press R to restart", small_font, GRAY, WIDTH//2, HEIGHT//2 + 130, center=True)
        
        # 检测 R 键重启
        if game_over and keys[pygame.K_r]:
            player = Player()
            enemies = []
            enemy_bullets = []
            health_packs = []
            explosions = []
            score = 0
            game_over = False
        
        # 6. 刷新屏幕
        pygame.display.flip()
        
        # 7. 控制帧率
        clock.tick(60)
    
    pygame.quit()


# ==================== 程序入口 ====================
if __name__ == "__main__":
    main()
