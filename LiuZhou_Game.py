"""LiuZhou_Game：纵版射击示例，包含视差星空、粒子爆炸和调试可视化。"""
import pygame
import random
from os import path

snd_dir = path.join(path.dirname(__file__), 'snd')

WIDTH = 480
HEIGHT = 600
FPS = 60
POWERUP_TIME = 5000
BULLET_DAMAGE = 25

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# 多层星空配置：数量、下落速度、颜色、半径
STAR_LAYERS = [
    {'count': 35, 'speed': 0.6, 'color': (80, 80, 120), 'size': 1},
    {'count': 25, 'speed': 1.2, 'color': (150, 150, 200), 'size': 2},
    {'count': 15, 'speed': 2.0, 'color': (220, 220, 255), 'size': 3},
]

FONT_CANDIDATES = [
    'simhei', 'msyh', 'Microsoft YaHei', 'Noto Sans SC',
    'Source Han Sans SC', 'Arial Unicode MS', 'arial'
]

ENEMY_IMAGE_FILES = {
    'small': 'enemy_small.png',
    'medium': 'enemy_med.png',
    'large': 'enemy_big.png'
}

ENEMY_TYPES = {
    'small': {
        'scale': (40, 30),
        'speedy': (4, 9),
        'speedx': (-3, 3),
        'score': 60,
        'damage': 20,
        'hp': 25,
        'color': (120, 210, 255)
    },
    'medium': {
        'scale': (55, 42),
        'speedy': (3, 7),
        'speedx': (-2, 2),
        'score': 100,
        'damage': 35,
        'hp': 50,
        'color': (255, 200, 120)
    },
    'large': {
        'scale': (75, 58),
        'speedy': (2, 5),
        'speedx': (-1, 1),
        'score': 150,
        'damage': 50,
        'hp': 75,
        'color': (255, 140, 140)
    }
}

# 初始化 Pygame 与窗口
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("LiuZhou_Game")
clock = pygame.time.Clock()
debug_mode = False
stars = []

def pick_font():
    for name in FONT_CANDIDATES:
        matched = pygame.font.match_font(name)
        if matched:
            return matched
    return pygame.font.get_default_font()

font_name = pick_font()
def draw_text(surf, text, size, x, y):
    """在指定坐标渲染文字 - 带阴影和描边。"""
    font = pygame.font.Font(font_name, size)
    # 阴影效果
    shadow_surface = font.render(text, True, BLACK)
    shadow_rect = shadow_surface.get_rect()
    shadow_rect.midtop = (x + 2, y + 2)
    surf.blit(shadow_surface, shadow_rect)
    # 主文本
    text_surface = font.render(text, True, WHITE)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surf.blit(text_surface, text_rect)

def draw_player_ship(width, height):
    """绘制玩家飞机 - 科幻三角战斗机造型。"""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    # 主体 - 橙色三角形机身
    points = [
        (width // 2, 0),  # 顶部尖端
        (0, height),  # 左下
        (width // 2, height * 0.75),  # 底部中心
        (width, height),  # 右下
    ]
    pygame.draw.polygon(surf, (255, 140, 0), points)
    # 驾驶舱 - 青色发光
    cockpit_center = (width // 2, height // 3)
    pygame.draw.circle(surf, (100, 200, 255), cockpit_center, width // 6)
    pygame.draw.circle(surf, (200, 230, 255), cockpit_center, width // 8)
    # 机翼边缘高光
    pygame.draw.line(surf, (255, 180, 50), (width // 2, 0), (0, height), 2)
    pygame.draw.line(surf, (255, 180, 50), (width // 2, 0), (width, height), 2)
    # 尾部推进器光效
    pygame.draw.circle(surf, (255, 100, 0), (width // 2, int(height * 0.85)), width // 8)
    pygame.draw.circle(surf, (255, 200, 0), (width // 2, int(height * 0.85)), width // 12)
    return surf

def draw_bullet(width, height):
    """绘制子弹 - 能量弹造型。"""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    # 主体 - 红色椭圆能量核心
    pygame.draw.ellipse(surf, (255, 50, 50), (0, 0, width, height))
    # 内层光晕
    pygame.draw.ellipse(surf, (255, 150, 150), (width // 4, height // 4, width // 2, height // 2))
    # 中心白色高光
    pygame.draw.ellipse(surf, (255, 255, 255), (width // 3, height // 3, width // 3, height // 3))
    return surf

def draw_enemy_small(width, height):
    """绘制小型敌机 - 蓝色圆盘型飞艇。"""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    center_x, center_y = width // 2, height // 2
    # 主体 - 蓝色圆盘
    pygame.draw.ellipse(surf, (100, 180, 255), (width * 0.1, height * 0.2, width * 0.8, height * 0.6))
    # 顶部驾驶舱
    pygame.draw.circle(surf, (50, 100, 200), (center_x, int(height * 0.35)), int(width * 0.15))
    pygame.draw.circle(surf, (150, 200, 255), (center_x, int(height * 0.35)), int(width * 0.08))
    # 侧翼小型引擎
    pygame.draw.circle(surf, (80, 150, 220), (int(width * 0.2), center_y), int(width * 0.12))
    pygame.draw.circle(surf, (80, 150, 220), (int(width * 0.8), center_y), int(width * 0.12))
    # 边缘高光
    pygame.draw.ellipse(surf, (150, 220, 255), (width * 0.2, height * 0.3, width * 0.6, height * 0.4), 2)
    return surf

def draw_enemy_medium(width, height):
    """绘制中型敌机 - 橙色菱形攻击艇。"""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    center_x, center_y = width // 2, height // 2
    # 主体 - 菱形设计
    points = [
        (center_x, height * 0.1),  # 顶部
        (width * 0.9, center_y),  # 右
        (center_x, height * 0.9),  # 底部
        (width * 0.1, center_y),  # 左
    ]
    pygame.draw.polygon(surf, (255, 180, 80), points)
    # 内部结构
    inner_points = [
        (center_x, height * 0.3),
        (width * 0.7, center_y),
        (center_x, height * 0.7),
        (width * 0.3, center_y),
    ]
    pygame.draw.polygon(surf, (255, 150, 50), inner_points)
    # 中心能量核
    pygame.draw.circle(surf, (255, 100, 0), (center_x, center_y), int(width * 0.15))
    pygame.draw.circle(surf, (255, 200, 100), (center_x, center_y), int(width * 0.08))
    # 边缘装饰
    pygame.draw.polygon(surf, (255, 220, 150), points, 2)
    return surf

def draw_enemy_large(width, height):
    """绘制大型敌机 - 红色重型战舰。"""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    center_x, center_y = width // 2, height // 2
    # 主体 - 六边形战舰
    points = [
        (center_x, height * 0.05),
        (width * 0.85, height * 0.3),
        (width * 0.85, height * 0.7),
        (center_x, height * 0.95),
        (width * 0.15, height * 0.7),
        (width * 0.15, height * 0.3),
    ]
    pygame.draw.polygon(surf, (255, 100, 100), points)
    # 内层装甲
    inner_points = [
        (center_x, height * 0.2),
        (width * 0.7, height * 0.35),
        (width * 0.7, height * 0.65),
        (center_x, height * 0.8),
        (width * 0.3, height * 0.65),
        (width * 0.3, height * 0.35),
    ]
    pygame.draw.polygon(surf, (200, 50, 50), inner_points)
    # 主炮台
    pygame.draw.rect(surf, (150, 30, 30), (center_x - width * 0.08, height * 0.4, width * 0.16, height * 0.3))
    # 能量核心
    pygame.draw.circle(surf, (255, 50, 0), (center_x, center_y), int(width * 0.18))
    pygame.draw.circle(surf, (255, 150, 50), (center_x, center_y), int(width * 0.12))
    pygame.draw.circle(surf, (255, 255, 100), (center_x, center_y), int(width * 0.06))
    # 边缘强化
    pygame.draw.polygon(surf, (255, 180, 180), points, 3)
    return surf

def draw_powerup_shield(size):
    """绘制护盾道具 - 金色防御盾牌。"""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    center = size // 2
    # 外层金色边框
    points = [
        (center, size * 0.1),
        (size * 0.85, size * 0.35),
        (size * 0.85, size * 0.7),
        (center, size * 0.95),
        (size * 0.15, size * 0.7),
        (size * 0.15, size * 0.35),
    ]
    pygame.draw.polygon(surf, (255, 215, 0), points)
    # 内层蓝色能量盾
    inner_points = [
        (center, size * 0.2),
        (size * 0.75, size * 0.4),
        (size * 0.75, size * 0.65),
        (center, size * 0.85),
        (size * 0.25, size * 0.65),
        (size * 0.25, size * 0.4),
    ]
    pygame.draw.polygon(surf, (100, 200, 255), inner_points)
    # 中心十字标志
    cross_size = size * 0.25
    pygame.draw.line(surf, (255, 255, 255), 
                     (center - cross_size // 2, center), 
                     (center + cross_size // 2, center), 4)
    pygame.draw.line(surf, (255, 255, 255), 
                     (center, center - cross_size // 2), 
                     (center, center + cross_size // 2), 4)
    return surf

def draw_powerup_gun(size):
    """绘制火力道具 - 金色闪电图标。"""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    # 闪电路径
    points = [
        (size * 0.6, size * 0.1),
        (size * 0.45, size * 0.45),
        (size * 0.65, size * 0.45),
        (size * 0.4, size * 0.9),
        (size * 0.5, size * 0.55),
        (size * 0.35, size * 0.55),
    ]
    # 外层金色边框
    pygame.draw.polygon(surf, (255, 215, 0), points)
    # 内层亮黄色
    inner_points = [
        (size * 0.57, size * 0.18),
        (size * 0.48, size * 0.45),
        (size * 0.6, size * 0.45),
        (size * 0.45, size * 0.8),
        (size * 0.52, size * 0.55),
        (size * 0.4, size * 0.55),
    ]
    pygame.draw.polygon(surf, (255, 255, 100), inner_points)
    # 中心高光
    core_points = [
        (size * 0.55, size * 0.25),
        (size * 0.5, size * 0.45),
        (size * 0.57, size * 0.45),
        (size * 0.48, size * 0.7),
        (size * 0.52, size * 0.55),
        (size * 0.45, size * 0.55),
    ]
    pygame.draw.polygon(surf, (255, 255, 255), core_points)
    return surf

def init_stars():
    """初始化程序化的多层视差星空。"""
    for layer in STAR_LAYERS:
        for _ in range(layer['count']):
            stars.append({
                'x': random.randrange(0, WIDTH),
                'y': random.randrange(0, HEIGHT),
                'speed': layer['speed'],
                'color': layer['color'],
                'size': layer['size']
            })

def update_stars():
    """更新星空位置，落出屏幕后回到顶部。"""
    for s in stars:
        s['y'] += s['speed']
        if s['y'] > HEIGHT:
            s['y'] = random.uniform(-20, 0)
            s['x'] = random.randrange(0, WIDTH)

def draw_stars(surf):
    """绘制多层视差星空。"""
    surf.fill(BLACK)
    for s in stars:
        pygame.draw.circle(surf, s['color'], (int(s['x']), int(s['y'])), s['size'])

def spawn_particles(pos, amount=20, palette=None):
    """生成一组彩色粒子用于爆炸特效。"""
    colors = palette or [YELLOW, RED, WHITE]
    for _ in range(amount):
        p = Particle(pos, random.choice(colors))
        all_sprites.add(p)
    # 添加爆炸环特效
    ring = ExplosionRing(pos, max_radius=random.randint(40, 70))
    all_sprites.add(ring)

def draw_debug_shapes():
    """在调试模式下绘制碰撞包围盒和判定圆。"""
    pygame.draw.rect(screen, GREEN, player.rect, 1)
    pygame.draw.circle(screen, GREEN, player.rect.center, getattr(player, 'radius', 0), 1)
    # 敌机
    for e in enemies:
        pygame.draw.rect(screen, RED, e.rect, 1)
        pygame.draw.circle(screen, RED, e.rect.center, getattr(e, 'radius', 0), 1)
    # 子弹
    for b in bullets:
        pygame.draw.rect(screen, BLUE, b.rect, 1)
    # 掉落物
    for p in powerups:
        pygame.draw.rect(screen, YELLOW, p.rect, 1)

def load_enemy_images():
    """生成各种尺寸的自绘敌机图形。"""
    loaded = {}
    loaded['small'] = draw_enemy_small(*ENEMY_TYPES['small']['scale'])
    loaded['medium'] = draw_enemy_medium(*ENEMY_TYPES['medium']['scale'])
    loaded['large'] = draw_enemy_large(*ENEMY_TYPES['large']['scale'])
    return loaded

def new_enemy():
    """创建一架敌机并加入活动列表。"""
    enemy = Enemy()
    all_sprites.add(enemy)
    enemies.add(enemy)

def draw_shield_bar(surf, x, y, pct):
    """绘制护盾值进度条 - 带渐变色和阴影。"""
    if pct < 0:
        pct = 0
    BAR_LENGTH = 100
    BAR_HEIGHT = 15
    fill = (pct / 100) * BAR_LENGTH
    
    # 阴影效果
    shadow_rect = pygame.Rect(x + 2, y + 2, BAR_LENGTH, BAR_HEIGHT)
    pygame.draw.rect(surf, (50, 50, 50), shadow_rect, border_radius=3)
    
    # 背景框
    bg_rect = pygame.Rect(x, y, BAR_LENGTH, BAR_HEIGHT)
    pygame.draw.rect(surf, (60, 60, 60), bg_rect, border_radius=3)
    
    # 根据血量百分比选择颜色
    if pct > 60:
        color_start = (0, 255, 100)  # 绿色
        color_end = (0, 200, 80)
    elif pct > 30:
        color_start = (255, 200, 0)  # 黄色
        color_end = (200, 150, 0)
    else:
        color_start = (255, 50, 50)  # 红色
        color_end = (200, 0, 0)
    
    # 绘制渐变填充
    if fill > 0:
        fill_rect = pygame.Rect(x, y, fill, BAR_HEIGHT)
        for i in range(int(fill)):
            ratio = i / BAR_LENGTH
            r = int(color_start[0] + (color_end[0] - color_start[0]) * ratio)
            g = int(color_start[1] + (color_end[1] - color_start[1]) * ratio)
            b = int(color_start[2] + (color_end[2] - color_start[2]) * ratio)
            pygame.draw.line(surf, (r, g, b), (x + i, y + 2), (x + i, y + BAR_HEIGHT - 2))
    
    # 外框高光
    pygame.draw.rect(surf, (200, 200, 200), bg_rect, 2, border_radius=3)
    pygame.draw.rect(surf, (100, 100, 100), bg_rect, 1, border_radius=3)

def draw_lives(surf, x, y, lives, img):
    """用缩略飞机图标表示剩余生命 - 带阴影和边框。"""
    for i in range(lives):
        img_rect = img.get_rect()
        img_rect.x = x + 30 * i
        img_rect.y = y
        # 阴影效果
        shadow = img.copy()
        shadow.fill((0, 0, 0, 100), special_flags=pygame.BLEND_RGBA_MULT)
        surf.blit(shadow, (img_rect.x + 2, img_rect.y + 2))
        # 主图标
        surf.blit(img, img_rect)
        # 边框高光
        pygame.draw.rect(surf, (255, 255, 255, 128), img_rect, 1)

class Player(pygame.sprite.Sprite):
    """玩家飞机，包含射击冷却与火力状态。"""
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.image = draw_player_ship(50, 38)
        self.rect = self.image.get_rect()
        self.radius = 20
        # pygame.draw.circle(self.image, RED, self.rect.center, self.radius)
        self.rect.centerx = WIDTH / 2
        self.rect.bottom = HEIGHT - 10
        self.speedx = 0
        self.shield = 100
        self.shoot_delay = 250
        self.last_shot = pygame.time.get_ticks()
        self.lives = 3
        self.hidden = False
        self.hide_timer = pygame.time.get_ticks()
        self.power = 1
        self.power_time = pygame.time.get_ticks()

    def update(self):
        # 火力加成计时
        if self.power >= 2 and pygame.time.get_ticks() - self.power_time > POWERUP_TIME:
            self.power -= 1
            self.power_time = pygame.time.get_ticks()

        # 复活后延迟出现
        if self.hidden and pygame.time.get_ticks() - self.hide_timer > 1000:
            self.hidden = False
            self.rect.centerx = WIDTH / 2
            self.rect.bottom = HEIGHT - 10

        self.speedx = 0
        keystate = pygame.key.get_pressed()
        if keystate[pygame.K_LEFT]:
            self.speedx = -8
        if keystate[pygame.K_RIGHT]:
            self.speedx = 8
        if keystate[pygame.K_SPACE]:
            self.shoot()
        self.rect.x += self.speedx
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.left < 0:
            self.rect.left = 0

    def powerup(self):
        self.power += 1
        self.power_time = pygame.time.get_ticks()

    def shoot(self):
        now = pygame.time.get_ticks()
        if now - self.last_shot > self.shoot_delay:
            self.last_shot = now
            if self.power == 1:
                bullet = Bullet(self.rect.centerx, self.rect.top)
                all_sprites.add(bullet)
                bullets.add(bullet)
                shoot_sound.play()
            if self.power >= 2:
                bullet1 = Bullet(self.rect.left, self.rect.centery)
                bullet2 = Bullet(self.rect.right, self.rect.centery)
                all_sprites.add(bullet1)
                all_sprites.add(bullet2)
                bullets.add(bullet1)
                bullets.add(bullet2)
                shoot_sound.play()

    def hide(self):
        # 暂时把玩家移到屏幕外，实现重生效果
        self.hidden = True
        self.hide_timer = pygame.time.get_ticks()
        self.rect.center = (WIDTH / 2, HEIGHT + 200)

class Enemy(pygame.sprite.Sprite):
    """敌机，按大小划分属性并有横向漂移。"""
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        roll = random.random()
        if roll < 0.5:
            self.kind = 'small'
        elif roll < 0.85:
            self.kind = 'medium'
        else:
            self.kind = 'large'
        cfg = ENEMY_TYPES[self.kind]
        self.image = enemy_images[self.kind].copy()
        self.rect = self.image.get_rect()
        self.radius = int(self.rect.width * 0.45)
        self.hp = ENEMY_TYPES[self.kind]['hp']
        self.reset_position(cfg)

    def reset_position(self, cfg):
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.bottom = random.randrange(-120, -20)
        self.speedy = random.randrange(cfg['speedy'][0], cfg['speedy'][1])
        self.speedx = random.randrange(cfg['speedx'][0], cfg['speedx'][1])
        # 轻微横向漂移，避免直上直下
        if self.speedx == 0:
            self.speedx = random.choice([-1, 1])

    def update(self):
        cfg = ENEMY_TYPES[self.kind]
        self.rect.x += self.speedx
        self.rect.y += self.speedy
        if self.rect.top > HEIGHT + 20 or self.rect.left < -120 or self.rect.right > WIDTH + 120:
            self.hp = cfg['hp']
            self.reset_position(cfg)

class Bullet(pygame.sprite.Sprite):
    """玩家子弹，直线向上飞行。"""
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = draw_bullet(8, 20)
        self.rect = self.image.get_rect()
        self.rect.bottom = y
        self.rect.centerx = x
        self.speedy = -10

    def update(self):
        self.rect.y += self.speedy
        # 飞出屏幕上方则回收
        if self.rect.bottom < 0:
            self.kill()

class Pow(pygame.sprite.Sprite):
    """掉落的道具：护盾或火力。"""
    def __init__(self, center):
        pygame.sprite.Sprite.__init__(self)
        self.type = random.choice(['shield', 'gun'])
        if self.type == 'shield':
            self.image = draw_powerup_shield(30)
        else:
            self.image = draw_powerup_gun(30)
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.speedy = 5

    def update(self):
        self.rect.y += self.speedy
        # 掉出屏幕则回收
        if self.rect.top > HEIGHT:
            self.kill()

class Particle(pygame.sprite.Sprite):
    """粒子特效，用于爆炸或撞击反馈。"""
    def __init__(self, pos, color):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.Surface((4, 4), pygame.SRCALPHA)
        self.color = color
        self.image.fill(self.color)
        self.rect = self.image.get_rect()
        self.rect.center = pos
        self.vel_x = random.uniform(-3, 3)
        self.vel_y = random.uniform(-3, 3)
        self.life = 40

    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.life -= 1
        if self.life < 10:
            self.image.set_alpha(self.life * 25)
        if self.life <= 0:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    """程序化爆炸动画 - 多层扩散圆环效果。"""
    def __init__(self, center, size):
        pygame.sprite.Sprite.__init__(self)
        self.size = size
        # 根据尺寸设置参数
        if size == 'lg':
            self.max_size = 75
            self.colors = [(255, 150, 0), (255, 100, 0), (255, 50, 0)]
        elif size == 'sm':
            self.max_size = 32
            self.colors = [(255, 200, 0), (255, 150, 0)]
        else:  # player
            self.max_size = 100
            self.colors = [(255, 255, 100), (255, 150, 50), (255, 50, 50)]
        
        self.image = pygame.Surface((self.max_size * 2, self.max_size * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.center = center
        self.frame = 0
        self.max_frames = 15

    def update(self):
        self.frame += 1
        if self.frame >= self.max_frames:
            self.kill()
            return
        
        # 清空图像
        self.image.fill((0, 0, 0, 0))
        center = self.max_size
        progress = self.frame / self.max_frames
        
        # 绘制多层扩散圆
        for i, color in enumerate(self.colors):
            offset = i * 0.15
            layer_progress = min(1.0, progress + offset)
            radius = int(self.max_size * layer_progress)
            alpha = int(255 * (1 - layer_progress))
            
            if radius > 0 and alpha > 0:
                # 外圈
                color_with_alpha = (*color, alpha)
                pygame.draw.circle(self.image, color_with_alpha, (center, center), radius, max(2, int(5 * (1 - layer_progress))))
                # 内填充（半透明）
                if i == 0:
                    fill_alpha = int(alpha * 0.3)
                    pygame.draw.circle(self.image, (*color, fill_alpha), (center, center), radius)

class ExplosionRing(pygame.sprite.Sprite):
    """程序化的爆炸环特效 - 自绘图形。"""
    def __init__(self, center, max_radius=60, color=None):
        pygame.sprite.Sprite.__init__(self)
        self.center = center
        self.radius = 5
        self.max_radius = max_radius
        self.color = color or (255, random.randint(100, 200), 0)
        self.thickness = 8
        self.life = 30
        self.image = pygame.Surface((max_radius * 2, max_radius * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.center = center

    def update(self):
        self.image.fill((0, 0, 0, 0))
        self.radius += 2
        self.thickness = max(1, int(8 * (1 - self.radius / self.max_radius)))
        alpha = int(255 * (1 - self.radius / self.max_radius))
        
        if self.radius < self.max_radius:
            color_with_alpha = (*self.color, alpha)
            pygame.draw.circle(self.image, color_with_alpha, 
                             (self.max_radius, self.max_radius), 
                             self.radius, self.thickness)
        else:
            self.kill()

def show_go_screen():
    waiting = True
    while waiting:
        clock.tick(FPS)
        update_stars()
        draw_stars(screen)
        draw_text(screen, "飞机大战-刘州", 64, WIDTH / 2, HEIGHT / 4)
        draw_text(screen, "左右方向键移动，空格射击，F1调试视图", 22,
                  WIDTH / 2, HEIGHT / 2)
        draw_text(screen, "按任意键开始", 18, WIDTH / 2, HEIGHT * 3 / 4)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
            if event.type == pygame.KEYUP:
                waiting = False

# 资源加载：游戏图形（完全自绘）
player_mini_img = pygame.transform.scale(draw_player_ship(50, 38), (25, 19))
enemy_images = load_enemy_images()

# 资源加载：音效与音乐
shoot_sound = pygame.mixer.Sound(path.join(snd_dir, 'pew.wav'))
shield_sound = pygame.mixer.Sound(path.join(snd_dir, 'pow4.wav'))
power_sound = pygame.mixer.Sound(path.join(snd_dir, 'pow5.wav'))
expl_sounds = []
for snd in ['expl3.wav', 'expl6.wav']:
    expl_sounds.append(pygame.mixer.Sound(path.join(snd_dir, snd)))
player_die_sound = pygame.mixer.Sound(path.join(snd_dir, 'rumble1.ogg'))
pygame.mixer.music.load(path.join(snd_dir, 'tgfcoder-FrozenJam-SeamlessLoop.ogg'))
pygame.mixer.music.set_volume(0.4)
init_stars()

pygame.mixer.music.play(loops=-1)
# 主循环
game_over = True
running = True
while running:
    if game_over:
        show_go_screen()
        game_over = False
        all_sprites = pygame.sprite.Group()
        enemies = pygame.sprite.Group()
        bullets = pygame.sprite.Group()
        powerups = pygame.sprite.Group()
        player = Player()
        all_sprites.add(player)
        for i in range(8):
            new_enemy()
        score = 0

    # 保持固定帧率
    clock.tick(FPS)
    # 处理输入事件
    for event in pygame.event.get():
        # 关闭窗口
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F1:
            debug_mode = not debug_mode

    # 状态更新
    all_sprites.update()
    update_stars()

    # 子弹命中敌机
    hits = pygame.sprite.groupcollide(enemies, bullets, False, True)
    for enemy, bullet_list in hits.items():
        enemy.hp -= BULLET_DAMAGE * len(bullet_list)
        if enemy.hp <= 0 and enemy.alive():
            score += ENEMY_TYPES[enemy.kind]['score']
            random.choice(expl_sounds).play()
            spawn_particles(enemy.rect.center, amount=25)
            if random.random() > 0.9:
                pow = Pow(enemy.rect.center)
                all_sprites.add(pow)
                powerups.add(pow)
            enemy.kill()
            new_enemy()

    # 敌机撞到玩家
    hits = pygame.sprite.spritecollide(player, enemies, True, pygame.sprite.collide_circle)
    for hit in hits:
        player.shield -= ENEMY_TYPES[hit.kind]['damage']
        spawn_particles(hit.rect.center, amount=15, palette=[RED, YELLOW])
        new_enemy()
        if player.shield <= 0:
            player_die_sound.play()
            spawn_particles(player.rect.center, amount=40, palette=[RED, YELLOW, WHITE])
            death_explosion = Explosion(player.rect.center, 'player')
            all_sprites.add(death_explosion)
            player.hide()
            player.lives -= 1
            player.shield = 100

    # 玩家拾取道具
    hits = pygame.sprite.spritecollide(player, powerups, True)
    for hit in hits:
        if hit.type == 'shield':
            player.shield += random.randrange(10, 30)
            shield_sound.play()
            if player.shield >= 100:
                player.shield = 100
        if hit.type == 'gun':
            player.powerup()
            power_sound.play()

    # 玩家生命耗尽且死亡动画结束，回到开局界面
    if player.lives == 0 and not death_explosion.alive():
        game_over = True

    # 渲染
    draw_stars(screen)
    all_sprites.draw(screen)
    draw_text(screen, f"得分: {score}", 18, WIDTH / 2, 10)
    draw_shield_bar(screen, 5, 5, player.shield)
    draw_lives(screen, WIDTH - 100, 5, player.lives, player_mini_img)
    if debug_mode:
        draw_debug_shapes()
    # 翻转屏幕缓冲
    pygame.display.flip()

pygame.quit()
