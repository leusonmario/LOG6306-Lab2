import json
import random
import re

import pandas as pd
from langchain.chains.conversation.base import ConversationChain
from langchain.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI

import search_index
from utils.output import save_to_csv

# ENVIRONMENT CONFIGURATION
OPENAI_API_KEY = ""
LLM_MODEL = "gpt-4o-mini"
TEMPERATURE_LLM = 0.2
INPUT_ISSUES = "sample_issues_test.csv"
OUTPUT_ASSIGNMENTS = "assignment_issues.csv"

TASK_ASSIGNMENT = """"""

def get_task_assigner(task_title, task_description, previous_tasks):
    pass

def ask_llm_for_assigning_task(random_row: {str}):
    id_issue = None
    committers_for_task = None
    response = None

    llm_pick = get_task_assigner(random_row['Title'], random_row['Description'], response)

    print("\nCommitters previously collected for the task:")
    print(committers_for_task)
    print("LLM pick: " + str(llm_pick))

    print("\nRow Index:")
    print(random_row)

    llm_first = None
    try:
        match = re.search(r'```json\s*(\{.*?\})\s*```', llm_pick, re.DOTALL)
        if match:
            json_text = match.group(1)
        else:
            json_text = llm_pick

        reasoning = json.loads(json_text)
        llm_first = reasoning["1"]["developer"]
    except Exception as e:
        print(e)

    save_to_csv(OUTPUT_ASSIGNMENTS, id_issue, committers_for_task, llm_first, llm_pick)

if __name__ == "__main__":
    df = pd.read_csv(INPUT_ISSUES)
    random_index = random.randint(4, 8)
    random_row = df.iloc[random_index]
    ask_llm_for_assigning_task(random_row)