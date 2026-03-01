import sys
print(f"Python version: {sys.version}")
try:
    import pygame
    print(f"Pygame version: {pygame.version.ver}")
    print("环境配置成功！")
except ImportError:
    print("Pygame未安装。请运行: pip install pygame")
    sys.exit(1)
# 测试游戏初始化
try:
    pygame.init()
    pygame.quit()
    print("Pygame测试通过。")
except Exception as e:
    print(f"Pygame测试失败: {e}")
