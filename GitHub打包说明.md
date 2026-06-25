# 使用 GitHub Actions 自动打包 Windows 版本

## 🌟 简介

不需要 Windows 电脑！只需要把代码推送到 GitHub，它会自动帮你打包好 Windows exe 文件！

---

## 📝 步骤

### 1. 创建 GitHub 仓库

1. 访问 https://github.com/new
2. 创建一个新仓库（可以设为私有）
3. 不需要初始化 README、.gitignore 等

### 2. 初始化 Git 并推送

在你的 Mac 终端中执行：

```bash
# 进入项目目录
cd /Users/q/psql_report_tool

# 初始化 Git
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit"

# 关联到你的 GitHub 仓库（替换下面的地址）
git remote add origin https://github.com/你的用户名/你的仓库名.git

# 推送到 GitHub
git branch -M main
git push -u origin main
```

### 3. 等待自动打包

推送成功后：

1. 打开你的 GitHub 仓库页面
2. 点击顶部的 **"Actions"** 标签
3. 你会看到一个正在运行的 workflow，名字叫 "Build Windows Executable"
4. 等待几分钟（通常 3-5 分钟）

### 4. 下载打包好的文件

打包完成后：

1. 在 Actions 页面点击这个 workflow
2. 在页面底部，你会看到 **"Artifacts"** 区域
3. 点击 **"PSQL报表工具-Windows"** 下载
4. 解压后就得到 `PSQL报表工具.exe` 了！

---

## 🎯 手动触发打包

如果你想再次打包（不需要推送代码）：

1. 进入 Actions 页面
2. 点击左侧的 **"Build Windows Executable"**
3. 点击右侧的 **"Run workflow"** 按钮
4. 点击绿色的 **"Run workflow"** 确认

---

## 📁 说明

- 使用 Python 3.9 打包（完美支持 Windows 7）
- 打包产物会在 GitHub 保留 30 天
- 每次推送代码都会自动打包
- 完全免费！

---

## ⚠️ 常见问题

**Q: 打包失败了怎么办？**
A: 在 Actions 页面点击失败的 workflow，可以查看详细的错误日志。

**Q: 可以同时打包多个版本吗？**
A: 可以，不过当前配置只打包 Windows 版本。

**Q: 我想修改代码后重新打包？**
A: 提交并推送代码，GitHub 会自动重新打包。
