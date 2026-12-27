\# Enterprise Email Threat Research using Agentic AI



An AI-powered email investigation and classification system

using LangGraph, Retrieval-Augmented Generation (RAG),

Model Context Protocol (MCP), and a local Large Language Model.



\## 1. Problem Statement



Enterprise security teams receive large volumes of suspicious

emails that require investigation and classification.



Manual email analysis is time-consuming and requires expertise

in phishing detection, spam identification, sender analysis,

URL investigation, and threat research.



This project demonstrates how Agentic AI can assist email

threat researchers by automating parts of the investigation

and classification process.



\## 2. Project Objectives



\- Automate email content investigation.

\- Classify emails as Phishing, Spam, or Legitimate.

\- Identify email threat subcategories.

\- Retrieve historical analyst-verified research using RAG.

\- Execute investigation tools through MCP.

\- Demonstrate LLM-based function calling.

\- Orchestrate investigations using LangGraph.

\- Validate structured AI-generated verdicts.

\- Route unsuccessful investigations to manual review.

\- Provide an interactive Streamlit dashboard.

\- Operate locally without paid LLM APIs.



\## 3. Solution Overview



The application combines a local LLM, historical email research,

classification knowledge, and cybersecurity investigation tools.



LangGraph manages the investigation workflow, shared state,

conditional routing, classification retries, and manual review.



The system produces a structured verdict containing a summary,

classification category, subcategory, and three classification

scores totaling 100.



\## 4. Architecture



```mermaid

flowchart TD

&#x20;   A\[Streamlit Email Input] --> B\[Email Preprocessing]

&#x20;   B --> C{Valid Input?}

&#x20;   C -->|No| M\[Manual Review]

&#x20;   C -->|Yes| D\[RAG Retrieval]

&#x20;   D <--> E\[(ChromaDB)]

&#x20;   D --> F\[MCP Investigation]

&#x20;   F --> G\[LLM Classification]

&#x20;   G --> H\[Output Validation]

&#x20;   H --> I{Valid Verdict?}

&#x20;   I -->|Yes| J\[Final Verdict]

&#x20;   I -->|No| K{Retry Available?}

&#x20;   K -->|Yes| G

&#x20;   K -->|No| M

&#x20;   J --> L\[Streamlit Dashboard]

&#x20;   M --> L

&#x20;   D -. Execution failure .-> M

&#x20;   F -. Execution failure .-> M

&#x20;   G -. Execution failure .-> M

```



\### MCP Investigation



The MCP investigation stage includes:



\- LLM-based tool selection.

\- Validation of model-requested tool calls.

\- Sender identity analysis.

\- URL extraction.

\- URL structural analysis.

\- Mandatory investigation checks.

\- Deterministic fallback when model tool selection fails.



\## 5. Technology Stack



| Technology | Purpose |

|---|---|

| Python | Application development |

| LangGraph | Agentic workflow orchestration |

| Ollama | Local LLM execution |

| Qwen2.5:3B | Classification and function calling |

| ChromaDB | Persistent vector database |

| all-MiniLM-L6-v2 | Text embeddings |

| MCP | Investigation tool integration |

| Pydantic | Structured output validation |

| Streamlit | Interactive dashboard |

| Pandas | Dataset processing |

| Scikit-learn | Performance evaluation |

| python-dotenv | Environment configuration |

| Python Logging | Workflow monitoring |



\## 6. Agentic AI Capabilities



\### State Management



A shared investigation state maintains email content,

retrieved research, MCP findings, classification attempts,

workflow status, errors, and execution history.



\### Conditional Routing



LangGraph routes investigations based on input validity,

execution failures, output validation, and retry availability.



\### Function Calling



The local LLM can request supported investigation tools.

The application validates these requests before executing

the corresponding MCP tools.



\### Error Handling



Invalid inputs, execution failures, and unsuccessful

classification attempts can be routed to manual review.



\### Structured Output



Pydantic and application-level validation verify:



\- Score ranges between 0 and 100.

\- Total classification score equals 100.

\- Category corresponds to the highest score.

\- No tied winning categories.

\- Subcategory belongs to the approved taxonomy.



\## 7. RAG Implementation



The application uses two ChromaDB collections.



\### email\_research



Contains analyst-verified historical email research,

classification labels, and analyst reasoning.



\### spam\_knowledge



Contains classification definitions, threat indicators,

and the approved email research taxonomy.



Relevant documents are retrieved using semantic similarity

and supplied to the LLM during investigation.



\## 8. Project Structure



```text

spam-research-agent/

|

|-- app.py

|-- agent.py

|-- agent\_state.py

|-- agent\_nodes.py

|-- agent\_workflow.py

|-- agent\_tools.py

|-- mcp\_client.py

|-- mcp\_server.py

|-- combined\_rag.py

|-- build\_rag.py

|-- build\_knowledge.py

|-- create\_demo\_data.py

|-- config.py

|-- project\_logging.py

|-- evaluate.py

|-- test\_function\_calling.py

|-- requirements.txt

|-- README.md

|-- .env.example

|-- .gitignore

|

|-- prompts/

|   |-- system\_prompt.txt

|

|-- skills/

|   |-- email-research/

|       |-- SKILL.md

|

|-- data/

|   |-- knowledge.json

|   |-- demo/

|   |   |-- historical\_cases.csv

|   |   |-- sample\_emails/

|   |-- evaluation/

|

|-- docs/

```



Additional dataset preparation, annotation, and testing

scripts may also be included.



\## 9. System Requirements



\- Python 3.11

\- Windows or another compatible operating system

\- Conda or a Python virtual environment

\- Ollama installed locally

\- 8 GB RAM (development environment)

\- Internet access for initial dependency and model downloads



No paid LLM API key is required.



\## 10. Installation



\### Create the Python environment



```cmd

conda create -n spam-research python=3.11 -y

conda activate spam-research

```



\### Install dependencies



```cmd

python -m pip install -r requirements.txt

python -m pip check

```



\### Install Ollama



Download Ollama from:



https://ollama.com/download



Download the local model:



```cmd

ollama pull qwen2.5:3b

```



Ensure Ollama is running before starting the application.



\### Configure environment variables



```cmd

copy .env.example .env

```



If an existing .env file is present, review it instead

of overwriting it.



\## 11. Environment Variables



| Variable | Example Value |

|---|---|

| OLLAMA\_MODEL | qwen2.5:3b |

| OLLAMA\_BASE\_URL | http://localhost:11434 |

| CHROMA\_DB\_PATH | ./chroma\_db |

| RAG\_TOP\_K | 3 |

| MAX\_BODY\_CHARS | 3500 |

| MAX\_CLASSIFICATION\_ATTEMPTS | 2 |

| MAX\_ANALYZED\_URLS | 5 |

| MODEL\_CONTEXT\_SIZE | 4096 |

| CLASSIFICATION\_MAX\_TOKENS | 512 |

| TOOL\_SELECTION\_MAX\_TOKENS | 256 |

| LOG\_LEVEL | INFO |

| LOG\_FILE | ./logs/agent.log |



Refer to .env.example for configuration defaults.



\## 12. Initialize the Demonstration Database



The project includes a portable dataset containing

12 reviewed synthetic historical research cases.



Run the following commands in Windows CMD or Anaconda Prompt:



```cmd

set "CHROMA\_DB\_PATH=chroma\_db\_demo"

python build\_rag.py --data-file data/demo/historical\_cases.csv

python build\_knowledge.py

```



This creates the historical research and classification

knowledge collections.



The first database initialization may download the

embedding model.



\## 13. Run the Application



In the same command window, run:



```cmd

streamlit run app.py

```



Open:



http://localhost:8501



The application supports manual email input and uploading

.eml files.



Sample emails are available in:



data/demo/sample\_emails/



\## 14. Sample Input



Sender: Document Notification <notice@example.invalid>



Reply-To: support@example.net



Subject: A document has been shared with you



Body: Please review the shared document and verify your

account to access the file.



\## 15. Sample Output



Example verdict from a Fileshare phishing demonstration:



```json

{

&#x20; "summary": "The email appears to be a phishing attempt, likely a Fileshare category based on the indicators found in the email and historical cases.",

&#x20; "phishing\_score": 75,

&#x20; "spam\_score": 15,

&#x20; "legitimate\_score": 10,

&#x20; "category": "Phishing",

&#x20; "sub-category": "Fileshare"

}

```



Exact verdicts may vary with input, retrieved context,

model version, and configuration.



Classification scores are model-assigned scores,

not calibrated probabilities.



\## 16. Dataset



The original research dataset was developed using

the SpamAssassin email corpus.



| Dataset Component | Count |

|---|---:|

| Original emails | 5809 |

| Cleaned emails | 5807 |

| Sampled emails for annotation | 150 |

| Verified historical research emails | 30 |

| Real evaluation emails | 20 |

| Synthetic evaluation emails | 27 |

| Total evaluation emails | 47 |

| Portable synthetic historical cases | 12 |



The original SpamAssassin labels distinguish spam and ham.

Detailed categories and subcategories were assigned through

manual research annotation.



The portable demonstration database is separate from the

original research database used for performance evaluation.



\## 17. Performance Evaluation



The final LangGraph-based agent was evaluated using

47 labeled emails.



| Metric | Result |

|---|---:|

| Category accuracy | 72.34% |

| Subcategory accuracy | 42.55% |

| Average response time | 8.66 seconds |

| Valid verdict rate | 97.87% |

| Manual review rate | 2.13% |

| Macro F1 score | 0.7261 |

| Weighted F1 score | 0.7299 |

| Model-requested tool selection rate | 74.47% |

| Deterministic fallback rate | 25.53% |

| Average classification attempts | 1.02 |



\### Classification Report



| Category | Precision | Recall | F1 | Support |

|---|---:|---:|---:|---:|

| Phishing | 0.75 | 0.82 | 0.78 | 11 |

| Spam | 0.67 | 0.62 | 0.64 | 13 |

| Legitimate | 0.77 | 0.74 | 0.76 | 23 |



\### Confusion Matrix



Rows represent actual classifications.

Columns represent predicted classifications.



| Actual / Predicted | Phishing | Spam | Legitimate | Manual Review |

|---|---:|---:|---:|---:|

| Phishing | 9 | 0 | 2 | 0 |

| Spam | 2 | 8 | 3 | 0 |

| Legitimate | 1 | 4 | 17 | 1 |



\### Accuracy by Dataset Source



\- Real email accuracy: 65.00%

\- Synthetic email accuracy: 77.78%



These results represent the original research and evaluation

environment, not the smaller portable demonstration database.



Reproducing these exact metrics requires the original verified

research database and evaluation datasets.



\## 18. Key Design Decisions



\- Local LLM selected to avoid paid API costs.

\- Compact 3B parameter model selected for an 8 GB laptop.

\- LangGraph selected for explicit workflow orchestration.

\- MCP selected for modular investigation tools.

\- Dual RAG collections separate historical research

&#x20; from classification knowledge.

\- Structured output validation improves verdict consistency.

\- Mandatory investigation checks reduce dependence on

&#x20; successful LLM tool selection.

\- Classification retries and manual review handle failures.

\- URLs are analyzed structurally without visiting them.

\- Configuration is separated from application logic.

\- Logging records workflow execution and operational status.



\## 19. Limitations



\- Limited historical research dataset.

\- Small evaluation dataset.

\- Phishing evaluation examples are synthetic.

\- Subcategory classification requires improvement.

\- Small local LLM may produce incorrect classifications.

\- RAG similarity does not establish that an email is malicious.

\- Long email content is truncated for model processing.

\- URL analysis is structural, without live reputation checks.

\- No attachment sandboxing or malware analysis.

\- No SPF, DKIM, or DMARC authentication verification.

\- Authorized phishing simulations are treated as legitimate

&#x20; under project policy, but authorization is not independently

&#x20; verified.

\- DataChampion classification follows the project-specific

&#x20; research taxonomy.

\- No automatic email blocking or remediation.

\- The project is an educational proof of concept and is not

&#x20; a replacement for enterprise email security controls.



\## 20. Future Enhancements



\- Expand analyst-verified research datasets.

\- Evaluate using more real-world phishing emails.

\- Integrate threat intelligence and reputation services.

\- Analyze complete email headers and authentication results.

\- Add attachment analysis and sandbox integration.

\- Improve retrieval using hybrid search and reranking.

\- Implement analyst feedback and review workflows.

\- Improve classification reliability and score calibration.

\- Integrate with enterprise email and SOC platforms.



\## 21. Resources



\- Python: https://www.python.org/

\- LangGraph: https://docs.langchain.com/

\- Model Context Protocol: https://modelcontextprotocol.io/

\- Ollama: https://ollama.com/

\- Qwen2.5: https://ollama.com/library/qwen2.5

\- ChromaDB: https://www.trychroma.com/

\- Streamlit: https://streamlit.io/

\- SpamAssassin: https://spamassassin.apache.org/

\- Scikit-learn: https://scikit-learn.org/



\## 22. Author



Sarbo



Threat Researcher



GenAI Development Certification Project

