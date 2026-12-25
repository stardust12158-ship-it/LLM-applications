# W3　字面匹配与语义检索对照

基于课堂示例，比较同一句问题的向量近邻和字面包含。内置短文本仅供检索演示，不作为论文引用。发布版默认内存运行，避免依赖他人的数据库路径。

~~~powershell
py -3.12 -m pip install chromadb sentence-transformers
py -3.12 -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
py -3.12 tools/rag-demo/rag_demo.py "数字技术加剧了什么样的不平等？"
~~~

首次准备模型需要网络和本地磁盘，已有缓存可跳过第二行。脚本本身离线读取。测试时字面匹配为 0，语义检索返回 3 条。第一条谈算法控制，第二条更贴近数字鸿沟，说明排名仍需阅读判断。

可选 `--persist` 在当前工作目录建立 rag_chroma_db。请在单独目录测试，避免复用其他项目的集合。持久化在原 Windows 环境遇到数据库打开错误，公开版只验收内存模式。

[返回工具目录](../../README.md) · [查看完整研究流程](../../docs/workflow.md)
