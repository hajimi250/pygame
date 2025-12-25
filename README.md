# LiuZhou Game - 程序化纵版射击游戏

一款完全基于程序化图形绘制的纵版飞机射击游戏，使用 Python 和 Pygame 开发。本项目的核心特点是所有游戏视觉元素均通过代码实时绘制，无需任何外部图片资源，充分展示了计算机图形学在游戏开发中的应用。

## 项目概述

### 开发背景

在传统游戏开发中，美术资源往往依赖于外部图片、动画序列帧等静态素材。这种开发模式虽然成熟，但存在以下局限：
- 资源文件依赖性强，难以灵活调整
- 美术资源制作成本高
- 不利于算法和图形学的深入学习

本项目采用完全程序化的图形渲染方案，所有游戏元素（飞机、敌机、子弹、道具、特效）均通过几何绘图API实时生成。这种设计理念不仅降低了资源依赖，更重要的是为游戏开发提供了更高的灵活性和可扩展性。

### 技术栈

- **核心框架**: Pygame 2.x
- **开发语言**: Python 3.10+
- **图形渲染**: Pygame Drawing API (完全程序化)
- **音频处理**: Pygame Mixer

### 核心特性

#### 1. 完全程序化的图形系统
所有游戏对象均通过几何图形API绘制，包括：
- **多边形绘制**: 飞机机身、敌机轮廓
- **圆形与椭圆**: 驾驶舱、能量核心、子弹
- **渐变与光效**: 多层颜色叠加、半透明混合
- **动态特效**: 粒子系统、爆炸环扩散

#### 2. 分级敌机系统
三种敌机类型，各具特色：
- **小型飞艇**: 高速低耐久，蓝色圆盘造型
- **中型攻击舰**: 中等属性，橙色菱形设计
- **大型战舰**: 高耐久强火力，红色六边形装甲

每种敌机都有独特的视觉设计和战斗参数，通过颜色、形状传达威胁等级。

#### 3. 视差星空背景
三层深度的程序化星空系统：
- 不同移动速度模拟远近景深
- 随机分布的星点
- 颜色亮度渐变表现距离

#### 4. 粒子特效系统
- **爆炸粒子**: 随机方向速度的彩色粒子
- **扩散圆环**: 带透明度衰减的爆炸波
- **渐隐动画**: Alpha通道控制的消散效果

#### 5. 动态UI系统
- **渐变护盾条**: 根据血量百分比动态变色（绿→黄→红）
- **阴影与高光**: 立体化的界面元素
- **生命图标**: 小型飞机模型显示剩余生命

## 游戏机制

### 战斗系统

**玩家属性**
- 生命值: 3条
- 护盾值: 100点（可通过道具恢复）
- 基础武器: 单发能量弹（25点伤害）
- 强化武器: 双发能量弹（需拾取火力道具）

**敌机配置表**

| 类型 | HP | 伤害 | 速度 | 得分 | 视觉特征 |
|------|-----|------|------|------|----------|
| 小型 | 25 | 20 | 4-9 | 60 | 蓝色圆盘，侧翼引擎 |
| 中型 | 50 | 35 | 3-7 | 100 | 橙色菱形，能量核心 |
| 大型 | 75 | 50 | 2-5 | 150 | 红色六边形，三层护甲 |

**碰撞检测**
- 使用圆形碰撞体积
- 碰撞半径略小于显示尺寸（提供更友好的游戏体验）
- 支持调试模式可视化碰撞区域

### 道具系统

**护盾道具**
- 恢复10-30点随机护盾值
- 视觉: 金色六边形盾牌，蓝色能量场，十字标志
- 掉落概率: 10%

**火力道具**
- 提升火力等级（单发→双发）
- 持续时间: 5秒
- 视觉: 金色闪电图标，三层颜色渐变
- 掉落概率: 10%

### 生命周期管理

- **敌机**: 被击毁或飞出边界后立即重生，保持8架在场
- **子弹**: 飞出屏幕自动销毁
- **道具**: 掉落后向下移动，飞出屏幕自动销毁
- **粒子**: 生命周期40帧，最后10帧渐隐

## 技术实现详解

### 图形绘制架构

本项目的图形系统完全基于 Pygame 的原生绘图API，无需任何外部图片资源。所有视觉元素都在运行时通过代码生成。

#### 核心绘图函数

**1. 玩家飞机绘制 (`draw_player_ship`)**
```python
def draw_player_ship(width, height):
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    # 三角形主体 - 4个顶点构成机身
    points = [(width//2, 0), (0, height), (width//2, height*0.75), (width, height)]
    pygame.draw.polygon(surf, (255, 140, 0), points)
    # 双层驾驶舱 - 模拟发光效果
    pygame.draw.circle(surf, (100, 200, 255), cockpit_center, width//6)
    pygame.draw.circle(surf, (200, 230, 255), cockpit_center, width//8)
    return surf
```

设计理念：
- 三角形象征攻击性和速度感
- 对称设计保证稳定感
- 双层驾驶舱营造科技感
- 尾部推进器使用渐变圆形模拟光效

**2. 敌机分级绘制**

三种敌机采用不同的几何设计语言：
- **小型 (圆盘)**: 椭圆主体 + 圆形驾驶舱，强调速度
- **中型 (菱形)**: 四边形主体 + 内嵌结构，平衡感强
- **大型 (六边形)**: 多边形装甲 + 三层能量核，威胁感十足

每种敌机都使用多层绘制技术：
```python
# 外层轮廓
pygame.draw.polygon(surf, primary_color, outer_points)
# 内层结构
pygame.draw.polygon(surf, secondary_color, inner_points)
# 能量核心（多层渐变）
pygame.draw.circle(surf, core_color_1, center, radius_1)
pygame.draw.circle(surf, core_color_2, center, radius_2)
```

**3. 粒子系统实现**

粒子对象具有以下属性：
- 初始位置、速度（随机向量）
- 颜色（从调色板随机选取）
- 生命周期（40帧）
- Alpha透明度（最后10帧线性衰减）

```python
class Particle:
    def update(self):
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.life -= 1
        if self.life < 10:
            self.image.set_alpha(self.life * 25)  # 渐隐效果
```

**4. 爆炸环特效**

程序化爆炸环使用动态绘制技术：
```python
class ExplosionRing:
    def update(self):
        self.radius += 2  # 扩散速度
        alpha = int(255 * (1 - self.radius / self.max_radius))  # 透明度衰减
        pygame.draw.circle(self.image, (*self.color, alpha), 
                         center, self.radius, self.thickness)
```

### 色彩体系设计

#### 阵营色彩区分

**友军（暖色调）**
- 主色：橙色 `(255, 140, 0)` - 醒目，代表玩家
- 辅色：青蓝 `(100, 200, 255)` - 科技感
- 武器：红色 `(255, 50, 50)` - 能量感

**敌军（冷色调渐进）**
- 小型：蓝色 `(100, 180, 255)` - 低威胁
- 中型：橙色 `(255, 180, 80)` - 中等威胁
- 大型：红色 `(255, 100, 100)` - 高威胁

这种色彩设计让玩家能够快速识别威胁等级。

#### UI功能性配色

护盾条根据血量动态变色：
- 60%+ : 绿色 `(0, 255, 100)` → `(0, 200, 80)`
- 30-60%: 黄色 `(255, 200, 0)` → `(200, 150, 0)`
- 0-30% : 红色 `(255, 50, 50)` → `(200, 0, 0)`

渐变实现通过逐像素颜色插值：
```python
for i in range(int(fill)):
    ratio = i / BAR_LENGTH
    r = int(color_start[0] + (color_end[0] - color_start[0]) * ratio)
    pygame.draw.line(surf, (r, g, b), (x+i, y+2), (x+i, y+BAR_HEIGHT-2))
```

### 碰撞检测优化

采用双层碰撞检测策略：

**1. 粗检测 (AABB)**
- 使用 Sprite 的 rect 进行快速矩形碰撞
- 由 Pygame 的 `groupcollide` 自动处理

**2. 精检测 (圆形)**
- 对粗检测通过的对象进行圆形碰撞
- 使用 `pygame.sprite.collide_circle`
- 碰撞半径设为显示尺寸的 90%，提升游戏手感

调试模式可视化：
```python
def draw_debug_shapes():
    pygame.draw.rect(screen, GREEN, player.rect, 1)  # AABB
    pygame.draw.circle(screen, GREEN, player.rect.center, player.radius, 1)  # 碰撞圆
```

### 性能优化策略

**1. 图形缓存**
- 所有游戏对象的图形在创建时生成一次
- 存储为 Surface 对象，避免每帧重绘
```python
enemy_images = {
    'small': draw_enemy_small(40, 30),
    'medium': draw_enemy_medium(55, 42),
    'large': draw_enemy_large(75, 58)
}
```

**2. 对象池管理**
- 敌机被击毁后不删除，而是重置位置
- 保持固定数量（8架）在场，避免频繁创建销毁

**3. 粒子生命周期**
- 粒子超过生命周期自动从精灵组移除
- 使用 `kill()` 方法确保内存释放

**4. 渲染层次优化**
```python
# 渲染顺序（从后到前）
draw_stars(screen)        # 背景星空
all_sprites.draw(screen)  # 游戏对象
draw_text(...)            # UI元素
draw_debug_shapes()       # 调试信息
```

### 代码结构设计

**模块化绘制函数**
```
绘图层
├── draw_player_ship()      # 玩家
├── draw_enemy_small/medium/large()  # 敌机
├── draw_bullet()           # 子弹
├── draw_powerup_shield/gun()  # 道具
└── draw_stars()            # 背景
```

**精灵类层次**
```
Sprite (Pygame基类)
├── Player    # 玩家控制、武器系统
├── Enemy     # 敌机AI、重生逻辑
├── Bullet    # 子弹运动
├── Pow       # 道具掉落
├── Particle  # 粒子特效
├── Explosion # 程序化爆炸
└── ExplosionRing  # 扩散环特效
```

**配置驱动设计**
```python
ENEMY_TYPES = {
    'small': {
        'scale': (40, 30),
        'hp': 25,
        'damage': 20,
        'score': 60,
        'speedy': (4, 9)
    }
}
```
所有游戏参数集中管理，便于调整平衡性。

## 快速开始

### 环境要求

- Python 3.10 或更高版本
- Pygame 2.x

### 安装步骤

1. **克隆或下载项目**
```bash
git clone <repository-url>
cd liuzhou_game
```

2. **安装依赖**
```bash
pip install pygame
```

或使用 conda:
```bash
conda install pygame
```

3. **运行游戏**
```bash
python LiuZhou_Game.py
```

### 文件结构

```
liuzhou_game/
├── LiuZhou_Game.py       # 主程序（761行，完全自绘图形）
├── snd/                   # 音效文件夹
│   ├── pew.wav           # 射击音效
│   ├── pow4.wav          # 护盾拾取音效
│   ├── pow5.wav          # 火力提升音效
│   ├── expl3.wav         # 爆炸音效1
│   ├── expl6.wav         # 爆炸音效2
│   ├── rumble1.ogg       # 玩家死亡音效
│   └── tgfcoder-FrozenJam-SeamlessLoop.ogg  # 背景音乐
└── README.md             # 本文档
```

**注意**: 本项目不需要任何图片资源文件夹（img/），所有视觉元素均通过代码绘制。

### 游戏操作

| 按键 | 功能 |
|------|------|
| ← → | 左右移动飞机 |
| 空格 | 发射子弹 |
| F1 | 切换调试模式（显示碰撞框） |

### 调试模式

按 F1 键开启调试模式，可视化显示：
- 绿色矩形/圆形：玩家碰撞区域
- 红色矩形/圆形：敌机碰撞区域
- 蓝色矩形：子弹碰撞区域
- 黄色矩形：道具碰撞区域

调试模式帮助开发者理解碰撞判定机制，优化游戏平衡性。

## 进阶开发指南

### 自定义敌机

创建新的敌机类型非常简单：

1. **添加绘制函数**
```python
def draw_enemy_custom(width, height):
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    # 自定义绘制逻辑
    # ...
    return surf
```

2. **在配置中注册**
```python
ENEMY_TYPES['custom'] = {
    'scale': (60, 45),
    'hp': 100,
    'damage': 40,
    'score': 200,
    'speedy': (1, 3),
    'speedx': (-1, 1)
}
```

3. **更新图像加载**
```python
def load_enemy_images():
    loaded = {}
    # ... 其他敌机
    loaded['custom'] = draw_enemy_custom(*ENEMY_TYPES['custom']['scale'])
    return loaded
```

### 添加新道具类型

1. **创建绘制函数**
```python
def draw_powerup_boost(size):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    # 绘制星形、三角形等独特形状
    return surf
```

2. **扩展 Pow 类**
```python
class Pow(pygame.sprite.Sprite):
    def __init__(self, center):
        self.type = random.choice(['shield', 'gun', 'boost'])
        if self.type == 'boost':
            self.image = draw_powerup_boost(30)
```

3. **实现道具效果**
```python
# 在主循环的道具拾取逻辑中添加
if hit.type == 'boost':
    player.speed_boost()
    boost_sound.play()
```

### 修改颜色主题

所有颜色在文件开头定义，可轻松替换：

**暗色主题**
```python
# 背景星空改为深空色
STAR_LAYERS = [
    {'count': 35, 'speed': 0.6, 'color': (30, 20, 50), 'size': 1},
    # ...
]
```

**霓虹主题**
```python
# 玩家飞机改为霓虹粉
def draw_player_ship(width, height):
    # 主体色改为 (255, 20, 147)
```

### 性能调优

**降低粒子数量**
```python
spawn_particles(pos, amount=10)  # 默认20
```

**减少同屏敌机**
```python
for i in range(4):  # 默认8
    new_enemy()
```

**降低帧率**
```python
FPS = 30  # 默认60
```

### 添加新特效

**创建拖尾效果**
```python
class Trail(pygame.sprite.Sprite):
    def __init__(self, pos, color):
        # 半透明拖尾粒子
        self.alpha = 200
        self.life = 10
    
    def update(self):
        self.alpha -= 20
        self.image.set_alpha(self.alpha)
```

**在 Player.update() 中生成拖尾**
```python
if random.random() > 0.5:
    trail = Trail(self.rect.center, (255, 150, 0))
    all_sprites.add(trail)
```

## 游戏设计理念

### 视觉语言系统

本游戏通过几何形状和色彩构建了一套完整的视觉语言：

**形状语义**
- 三角形：攻击性、速度（玩家飞机）
- 圆形/椭圆：灵活、快速（小型敌机）
- 菱形：平衡、对称（中型敌机）
- 六边形：坚固、威胁（大型敌机）

**色彩语义**
- 暖色（橙、黄）：友军、道具
- 冷色（蓝）：低威胁敌军
- 红色：高威胁、危险状态

### 反馈系统设计

**视觉反馈**
- 击中敌机：粒子爆发 + 扩散环
- 玩家受伤：护盾条变色 + 碰撞粒子
- 道具拾取：音效 + UI更新

**音频反馈**
- 射击：清脆的激光音
- 爆炸：低沉的爆破音
- 道具：明快的提示音
- 死亡：震撼的隆隆声

**UI反馈**
- 护盾条颜色：实时健康状态
- 生命图标：剩余容错次数
- 得分数字：成就感累积

### 难度曲线

当前版本为固定难度，建议的难度递进方案：

**渐进式难度**
```python
# 根据分数增加敌机速度
if score > 1000:
    enemy_speed_multiplier = 1.2
elif score > 2000:
    enemy_speed_multiplier = 1.5
```

**波次系统**
```python
# 每击毁10架敌机，增加1架在场数量
enemies_on_screen = 8 + (total_kills // 10)
```

## 扩展建议

### 基础扩展

1. **最高分系统**
   - 使用 JSON 存储最高分
   - 在开始界面显示历史记录

2. **暂停功能**
   - 按 P 键暂停游戏
   - 显示半透明暂停菜单

3. **关卡系统**
   - 定义多个关卡配置
   - Boss 战设计

4. **成就系统**
   - 连杀奖励
   - 无伤通关奖励

### 中级扩展

1. **武器系统升级**
   - 多种子弹类型（散弹、激光、导弹）
   - 武器切换机制
   - 弹药系统

2. **敌机AI**
   - 追踪玩家的智能敌机
   - 编队飞行模式
   - 回避子弹行为

3. **环境危害**
   - 陨石障碍物
   - 能量墙
   - 移动平台

4. **多人模式**
   - 本地双人协作
   - 分屏显示

### 高级扩展

1. **程序化关卡生成**
   - 敌机波次算法
   - 难度曲线自动调整
   - 随机事件系统

2. **粒子编辑器**
   - 实时调整粒子参数
   - 预览效果
   - 导出配置

3. **MOD支持**
   - 外部配置文件
   - 自定义敌机/道具脚本
   - 皮肤系统

4. **网络对战**
   - Socket通信
   - 多人对战模式
   - 排行榜系统

## 常见问题

### Q: 游戏启动时找不到 snd 文件夹怎么办？
A: 确保 snd 文件夹与 LiuZhou_Game.py 在同一目录下。可以通过修改代码跳过音频加载：
```python
# 注释掉音频加载部分
# shoot_sound = pygame.mixer.Sound(...)
```

### Q: 游戏运行卡顿如何优化？
A: 尝试以下方法：
1. 降低FPS：`FPS = 30`
2. 减少粒子数量：`spawn_particles(pos, amount=10)`
3. 减少敌机数量：`for i in range(4): new_enemy()`
4. 关闭音乐：`# pygame.mixer.music.play()`

### Q: 如何调整游戏难度？
A: 修改以下参数：
```python
# 降低难度
BULLET_DAMAGE = 50  # 提高子弹伤害
player.shield = 150  # 增加初始护盾

# 提高难度
BULLET_DAMAGE = 15  # 降低子弹伤害
for i in range(12): new_enemy()  # 增加敌机数量
```

### Q: 中文显示为方块怎么办？
A: 游戏会自动查找系统中的中文字体。如果仍有问题，手动安装以下字体之一：
- Windows: 微软雅黑 (msyh.ttc)
- macOS: PingFang SC
- Linux: Noto Sans CJK SC

### Q: 如何录制游戏视频？
A: 推荐使用以下工具：
- Windows: OBS Studio
- macOS: QuickTime Player
- Linux: SimpleScreenRecorder

## 技术贡献

### 编码规范

本项目遵循以下规范：
- PEP 8 代码风格
- 函数和类使用文档字符串
- 常量全大写命名
- 类使用驼峰命名

## 参考资源

### Pygame相关
- [Pygame官方文档](https://www.pygame.org/docs/)
- [Pygame绘图教程](https://www.pygame.org/docs/tut/tom_games2.html)

### 游戏开发
- 《游戏编程模式》 - Robert Nystrom
- 《游戏设计艺术》 - Jesse Schell

### 计算机图形学
- 《计算机图形学原理及实践》
- Pygame Drawing API文档

## 许可证

本项目采用 MIT 许可证。详见 LICENSE 文件。

## 致谢

- Pygame 社区提供的优秀框架
- 音效资源来自 [freesound.org](https://freesound.org)
- 背景音乐：tgfcoder - FrozenJam

## 项目统计

- **代码行数**: 761行（主程序）
- **绘制函数**: 8个
- **精灵类**: 7个
- **特效系统**: 2个（粒子+爆炸环）
- **敌机类型**: 3种
- **道具类型**: 2种

---

**开发者**: LiuZhou  
**项目类型**: 教育/演示项目  
**技术特点**: 完全程序化图形渲染  
**适用场景**: Python游戏开发学习、图形学教学、Pygame实践
