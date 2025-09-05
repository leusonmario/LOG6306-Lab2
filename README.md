# LOG6306-Lab2

**Course:** LOG6306 – Patrons pour la Compréhension de Programme  
**Assignment:** Lab 2 – Exploring LLMs and RAG for Task Assignment  
**Author:** Leuson Da Silva  

---

## Overview

This repository contains **Lab 2** for the LOG6306 course. It focuses on applying **Large Language Models (LLMs)** and **Retrieval-Augmented Generation (RAG)** to task assignment in software engineering.  

In this lab, students will:  

- Mine GitHub information (issues, comments, committers).  
- Build and manage an **Elasticsearch index** using embeddings.  
- Retrieve related issues for new tasks using similarity-based search.  
- Extend retrieval with additional information (e.g., descriptions, comments).  
- Integrate LLMs with RAG to recommend and rank developers for tasks.  
- Compare index-based retrieval with LLM-guided task assignment.  

---

## Getting Started

### Prerequisites

- **Python 3.x**  
- **Elasticsearch** (download and install from [Elastic](https://www.elastic.co/downloads/elasticsearch))  
- A GitHub Personal Access Token (classic) for API usage.  
- (Optional) Create and activate a virtual environment:  
  ```bash
  python3 -m venv venv
  source venv/bin/activate  # On Windows: venv\Scripts\activate
