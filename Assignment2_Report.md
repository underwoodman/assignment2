# 作业 2: 基于 TuGraph 的医疗知识图谱对话系统

## 1. TuGraph 安装与启动 (6分)

### 安装与启动
TuGraph 提供了 Docker 镜像，是目前最便捷的安装方式。
命令如下：
```bash
# 拉取镜像
docker pull tugraph/tugraph-runtime-centos7

# 启动容器
docker run -d -p 7070:7070 -p 9090:9090 -p 7687:7687 \
    --name tugraph_demo \
    tugraph/tugraph-runtime-centos7 \
    lgraph_server
```

启动成功后，可以通过浏览器访问 `http://localhost:7070` 进入可视化界面。

### 运行截图
![TuGraph 安装](images/2-安装.jpg)
![TuGraph 启动](images/2-启动2.jpg)

## 2. TuGraph 数据导入 (图谱构建) (6分)

与 Neo4j 不同，TuGraph 需要预先定义 Schema (点边类型)。

### 核心代码 (`tugraph_build.py`)

```python
# 定义 Schema
session.run("CALL db.createVertexLabel('Disease', 'name', 'name', 'STRING', false)")
session.run("CALL db.createEdgeLabel('HAS_SYMPTOM', '[[\"Disease\", \"Symptom\"]]')")

# 导入数据
query = """
MATCH (a:Disease {name: '感冒'}), (b:Symptom {name: '头痛'})
MERGE (a)-[:HAS_SYMPTOM]->(b)
"""
session.run(query)
```

脚本 `tugraph_build.py` 读取 CSV 文件，首先调用 `db.createVertexLabel` 和 `db.createEdgeLabel` 建立模型，然后循环插入节点和关系数据。

### 运行截图
![数据构建与导入](images/2-构建.jpg)

## 3. Cypher 语句 + Python 交互 (6分)

使用 `neo4j` 官方 Python 驱动库通过 Bolt 协议连接 TuGraph。

### 核心代码
```python
from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
AUTH = ("admin", "73@TuGraph")

def query_graph(cypher):
    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        with driver.session(database="default") as session:
            result = session.run(cypher)
            return [record.values()[0] for record in result]
```

### 运行截图
![Python 查询交互](images/2-查询.jpg)

## 4. 对话系统用户交互 (6分)

### 交互代码 (`tugraph_qa.py`)
结合关键词匹配与 Cypher 查询。

用户输入: "糖尿病有什么并发症"
1. 提取实体: "糖尿病"
2. 识别意图: "HAS_Complication"
3. 生成 Cypher: `MATCH (d:Disease {name: '糖尿病'})-[:HAS_Complication]->(n) RETURN n.name`
4. 执行并返回: "视网膜病变, 肾病..."

### 运行结果
```text
=== TuGraph 问答系统 ===

问题: 糖尿病有什么并发症
Executing: MATCH (d:Disease {name: '糖尿病'})-[:HAS_Complication]->(n) RETURN n.name
回答: 糖尿病 的相关信息: 视网膜病变, 糖尿病足, 肾病
```

### 运行截图
![对话系统演示](images/2-qa.jpg)

## 5. 提交 (6分)
本报告及所有代码已打包归档。
