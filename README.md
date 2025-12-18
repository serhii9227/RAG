## Math Tutor

### Introduction

In this project was created the RAG with OpenAI LLM. It was elaborated a few scripts in order to implement given project.

 - read_book.py - read pdf book "/10-klas-matematika-merzljak-2018.pdf" by gpt-4o model and get file "10_klas.md"

 - split_book.py - split book into 2 parts: main part('10_klas_edited') and answer part('answers.md')
 - create_emb_db.py - chunkking book by RecursiveSplitter, create embeddding and database in Chroma
 - experiments.ipynb - it was experiment with a few querys.
 - evaluation.ipynb - was made evaluation of RAG
 - app.py - RAG in UI mode
 - prompts.py - set of prompts for RAG


### Steps

1. Get "10_klas.md"
2. Chunking by Recursive Splitting
3. Get embeddings of chunks and database
4. Construct the RAG: 
     - create prompt that classify the type of task: generate the task, answer the task, explain the task
     - depends on what type of task was used one of this prompts: PROMPT_TYPE_A (solve the task), PROMPT_TYPE_B (explain the task) and PROMPT_TYPE_C(generate the task)
     - got the answer
5. Evaluation step:
    - get tasks from book
    - get true answers from book
    - generate answers from book
    - detect the math topic of query
    - compare generated answer and true answer and evaluate the score
    - calculate accuracy of system
    - get the evaluation_result.csv
6. Created UI mode by means streamlit application

## Results
1. Was understood how works LLM API
2. Created RAG system and was applied Router Chain
3. Average accuracy at evaluetion step 0.67
