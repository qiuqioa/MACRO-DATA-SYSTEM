# GitHub 使用说明

用户自行创建 GitHub 仓库，并自行通过 `gh auth login` 或 SSH 登录 GitHub。不要在代码中保存 GitHub token、账号密码或 cookie。

示例：

```bash
git init
git add .
git commit -m "init macro data system framework"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```
