import win32api, win32con
import tkinter as tk
from tkinter import ttk

# 记录原始显示设置（备用，防止切换失败时回滚）
original_mode = win32api.EnumDisplaySettings(None, 0)

# 获取显示器支持的所有分辨率和刷新率（去重+仅保留每个分辨率的最高刷新率）
def get_supported_modes():
    modes = []
    idx = 0
    # 用字典存储：key=（宽，高），value=该分辨率下的最高刷新率
    resolution_max_refresh = {}
    
    while True:
        try:
            mode = win32api.EnumDisplaySettings(None, idx)
            resolution_key = (mode.PelsWidth, mode.PelsHeight)  # 分辨率作为分组key
            refresh_rate = mode.DisplayFrequency  # 当前刷新率
            
            # 如果该分辨率还没记录，或当前刷新率更高，则更新最高刷新率
            if resolution_key not in resolution_max_refresh or refresh_rate > resolution_max_refresh[resolution_key]:
                resolution_max_refresh[resolution_key] = refresh_rate
            
            idx += 1
        except:
            break
    
    # 转换为列表格式（宽，高，最高刷新率），并按分辨率从高到低排序（修改点1）
    for (w, h), r in resolution_max_refresh.items():
        modes.append((w, h, r))
    
    # 按分辨率像素总数排序（从大到小），让高分辨率排在前面
    modes.sort(key=lambda x: x[0] * x[1], reverse=True)
    return modes

supported_modes = get_supported_modes()
# 格式化下拉菜单选项
mode_options = [f"{w}×{h}  {r}Hz" for w, h, r in supported_modes]

# 筛选电脑支持的最高分辨率+对应最高刷新率（核心功能）
def get_highest_resolution_refresh():
    if not supported_modes:
        return (original_mode.PelsWidth, original_mode.PelsHeight, original_mode.DisplayFrequency)
    # 由于已经按从高到低排序，第一个就是最高分辨率（无需再次排序）
    highest_mode = supported_modes[0]
    return highest_mode

# 应用选中的显示设置
def apply_selected_mode():
    if not combo.get():
        return
    selected = combo.get()
    w = int(selected.split("×")[0])
    h = int(selected.split("×")[1].split()[0])
    r = int(selected.split()[1].replace("Hz", ""))
    
    devmode = win32api.EnumDisplaySettings(None, 0)
    devmode.PelsWidth = w
    devmode.PelsHeight = h
    devmode.DisplayFrequency = r
    # 应用设置（添加错误处理）
    try:
        result = win32api.ChangeDisplaySettings(devmode, 0)
        if result == win32con.DISP_CHANGE_SUCCESSFUL:
            tk.messagebox.showinfo("成功", f"已应用设置：{w}×{h} {r}Hz")
        else:
            tk.messagebox.showwarning("警告", "该分辨率设置失败，请选择其他选项！")
    except Exception as e:
        tk.messagebox.showerror("错误", f"设置失败：{str(e)}")

# 切换到电脑最高分辨率+最高刷新率（修改后的核心功能）
def switch_to_highest_mode():
    w, h, r = get_highest_resolution_refresh()
    devmode = win32api.EnumDisplaySettings(None, 0)
    devmode.PelsWidth = w
    devmode.PelsHeight = h
    devmode.DisplayFrequency = r
    
    try:
        result = win32api.ChangeDisplaySettings(devmode, 0)
        if result == win32con.DISP_CHANGE_SUCCESSFUL:
            tk.messagebox.showinfo("成功", f"已切换到最高配置：{w}×{h} {r}Hz")
            # 同步更新下拉菜单选中状态
            target_option = f"{w}×{h}  {r}Hz"
            if target_option in mode_options:
                combo.current(mode_options.index(target_option))
        else:
            tk.messagebox.showwarning("警告", "切换最高配置失败，请重试！")
    except Exception as e:
        tk.messagebox.showerror("错误", f"切换失败：{str(e)}")

# 构建GUI界面
root = tk.Tk()
root.title("分辨率刷新率选择器（最高配置优先）")
root.geometry("350x180")

# 让窗口显示在屏幕正中间（修改点2）
def center_window(window):
    # 获取屏幕宽度和高度
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    # 获取窗口宽度和高度（从geometry字符串中解析）
    window_width = 350
    window_height = 180
    # 计算窗口左上角坐标
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    # 设置窗口位置
    window.geometry(f"{window_width}x{window_height}+{x}+{y}")

# 调用居中函数
center_window(root)

# 分辨率下拉菜单
ttk.Label(root, text="选择显示参数（仅最高刷新率）：").pack(pady=10)
combo = ttk.Combobox(root, values=mode_options, width=20)
combo.current(0)  # 默认选中第一个（现在是最高分辨率）
combo.pack(pady=5)

# 功能按钮（修改按钮文本和绑定函数）
ttk.Button(root, text="应用设置", command=apply_selected_mode).pack(pady=8)
ttk.Button(root, text="切换到最高配置", command=switch_to_highest_mode, style="Accent.TButton").pack(pady=5)

root.mainloop()
