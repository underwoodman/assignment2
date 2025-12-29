from neo4j import GraphDatabase
import pandas as pd

# TuGraph Connection Details
URI = "bolt://localhost:7687"
AUTH = ("admin", "73@TuGraph")

def create_tugraph_schema_and_data():
    try:
        df = pd.read_csv('disease3.csv', encoding='utf-8')
    except:
        df = pd.read_csv('disease3.csv', encoding='gbk')

    node_labels = [
        "Disease", "Alias", "Part", "Age", "Infection", "Insurance",
        "Department", "Checklist", "Symptom", "Complication",
        "Treatment", "Drug", "Period", "Rate", "Money"
    ]
    
    edge_types = [
        "HAS_ALIAS", "IS_OF_PART", "IS_OF_AGE", "IS_INFECTIOUS", "In_Insurance",
        "IS_OF_Department", "HAS_Checklist", "HAS_SYMPTOM", "HAS_Complication",
        "HAS_Treatment", "HAS_Drug", "Cure_Period", "Cure_Rate", "NEED_Money"
    ]

    with GraphDatabase.driver(URI, auth=AUTH) as driver:
        with driver.session(database="default") as session:
            # 1. Clear Database (Depends on TuGraph version, sometimes detach delete works)
            try:
                session.run("MATCH (n) DETACH DELETE n")
            except Exception as e:
                print(f"Warning clearing DB: {e}")

            # 2. Define Schema
            # TuGraph requires explicit schema definition
            # Note: This might fail if labels already exist, ignore errors for simplified script
            
            for label in node_labels:
                try:
                    # Syntax: createVertexLabel(label, primary_key, col1, type1, is_optional1...)
                    # We assume all have a 'name' string field as primary key
                    cmd = f"CALL db.createVertexLabel('{label}', 'name', 'name', 'STRING', false)"
                    session.run(cmd)
                    print(f"Created Vertex Label: {label}")
                except Exception as e:
                    print(f"Schema {label} might exist: {e}")

            for i, edge in enumerate(edge_types):
                try:
                    # Syntax: createEdgeLabel(label, [[src, dst]])
                    # Disease is always source
                    target = node_labels[i+1] # node_labels[0] is Disease
                    constraints = f'[["Disease", "{target}"]]'
                    cmd = f"CALL db.createEdgeLabel('{edge}', '{constraints}')"
                    session.run(cmd)
                    print(f"Created Edge Label: {edge}")
                except Exception as e:
                    print(f"Edge Schema {edge} might exist: {e}")
            
            # 3. Import Data
            print("Importing Data points...")
            for i in range(len(df)):
                disease_name = str(df.iloc[i, 0]).strip()
                # Create Disease Node
                # TuGraph uses merge/create similar to Cypher but strict schema
                session.run(f"MERGE (n:Disease {{name: '{disease_name}'}})")
                
                for k in range(1, 14):
                    cell_value = str(df.iloc[i, k])
                    if cell_value == 'nan': continue
                    
                    values = cell_value.split()
                    target_label = node_labels[k] # Offset check: k=1 -> Alias (index 1 in list)
                    rel_type = edge_types[k-1]
                    
                    for val in values:
                        val = val.strip()
                        if not val: continue
                        
                        # Create Target Node
                        session.run(f"MERGE (n:{target_label} {{name: '{val}'}})")
                        
                        # Create Edge
                        # MERGE (a)-[r:TYPE]->(b)
                        query = f"""
                        MATCH (a:Disease {{name: '{disease_name}'}}), (b:{target_label} {{name: '{val}'}})
                        MERGE (a)-[:{rel_type}]->(b)
                        """
                        session.run(query)
                
                if i % 5 == 0:
                    print(f"Processed {i} rows")

if __name__ == "__main__":
    create_tugraph_schema_and_data()
