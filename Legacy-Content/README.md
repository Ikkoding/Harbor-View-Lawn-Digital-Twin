# 原版 UE 内容归档

这里按类别保存原版关卡及其资产。每个编号目录最多 400 个文件。2040 关卡位于 `HarborViewLawn/Content/HarborViewLawn_2040`。原版的包引用采用平铺的 `/Game` 路径，如需打开原版，请在单独的工作副本中从仓库根目录运行以下 PowerShell 命令。需要 Git LFS 远端存在对应的历史二进制对象。

```powershell
git lfs pull --include="Legacy-Content/**"
Get-ChildItem -LiteralPath Legacy-Content -Recurse -File |
    Where-Object { $_.Extension -in '.uasset', '.umap' } |
    Copy-Item -Destination HarborViewLawn/Content
```

[全部文件的分类索引](../Content-Catalog/README.md)
