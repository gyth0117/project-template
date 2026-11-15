# Tools

## daily-maintenance.ps1

扫描最近 `N` 小时修改的 Markdown，生成维护任务，并可调用 GitHub Copilot CLI
执行分类、字段填充、双链和索引更新。

仅生成任务：

```powershell
.\daily-maintenance.ps1 -Vault <VaultRoot>
```

调用 Copilot 并提交 Markdown：

```powershell
.\daily-maintenance.ps1 -Vault <VaultRoot> -RunCopilot -Commit
```

定时任务使用同一命令。脚本默认只处理最近 24 小时，不移动 `00`～`09` 中的文件。
