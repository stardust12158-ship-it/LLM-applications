import argparse
import os
from pathlib import Path
import sys
from time import perf_counter


DEFAULT_QUERY = "数字技术加剧了什么样的不平等？"
MINILM = "all-MiniLM-L6-v2"
BGE = "BAAI/bge-small-zh-v1.5"

DOCUMENTS = [
    (
        "布迪厄", "文化资本与社会再生产", "1986",
        "布迪厄将文化资本分为三种形态：身体化的文化资本（如教养、品味）、客体化的文化资本（如艺术品、书籍）、制度化的文化资本（如学历证书）。文化资本通过家庭教育传递，是阶层再生产的重要机制。",
    ),
    (
        "van Dijk", "数字鸿沟的深层结构", "2020",
        "数字鸿沟不仅指接入差距，更包括使用技能、信息素养和内容创造能力的差异。老年人、低收入群体和农村居民在数字技能方面显著落后，这加剧了既有的社会不平等。",
    ),
    (
        "Granovetter", "弱关系的力量", "1973",
        "社会资本理论认为，个人的社会网络中蕴含的资源可以转化为经济收益和职业机会。弱关系（ acquaintances）比强关系（亲密朋友）更能提供非重复性信息，因此在求职中更有价值。",
    ),
    (
        "陈龙", "算法控制与劳动异化", "2023",
        "平台经济通过算法管理重新定义了劳动关系。外卖骑手虽然名义上是独立承包人，但平台通过派单算法、评分系统和时间监控实施着比传统雇主更精细的控制。",
    ),
    (
        "Ignatow", "数字时代的文化资本", "2017",
        "数字素养已成为新型文化资本。掌握数字工具的能力不仅影响就业前景，还塑造了个人在公共领域的表达能力和参与能力，形成新的社会区隔。",
    ),
]


def search(collection, embedder, query):
    print(f"\n检索问题：{query}")
    query_embedding = embedder.encode(query).tolist()
    results = collection.query(query_embeddings=[query_embedding], n_results=3)
    print("语义检索前 3 条（距离越小越接近）：")
    for rank, (text, meta, distance) in enumerate(
        zip(results["documents"][0], results["metadatas"][0], results["distances"][0]),
        start=1,
    ):
        print(f"{rank}. 《{meta['title']}》 {meta['author']}（{meta['year']}），距离 {distance:.4f}")
        print(f"   {text[:80]}")

    literal = collection.query(
        query_embeddings=[query_embedding],
        where_document={"$contains": query},
        n_results=3,
    )
    print(f"字面包含 {query!r} 的结果（{len(literal['ids'][0])} 条）：")
    for text, meta in zip(literal["documents"][0], literal["metadatas"][0]):
        print(f"- 《{meta['title']}》 {meta['author']}（{meta['year']}）：{text[:60]}")
    if not literal["ids"][0]:
        print("  无匹配。")


def main(query, model, persist):
    os.environ["HF_HUB_OFFLINE"] = "1"
    import chromadb
    from chromadb.config import Settings
    from sentence_transformers import SentenceTransformer

    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
    model_cache = Path.home() / ".cache" / "huggingface" / "hub"

    start = perf_counter()
    print(f"从共享缓存离线加载模型 {model}…", flush=True)
    embedder = SentenceTransformer(model, cache_folder=str(model_cache), local_files_only=True)
    print(f"模型加载耗时 {perf_counter() - start:.2f} 秒")

    settings = Settings(anonymized_telemetry=False)
    if persist:
        client = chromadb.PersistentClient(path="rag_chroma_db", settings=settings)
    else:
        client = chromadb.EphemeralClient(settings=settings)
    collection_name = "literature" if model == MINILM else "literature_bge_small_zh"
    collection = client.get_or_create_collection(collection_name, embedding_function=None)
    count = collection.count()
    rebuild = False
    if count and query is None:
        try:
            answer = input(f"向量库已存在（{count} 条）。回车复用，输入 r 重建当前模型的集合：")
        except EOFError:
            return
        rebuild = answer.strip().lower() == "r"
    if rebuild or count == 0:
        texts = [text for _, _, _, text in DOCUMENTS]
        vectors = embedder.encode(texts)
        if rebuild:
            client.delete_collection(collection_name)
            collection = client.create_collection(collection_name, embedding_function=None)
        collection.add(
            ids=[f"doc_{i}" for i in range(len(DOCUMENTS))],
            documents=texts,
            metadatas=[
                {"author": author, "title": title, "year": year}
                for author, title, year, _ in DOCUMENTS
            ],
            embeddings=vectors.tolist(),
        )
        action = "重建并写入" if rebuild else "首次写入"
        print(f"{action} {collection.count()} 条讲义示例文本，向量维度 {vectors.shape[1]}")
    else:
        print(f"复用已保存的 {collection.count()} 条示例文本")

    if query is not None:
        search(collection, embedder, query or DEFAULT_QUERY)
        return

    first = True
    while True:
        hint = "回车使用默认问题" if first else "回车退出"
        try:
            query = input(f"\n检索问题（{hint}）：").strip()
        except EOFError:
            break
        if not query and not first:
            break
        search(collection, embedder, query or DEFAULT_QUERY)
        first = False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="用讲义示例对比语义检索和字面包含检索。")
    parser.add_argument("query", nargs="?", help="单次检索的问题。省略时进入交互模式。")
    parser.add_argument("--model", choices=(MINILM, BGE), default=MINILM)
    parser.add_argument("--persist", action="store_true", help="在当前工作目录持久保存示例索引")
    args = parser.parse_args()
    main(args.query, args.model, args.persist)
