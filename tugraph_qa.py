from neo4j import GraphDatabase
import pandas as pd

class TuGraphQASystem:
    def __init__(self, uri, auth):
        self.driver = GraphDatabase.driver(uri, auth=auth)
        self.load_entities()
        
    def load_entities(self):
        try:
            df = pd.read_csv('disease3.csv', encoding='utf-8')
        except:
            df = pd.read_csv('disease3.csv', encoding='gbk')
        self.disease_names = set(df.iloc[:, 0].astype(str).tolist()) # Disease names
        print(f"Loaded {len(self.disease_names)} disease entities.")

    def close(self):
        self.driver.close()

    def get_intent_and_entity(self, question):
        found_entity = None
        for disease in self.disease_names:
            if disease in question:
                found_entity = disease
                break 
        
        intent = None
        intent_map = {
            "HAS_SYMPTOM": ['症状', '表象', '表现'],
            "HAS_Drug": ['药', '药品', '用药'],
            "HAS_Complication": ['并发症', '并发'],
            "HAS_Treatment": ['治疗', '治法'],
            "NEED_Money": ['钱', '费用'],
            "Cure_Period": ['周期', '时间']
        }
        
        for key, keywords in intent_map.items():
            for kw in keywords:
                if kw in question:
                    intent = key
                    break
        
        return intent, found_entity

    def query_graph(self, cypher):
        with self.driver.session(database="default") as session:
            result = session.run(cypher)
            return [record.values()[0] for record in result]

    def answer_question(self, question):
        intent, entity = self.get_intent_and_entity(question)
        
        if not entity: return "未找到疾病名称。"
        if not intent: return "未理解查询意图 (症状/药品/并发症等)。"
        
        cypher = f"MATCH (d:Disease {{name: '{entity}'}})-[:{intent}]->(n) RETURN n.name"
        print(f"Executing: {cypher}")
        
        try:
            answers = self.query_graph(cypher)
            if not answers:
                return "知识库中未找到答案。"
            return f"{entity} 的相关信息: " + ", ".join(answers)
        except Exception as e:
            return f"查询错误: {e}"

if __name__ == "__main__":
    qa = TuGraphQASystem("bolt://localhost:7687", ("admin", "73@TuGraph"))
    print("=== TuGraph 问答系统 (输入 exit 退出) ===")
    while True:
        q = input("\n问题: ")
        if q == "exit": break
        print("回答:", qa.answer_question(q))
    qa.close()
