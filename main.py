import sys
import os

# 处理打包后的路径问题
if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
else:
    base_path = os.path.dirname(__file__)

sys.path.insert(0, os.path.join(base_path, 'src'))

from ui.main_window import main

if __name__ == "__main__":
    main()
