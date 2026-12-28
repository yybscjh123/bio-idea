# 参与 bio-idea

可以用中文或英文提交反馈。先检索[现有问题](https://github.com/yybscjh123/bio-idea/issues)，再用[问题表单](https://github.com/yybscjh123/bio-idea/issues/new/choose)说明如何复现。建议附上公开的 DOI、GSE 编号或查询词，使用的模块和 Python 版本。有改进建议也可直接[写下使用场景](https://github.com/yybscjh123/bio-idea/issues/new)。

请勿上传未发表的研究想法、患者记录、API 密钥或带令牌的请求地址。

## 本地检查

在仓库根目录执行。Python 3.11+。下面两项可离线执行，不会查询外部数据库。

```sh
python3 .github/check_docs.py
python3 scripts/bio.py check
python3 -m unittest discover -s tests
```

## 提交改动

从 `main` 新建分支，每次集中解决一个问题。用一条公开记录说明修改前后的差异。涉及去重时保留来源，涉及内置模块时同步更新来源说明和校验清单。

请在 Pull Request 中列出实际运行的命令、结果和尚未验证的环境。涉及使用方式时同步更新[项目说明](../README.md)，涉及第三方材料时保留署名和许可。
