# Widget To-Do 桌面小组件

一个基于 Python Tkinter 的 Windows 桌面待办小组件，支持开机自启动、任务添加/完成/删除及清理已完成任务。

## 功能特点

- 小巧的置顶窗口，随时查看任务
- 输入框快速添加待办事项
- 双击或按钮切换任务完成状态，完成任务会显示删除线
- 删除选中任务或一键清除所有已完成任务
- 将数据存储在 `%APPDATA%\\WidgetToDo\\tasks.json` 中，自动保持内容
- 通过脚本一键写入/移除 Windows 自启动项

## 环境准备

- Windows 10/11
- Python 3.10 及以上版本

无需额外第三方依赖，可直接使用系统自带的 Tkinter。

## 使用方法

1. 克隆或下载本项目：
   ```powershell
   git clone <your-repo-url>
   cd Widget
   ```
2. 运行桌面小组件：
   ```powershell
   python -m widget.app
   ```

启动后窗口会保持置顶，可通过顶部输入框添加任务：

- 按 **Enter** 或点击 **Add** 按钮添加任务。
- 选中任务后点击 **Toggle Complete** 按钮或双击任务切换完成状态。
- 点击 **Delete** 删除选中任务，点击 **Clear Completed** 清除所有已完成任务。

## 开机自启动

项目提供 `autostart.py` 脚本向注册表写入/删除自启动项，路径位于
`HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run`。

> ⚠️ 请确保以当前用户身份执行命令，不需要管理员权限。

### 添加自启动

```powershell
python autostart.py --install
```

### 移除自启动

```powershell
python autostart.py --remove
```

## 数据文件位置

任务数据会保存在：

- `%APPDATA%\WidgetToDo\tasks.json`

如果环境变量 `APPDATA` 不存在，则回退至用户主目录下的 `WidgetToDo` 文件夹。

## 自定义

可以按需修改 `widget/app.py` 中的窗口尺寸（`DEFAULT_WIDTH`、`DEFAULT_HEIGHT`）或字体样式以适配自己的桌面布局。
