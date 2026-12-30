# 上传到 GitHub 的具体步骤

当前电脑没有检测到命令行 Git。最简单的方式是安装 **GitHub Desktop**，不需要记命令；如果老师要求用 Git 命令行，也可以按第二部分操作。

## 方式一：GitHub Desktop（推荐）

1. 打开 GitHub 官网并登录：<https://github.com>。
2. 安装 GitHub Desktop：<https://desktop.github.com/>。
3. 打开 GitHub Desktop，选择 **File → Add Local Repository**。
4. 选择这个文件夹：

   ```text
   C:\Users\34018\Doubao\chats\2026-12-18\new-chat\msci-onshore-event-study
   ```

5. 如果提示不是 Git 仓库，点击 **create a repository**；名称建议填 `msci-onshore-event-study`，描述可填“MSCI 中国 A 股在岸指数纳入效应事件研究”。
6. 首次提交信息填：

   ```text
   docs: 上传研究计划、模拟数据、事件研究代码与MSCI政策原文
   ```

7. 点击 **Commit to main**，再点击 **Publish repository**。
8. 建议选择 **Private（私有仓库）**。如果老师要求公开，再切换为 Public。
9. 发布后，把仓库地址发到老师的表格或群里，例如：

   ```text
   https://github.com/你的用户名/msci-onshore-event-study
   ```

上传前在 GitHub Desktop 的 Changes 列表里检查：

- 不应该出现 `data/csmar/` 下的真实 CSMAR 数据；
- 不应该出现 `.dta`、`.xlsx`、`.zip` 等大文件；
- 可以看到 `data/mock/` 下的三个模拟 CSV；
- `docs/研究计划_谢雨嫣_202421130226.docx` 已包含。

## 方式二：命令行 Git

安装 Git for Windows：<https://git-scm.com/download/win>。安装后重新打开终端，执行：

```powershell
cd C:\Users\34018\Doubao\chats\2026-12-18\new-chat\msci-onshore-event-study

git init -b main
git config user.name "谢雨嫣"
git config user.email "你的GitHub邮箱"

git add .
git status --short
git commit -m "docs: 上传研究计划、模拟数据、事件研究代码与MSCI政策原文"
```

在 GitHub 网页新建一个空仓库，不要勾选 README、`.gitignore` 或 license，然后执行：

```powershell
git remote add origin https://github.com/你的用户名/msci-onshore-event-study.git
git push -u origin main
```

如果远程仓库已经初始化过 README，先执行：

```powershell
git pull origin main --allow-unrelated-histories
git push -u origin main
```

## 后续更新

真实数据跑完、生成结果表和图后，只要更新这些文件并提交：

```powershell
git add results figures docs code
git commit -m "results: 加入真实数据事件研究结果与稳健性检验"
git push
```

如果某个真实数据文件已经被 Git 跟踪过，仅靠 `.gitignore` 不会停止跟踪，需要先从索引移除，但不要删除本地文件：

```powershell
git rm --cached data/csmar/具体文件.dta
git commit -m "chore: 移除误提交的商业数据库数据"
git push
```

## 不要上传的内容

- CSMAR、Wind、CSMAR 衍生表、原始 `.dta`/`.xlsx`/`.csv.gz`；
- 包含账号、密码、学校数据库 token、个人身份信息的日志；
- 受版权限制且不允许公开传播的期刊 PDF 全文；
- 提交压缩包里的旧 Word 临时文件 `~$...docx`。

MSCI 公开的审议公告和逐只名单可以保留；若 GitHub 仓库设为公开，仍建议保留来源链接和下载日期。
