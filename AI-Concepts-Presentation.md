# AI Concepts for IT Professionals
## Half-Day Presentation — From Fundamentals to MCP for NetApp

**Audience:** NetApp PSC / IT Teams  
**Goal:** Build a shared AI vocabulary with the AI Team, understand how AI components fit together, and ultimately learn what MCP is and how to write MCP servers for NetApp systems.

---

# PART 1 — THE FOUNDATIONS

---

## Slide 1: What is AI, Really?

Artificial Intelligence is the science of making machines perform tasks that normally require human intelligence — recognizing images, understanding language, making decisions.

AI is **not** a single technology. It's an umbrella term covering many techniques, from simple rule-based systems to advanced deep learning.

### The AI Hierarchy

```
Artificial Intelligence (broadest)
  └── Machine Learning (learns from data)
        └── Deep Learning (neural networks with many layers)
              └── Generative AI (creates new content)
                    └── Large Language Models (understands & generates text)
```

### Example — NetApp Context
- **Rule-based AI:** "If volume is > 90% full, send alert." — This is traditional scripting, not learning.
- **Machine Learning:** ONTAP's **Active IQ** analyzes thousands of systems to *predict* disk failures before they happen — it learned patterns from historical data, not hardcoded rules.

---

## Slide 2: Machine Learning — How Machines Learn

Machine Learning (ML) is the process where a computer learns patterns from data instead of being explicitly programmed.

There are three main types:

| Type | How It Works | Example |
|------|-------------|---------|
| **Supervised Learning** | You give labeled examples (input → correct answer) | Spam filter: you label 10,000 emails as "spam" or "not spam," the model learns the pattern |
| **Unsupervised Learning** | The model finds hidden patterns in unlabeled data | Customer segmentation: grouping storage users by behavior without predefined categories |
| **Reinforcement Learning** | The model learns by trial-and-error, receiving rewards | A robot learning to walk — it gets "points" for staying upright |

### Example — Storage Tiering
Imagine teaching a model to decide which data goes to SSD vs. HDD. You give it millions of examples: file access frequency, file age, file size, and the "correct" tier. The model learns: *"Files accessed 50+ times/week should be on SSD."* That's supervised learning — exactly how NetApp **FabricPool** auto-tiering logic conceptually works.

---

## Slide 3: Neural Networks & Deep Learning

A **neural network** is a mathematical model inspired by the human brain. It has layers of "neurons" that transform input data step by step.

```
INPUT LAYER          HIDDEN LAYERS           OUTPUT LAYER
[Pixel 1]  ──┐
[Pixel 2]  ──┤──→  [Pattern detector] ──→  [Shape combiner] ──→  [It's a "9"]
[Pixel 3]  ──┤
[Pixel N]  ──┘
```

**Deep Learning** = neural networks with many hidden layers (dozens to hundreds). More layers = ability to learn more abstract concepts.

### Key Terminology
- **Weights / Parameters:** The "knobs" the model tunes during training. GPT-4 has ~1.8 trillion parameters.
- **Training:** The process of adjusting weights by showing millions of examples.
- **Inference:** Using the trained model to make predictions on new data.

### Example
When you ask **Active IQ** "Will this disk fail?" — the question goes through a trained neural network. Layer 1 looks at raw sensor data (temperature, error counts). Layer 2 combines those into risk patterns. Layer 3 outputs a probability: *"87% chance of failure within 30 days."*

---

## Slide 4: Tokens — The Language of AI

AI models don't read words — they read **tokens**. A token is a chunk of text, roughly ¾ of a word.

| Text | Tokens |
|------|--------|
| "Hello world" | `["Hello", " world"]` → 2 tokens |
| "NetApp ONTAP cluster" | `["Net", "App", " ONT", "AP", " cluster"]` → 5 tokens |
| "snapshot" | `["snap", "shot"]` → 2 tokens |

### Why Tokens Matter
- **Cost:** AI APIs (OpenAI, Azure) charge per token. More tokens = higher cost.
- **Context Window:** Every model has a maximum number of tokens it can process at once (its "memory").
- **Speed:** More tokens = slower response.

### Example
If you send a full `vol show` output (5,000 words ≈ 6,700 tokens) to GPT-4, that single request costs roughly $0.20 and uses a big chunk of the context window. Understanding tokens helps you design efficient AI integrations.

---

# PART 2 — LARGE LANGUAGE MODELS (LLMs)

---

## Slide 5: What is an LLM?

A **Large Language Model** is a deep learning model trained on massive amounts of text data to understand and generate human language.

### How it works — under the hood:
1. **Training Data:** Billions of pages — books, websites, code, documentation.
2. **Learning Objective:** Predict the next word. Given *"The ONTAP CLI command to show volumes is vol"*, the model learns that *"show"* is the most likely next word.
3. **Result:** A model that can generate coherent, context-aware text.

### Popular LLMs

| Model | Provider | Parameters | Context Window |
|-------|----------|-----------|----------------|
| GPT-4o | OpenAI | ~1.8T | 128K tokens |
| Claude 3.5 Sonnet | Anthropic | Undisclosed | 200K tokens |
| Llama 3.1 | Meta (Open Source) | 405B | 128K tokens |
| Gemini 1.5 Pro | Google | Undisclosed | 1M tokens |

### Example — NetApp Use Case
You paste a ONTAP error message into ChatGPT:
> *"wafl.vol.autoSize.done: Volume 'vol1' on Vserver 'svm1' was successfully autosized."*

The LLM understands this because it was trained on NetApp documentation. It can explain what happened, what triggered it, and what to check next — without being explicitly programmed for ONTAP.

---

## Slide 6: Context Window — The AI's Working Memory

The **context window** is the total amount of text (in tokens) the model can "see" at once — both your input and its output combined.

```
┌──────────────────────────────────────────────────────┐
│                  CONTEXT WINDOW (128K tokens)         │
│                                                       │
│  [System Prompt]  [Your Question]  [AI's Response]    │
│     2K tokens    +   4K tokens   +   2K tokens = 8K   │
│                                                       │
│  ← 120K tokens still available for conversation →     │
└──────────────────────────────────────────────────────┘
```

### Why It Matters for IT
- A `vol show -fields all` output from a large cluster can be **50,000+ tokens**.
- If the context window is 128K tokens, you can fit ~2 full cluster outputs.
- If you exceed the window, the AI **forgets** the beginning of the conversation.

### Example
You want the AI to analyze your entire SVM-DR configuration. The config file is 3K tokens, but you also want to include the `snapmirror show` output (8K tokens) and the `network interface show` output (5K tokens). Total: 16K tokens — fits easily in a 128K window. But if you try to include outputs from 20 clusters, you'll overflow.

---

## Slide 7: Prompts & Prompt Engineering

A **prompt** is the instruction you give to an LLM. **Prompt engineering** is the art of writing prompts that produce accurate, useful responses.

### Prompt Levels

| Level | Prompt | Quality |
|-------|--------|---------|
| **Bad** | "Fix my storage" | Vague, useless response |
| **OK** | "How do I expand a volume in ONTAP?" | Generic documentation answer |
| **Good** | "I have a FlexVol named 'db_vol1' on SVM 'prod_svm' that is 95% full. The aggregate has 2TB free. Write the ONTAP CLI command to grow it by 500GB and explain each parameter." | Precise, actionable answer |

### Key Techniques
1. **Role Assignment:** *"You are a NetApp ONTAP storage expert..."*
2. **Few-Shot Examples:** Give 2-3 examples of the input/output format you want.
3. **Chain of Thought:** *"Think step by step..."*
4. **Output Format:** *"Respond in JSON format with fields: command, explanation, risk_level"*

### Example — Automated Troubleshooting Prompt
```
You are a NetApp ONTAP 9.14 expert. Given the following EMS log entries, 
identify the root cause and provide the exact CLI commands to resolve it.

EMS logs:
[timestamp] hm.alert.raised: Alert Id 'DiskFailedShutdown' 
[timestamp] raid.disk.missing: Disk /shelf1/bay3 is missing

Format your response as:
1. Root Cause: (one sentence)
2. Severity: (Critical/Warning/Info)
3. Resolution Commands: (ONTAP CLI)
4. Verification: (how to confirm the fix)
```

---

## Slide 8: Temperature & Model Behavior

**Temperature** controls how "creative" vs. "deterministic" the AI response is.

| Temperature | Behavior | Use Case |
|------------|----------|----------|
| **0.0** | Always picks the most probable word. Deterministic, repeatable. | CLI command generation, config parsing |
| **0.5** | Balanced — mostly predictable with some variation. | Documentation writing, explanations |
| **1.0** | Creative, diverse, sometimes surprising. | Brainstorming, creative writing |
| **1.5+** | Wild, unpredictable, potentially nonsensical. | Rarely useful |

### Example — NetApp Automation
When generating ONTAP CLI commands, always use **temperature 0.0** — you want the exact same correct command every time. When writing a summary report for management, **temperature 0.5** gives natural-sounding text while staying accurate.

---

# PART 3 — MAKING AI USEFUL: RAG, VECTOR DB & EMBEDDINGS

---

## Slide 9: The Problem — Why LLMs Alone Aren't Enough

LLMs have critical limitations:

| Limitation | Description | Example |
|------------|-------------|---------|
| **Knowledge Cutoff** | Training data has a date limit | GPT-4o doesn't know about ONTAP 9.16 features released after its training |
| **Hallucination** | Confidently generates wrong information | "To enable SVM-DR, run `vserver dr enable`" — this command doesn't exist |
| **No Private Data** | Never saw your internal docs or configs | Cannot answer "What's the IP of our prod cluster?" |

**The solution:** Give the AI access to your own data at query time. This is called **RAG**.

---

## Slide 10: Embeddings — Turning Text into Numbers

Before we can search documents intelligently, we need to convert text into a format AI can compare. This is done through **embeddings** — converting text into a vector (a list of numbers) that captures its *meaning*.

```
"NetApp volume snapshot"  →  [0.82, -0.15, 0.43, 0.91, ..., -0.27]  (1,536 numbers)
"ONTAP vol snap create"   →  [0.80, -0.14, 0.45, 0.89, ..., -0.25]  (1,536 numbers)
"Pizza delivery service"  →  [0.12, 0.67, -0.83, 0.04, ..., 0.55]  (1,536 numbers)
```

Notice: The first two vectors are **close** to each other (similar meaning), while the third is **far away** (different topic).

### How Similarity is Measured
- **Cosine Similarity:** Measures the angle between two vectors. 1.0 = identical meaning, 0.0 = unrelated.
- "NetApp volume snapshot" vs. "ONTAP vol snap create" → **0.94** (very similar!)
- "NetApp volume snapshot" vs. "Pizza delivery" → **0.08** (unrelated)

### Example
When you search "how to create a snapshot," the system doesn't look for the exact words — it converts your question into a vector and finds documents whose vectors are closest. This is why it can match your query to a doc titled "Creating Point-in-Time Data Protection Copies" even though no words overlap.

---

## Slide 11: Vector Database — The AI's Knowledge Library

A **Vector Database** is a specialized database that stores embeddings and enables fast similarity searches.

```
Traditional DB:  SELECT * FROM docs WHERE title LIKE '%snapshot%'
                 → Only finds docs with the exact word "snapshot"

Vector DB:       Find docs similar to meaning of "point-in-time copy"
                 → Finds: snapshots, FlexClones, backup copies, SnapMirror docs
```

### Popular Vector Databases

| Vector DB | Type | Best For |
|-----------|------|----------|
| **Pinecone** | Cloud-managed | Production SaaS apps |
| **ChromaDB** | Open source, lightweight | Local development, prototyping |
| **Weaviate** | Open source, full-featured | Enterprise self-hosted |
| **FAISS** | Library (Facebook) | High-performance local search |
| **pgvector** | PostgreSQL extension | When you already use PostgreSQL |

### Example — Building a NetApp Knowledge Base
1. Take all NetApp ONTAP documentation (10,000+ pages).
2. Split into chunks of ~500 tokens each.
3. Convert each chunk into a vector using an embedding model.
4. Store all vectors in ChromaDB.
5. When a user asks "How to configure SVM peering?", convert the question to a vector, search ChromaDB for the 5 closest matches, and return those doc chunks.

---

## Slide 12: RAG — Retrieval-Augmented Generation

**RAG** is the pattern of **retrieving** relevant documents from a vector database and **augmenting** the LLM's prompt with them before **generating** a response.

```
┌─────────────┐     ┌──────────────┐     ┌────────────────┐     ┌──────────┐
│  User asks:  │     │  Vector DB    │     │  LLM receives: │     │ Response │
│  "How to     │────→│  finds top 5  │────→│  User question │────→│ Accurate │
│  configure   │     │  matching     │     │  + 5 relevant  │     │ grounded │
│  SVM-DR?"    │     │  doc chunks   │     │  doc chunks    │     │ answer   │
└─────────────┘     └──────────────┘     └────────────────┘     └──────────┘
       ↑                                         ↑
    RETRIEVAL                              AUGMENTED GENERATION
```

### Why RAG is Critical
- **Accuracy:** The AI answers based on *your actual docs*, not guesses.
- **Up-to-date:** You just update the vector DB with new docs — no model retraining needed.
- **Verifiable:** The response includes source references so you can verify.
- **Cost-effective:** Much cheaper than fine-tuning a model.

### Example — NetApp RAG Chatbot
```
User: "What is the maximum number of SVM-DR relationships per cluster in ONTAP 9.14?"

Step 1 (Retrieve): Vector DB returns chunk from ONTAP 9.14 Configuration Limits doc:
        "Maximum SVM-DR relationships: 128 per cluster (source + destination combined)"

Step 2 (Augment): The prompt becomes:
        "Based on the following documentation: [chunk above]. Answer: What is 
         the maximum number of SVM-DR relationships per cluster in ONTAP 9.14?"

Step 3 (Generate): LLM responds:
        "According to the ONTAP 9.14 Configuration Limits, the maximum number 
         of SVM-DR relationships is 128 per cluster (source + destination combined)."
```

Without RAG, the LLM might hallucinate "256" or "64." With RAG, it's grounded in the actual document.

---

# PART 4 — AI ARCHITECTURE: AGENTS, SKILLS, PLUGINS & CONNECTORS

---

## Slide 13: AI Agents — The Brain That Takes Actions

An **AI Agent** is an LLM that can autonomously decide what actions to take, execute them, observe results, and iterate until a task is complete.

The key difference between a chatbot and an agent:
- **Chatbot:** You ask a question → You get a text answer.
- **Agent:** You give a goal → It plans steps, executes tools, handles errors, and delivers results.

```
┌──────────────────────────────────────────────────────────┐
│                        AI AGENT                          │
│                                                          │
│  1. THINK:  "I need to check the volume space first"     │
│  2. ACT:    Execute: vol show -fields size,used          │
│  3. OBSERVE: "vol1 is 95% full"                          │
│  4. THINK:  "I should check the aggregate space"         │
│  5. ACT:    Execute: aggr show -fields size,availsize    │
│  6. OBSERVE: "aggr1 has 2TB free"                        │
│  7. THINK:  "Safe to expand the volume"                  │
│  8. ACT:    Execute: vol modify -size +500G              │
│  9. RESPOND: "Volume expanded successfully. 500GB added" │
└──────────────────────────────────────────────────────────┘
```

### Example — NetApp Operations Agent
An agent connected to your ONTAP cluster receives: *"Make sure all production volumes have at least 20% free space."*

The agent autonomously:
1. Lists all volumes tagged "production"
2. Checks space on each
3. Identifies vol3 at 88% used
4. Checks aggregate free space
5. Grows vol3 by 200GB
6. Reports: *"1 of 15 production volumes was below threshold. Expanded vol3 from 1TB to 1.2TB."*

---

## Slide 14: Skills — What the AI Can Do

A **Skill** (sometimes called a **Tool** or **Function**) is a specific capability that an agent can invoke. It's a well-defined, reusable unit of functionality.

| Skill Name | Input | Output | Description |
|------------|-------|--------|-------------|
| `get_volume_info` | volume name, SVM name | Volume details JSON | Queries ONTAP REST API for volume information |
| `create_snapshot` | volume name, snapshot name | Success/failure | Creates a snapshot via ONTAP REST API |
| `check_cluster_health` | cluster IP | Health report | Runs cluster health checks |
| `send_teams_alert` | message, channel | Confirmation | Posts alert to Microsoft Teams |

### How the Agent Uses Skills
The LLM doesn't execute code directly. It *decides* which skill to call and with what parameters. The framework then executes the skill and returns results to the LLM.

```
LLM thinks: "I need volume info for vol1"
LLM outputs: { "skill": "get_volume_info", "params": { "volume": "vol1", "svm": "prod_svm" } }
Framework executes the skill → returns JSON data
LLM reads the JSON and continues reasoning
```

### Example — NetApp Skill Definition (Python)
```python
def get_volume_info(volume_name: str, svm_name: str) -> dict:
    """Get detailed information about an ONTAP volume.
    
    Args:
        volume_name: Name of the volume (e.g., 'vol1')
        svm_name: Name of the SVM (e.g., 'prod_svm')
    
    Returns:
        Dictionary with volume size, used space, state, and policy info.
    """
    response = requests.get(
        f"https://{CLUSTER_IP}/api/storage/volumes",
        params={"name": volume_name, "svm.name": svm_name},
        headers={"Authorization": f"Bearer {TOKEN}"},
        verify=False
    )
    return response.json()
```

---

## Slide 15: Plugins — Bundles of Skills

A **Plugin** is a packaged collection of related skills that extends an AI agent's capabilities in a specific domain.

```
┌─────────────────────────────────────────┐
│         NetApp ONTAP Plugin              │
│                                          │
│  Skill: get_volume_info                  │
│  Skill: create_snapshot                  │
│  Skill: resize_volume                   │
│  Skill: show_aggregates                 │
│  Skill: check_snapmirror_status         │
│  Skill: manage_export_policies          │
│                                          │
│  Config: cluster_ip, credentials, etc.  │
└─────────────────────────────────────────┘
```

### Example — Real-World Plugins
- **Microsoft 365 Copilot Plugins:** A plugin that lets the AI read your SharePoint docs, create Teams messages, and schedule Outlook meetings — all skills bundled together.
- **NetApp Plugin (hypothetical):** A plugin for Copilot that bundles all ONTAP management skills — so an IT admin can say *"Show me all volumes over 90% capacity across all clusters"* and the AI uses the plugin's skills to gather and present the data.

---

## Slide 16: Connectors — Wiring AI to External Systems

A **Connector** is the integration layer that connects an AI system to an external data source or service. It handles authentication, API communication, and data formatting.

```
┌────────┐     ┌─────────────┐     ┌──────────────┐
│  AI    │     │  Connector   │     │  External    │
│ Agent  │────→│  - Auth      │────→│  System      │
│        │     │  - Transform │     │  (ONTAP,     │
│        │←────│  - Retry     │←────│   Teams,     │
│        │     │  - Cache     │     │   JIRA...)   │
└────────┘     └─────────────┘     └──────────────┘
```

### Types of Connectors

| Connector Type | What It Connects | Example |
|---------------|------------------|---------|
| **API Connector** | REST/GraphQL APIs | ONTAP REST API, Azure API |
| **Database Connector** | SQL/NoSQL databases | PostgreSQL, MongoDB |
| **File Connector** | File systems, blob storage | SharePoint, StorageGRID, S3 |
| **Message Connector** | Messaging platforms | Teams, Slack, email |

### Example — ONTAP API Connector
```python
class ONTAPConnector:
    def __init__(self, cluster_ip, username, password):
        self.base_url = f"https://{cluster_ip}/api"
        self.auth = (username, password)
    
    def get(self, endpoint, params=None):
        """Execute GET request against ONTAP REST API."""
        response = requests.get(
            f"{self.base_url}/{endpoint}",
            auth=self.auth,
            params=params,
            verify=False
        )
        response.raise_for_status()
        return response.json()
    
    def get_volumes(self, svm_name=None):
        params = {"svm.name": svm_name} if svm_name else {}
        return self.get("storage/volumes", params)
```

---

## Slide 17: Function Calling — How LLMs Use Tools

**Function Calling** is the mechanism by which an LLM requests the execution of a specific function/tool. The LLM doesn't run code — it outputs a structured request, and the application executes it.

```
┌──────────────────── THE FLOW ────────────────────────┐
│                                                       │
│  User: "What's the space usage on vol_prod?"          │
│                      ↓                                │
│  LLM decides: I need to call get_volume_info          │
│  LLM outputs:                                        │
│  {                                                    │
│    "function": "get_volume_info",                     │
│    "arguments": {                                     │
│      "volume": "vol_prod",                            │
│      "svm": "prod_svm"                                │
│    }                                                  │
│  }                                                    │
│                      ↓                                │
│  Application: executes the actual API call            │
│                      ↓                                │
│  Result sent back to LLM:                             │
│  { "size": "2TB", "used": "1.8TB", "percent": 90 }   │
│                      ↓                                │
│  LLM: "vol_prod is 90% full (1.8TB of 2TB used).     │
│        Consider expanding or enabling autogrow."      │
└──────────────────────────────────────────────────────┘
```

### Example — OpenAI Function Calling for NetApp
```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_volume_info",
            "description": "Get space and configuration details for an ONTAP volume",
            "parameters": {
                "type": "object",
                "properties": {
                    "volume_name": {"type": "string", "description": "Volume name"},
                    "svm_name": {"type": "string", "description": "SVM name"}
                },
                "required": ["volume_name"]
            }
        }
    }
]

response = openai.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Check space on vol_prod"}],
    tools=tools
)
# LLM returns: tool_calls[0].function.name = "get_volume_info"
#              tool_calls[0].function.arguments = {"volume_name": "vol_prod"}
```

---

# PART 5 — MCP: MODEL CONTEXT PROTOCOL

---

## Slide 18: The Problem MCP Solves

Before MCP, every AI application had to build its own custom integration for every tool:

```
BEFORE MCP (N×M Problem):
┌──────────┐     ┌──────────┐     ┌──────────┐
│ ChatGPT  │     │  Claude   │     │ Copilot  │
│          │     │           │     │          │
│ Custom   │     │ Custom    │     │ Custom   │
│ ONTAP    │     │ ONTAP     │     │ ONTAP    │
│ Plugin   │     │ Plugin    │     │ Plugin   │
│          │     │           │     │          │
│ Custom   │     │ Custom    │     │ Custom   │
│ Teams    │     │ Teams     │     │ Teams    │
│ Plugin   │     │ Plugin    │     │ Plugin   │
└──────────┘     └──────────┘     └──────────┘

 = 3 AI apps × 2 tools = 6 custom integrations 😱
```

```
AFTER MCP (Universal Protocol):
┌──────────┐  ┌──────────┐  ┌──────────┐
│ ChatGPT  │  │  Claude   │  │ Copilot  │
└────┬─────┘  └────┬─────┘  └────┬─────┘
     │              │              │
     └──────────────┼──────────────┘
                    │
            ┌───────┴────────┐
            │  MCP Protocol   │   ← Universal standard
            └───────┬────────┘
         ┌──────────┼──────────┐
    ┌────┴───┐ ┌────┴───┐ ┌───┴────┐
    │ ONTAP  │ │ Teams  │ │  JIRA  │
    │ MCP    │ │ MCP    │ │  MCP   │
    │ Server │ │ Server │ │  Server│
    └────────┘ └────────┘ └────────┘

 = 3 MCP servers. ALL AI apps can use ALL tools! 🎉
```

MCP is **"USB-C for AI"** — one universal standard that connects any AI app to any tool.

---

## Slide 19: What is MCP?

**MCP (Model Context Protocol)** is an open standard (created by Anthropic) that defines how AI applications communicate with external tools and data sources through a unified protocol.

### Core Architecture

```
┌────────────────┐         ┌────────────────┐         ┌────────────────┐
│   MCP HOST     │         │   MCP CLIENT   │         │   MCP SERVER   │
│                │         │                │         │                │
│  The AI app    │ contains│ Protocol       │ talks   │ Exposes tools  │
│  (VS Code,     │────────→│ handler that   │────────→│ and resources  │
│   Claude       │         │ manages        │  JSON   │ from a system  │
│   Desktop)     │         │ connection     │  -RPC   │ (ONTAP, JIRA)  │
└────────────────┘         └────────────────┘         └────────────────┘
```

| Component | Role | Example |
|-----------|------|---------|
| **MCP Host** | The AI application the user interacts with | VS Code + Copilot, Claude Desktop, Cursor |
| **MCP Client** | Lives inside the host; manages protocol communication | Built into VS Code / Claude Desktop |
| **MCP Server** | A small program that wraps a tool/API and exposes it via MCP | Your NetApp ONTAP MCP server |

### Key Properties
- **Protocol:** JSON-RPC 2.0 over stdio or HTTP+SSE
- **Transport:** Local (stdio) or Remote (HTTP with Server-Sent Events)
- **Discovery:** The server advertises what it can do; the client discovers capabilities automatically

---

## Slide 20: MCP — The Three Primitives

MCP servers expose three types of capabilities:

### 1. Tools (Model-Controlled)
Functions the AI can call to take actions. The **model** decides when to use them.

```json
{
  "name": "ontap_get_volumes",
  "description": "List all volumes on a NetApp ONTAP cluster with their space usage",
  "inputSchema": {
    "type": "object",
    "properties": {
      "svm_name": { "type": "string", "description": "Filter by SVM name" },
      "state": { "type": "string", "enum": ["online", "offline", "mixed"] }
    }
  }
}
```

**Example:** User says *"Show me full volumes"* → AI decides to call `ontap_get_volumes` → gets results → presents human-readable summary.

### 2. Resources (Application-Controlled)
Data that the client application can read — like files, database records, or API responses. The **application** decides when to fetch them.

```json
{
  "uri": "ontap://cluster1/volumes/vol_prod",
  "name": "Production Volume Details",
  "mimeType": "application/json"
}
```

**Example:** The AI IDE automatically loads `ontap://cluster1/config` as context when you open a NetApp-related project.

### 3. Prompts (User-Controlled)
Pre-built prompt templates that users can invoke. The **user** explicitly selects them.

```json
{
  "name": "troubleshoot_volume",
  "description": "Diagnose and troubleshoot a volume issue",
  "arguments": [
    { "name": "volume_name", "required": true },
    { "name": "symptom", "required": true }
  ]
}
```

**Example:** User selects the "Troubleshoot Volume" prompt from a menu → fills in `vol_prod` and `space full` → gets a structured diagnostic workflow.

---

## Slide 21: Building an MCP Server — Step by Step

### Step 1: Choose Your Stack
```
Python → Use the `mcp` Python SDK (pip install mcp)
TypeScript → Use the `@modelcontextprotocol/sdk` npm package
```

### Step 2: Define Your Server (Python Example)
```python
from mcp.server.fastmcp import FastMCP

# Create the MCP server
mcp = FastMCP("NetApp ONTAP Manager")
```

### Step 3: Add Tools
```python
@mcp.tool()
def get_volumes(svm_name: str = None) -> str:
    """List all volumes on the ONTAP cluster, optionally filtered by SVM.
    
    Args:
        svm_name: Optional SVM name to filter volumes
    
    Returns:
        Formatted list of volumes with name, size, used%, and state
    """
    import requests
    
    params = {}
    if svm_name:
        params["svm.name"] = svm_name
    
    response = requests.get(
        f"https://{CLUSTER_IP}/api/storage/volumes",
        auth=(USERNAME, PASSWORD),
        params=params,
        verify=False
    )
    
    volumes = response.json()["records"]
    result = []
    for vol in volumes:
        result.append(f"  {vol['name']}: {vol['space']['used']}/"
                      f"{vol['space']['size']} ({vol['state']})")
    
    return "\n".join(result)


@mcp.tool()
def create_snapshot(volume_name: str, svm_name: str, 
                    snapshot_name: str) -> str:
    """Create a snapshot of a volume.
    
    Args:
        volume_name: Name of the volume to snapshot
        svm_name: SVM that owns the volume
        snapshot_name: Name for the new snapshot
    """
    import requests
    
    # First get the volume UUID
    vol_resp = requests.get(
        f"https://{CLUSTER_IP}/api/storage/volumes",
        auth=(USERNAME, PASSWORD),
        params={"name": volume_name, "svm.name": svm_name},
        verify=False
    )
    vol_uuid = vol_resp.json()["records"][0]["uuid"]
    
    # Create the snapshot
    snap_resp = requests.post(
        f"https://{CLUSTER_IP}/api/storage/volumes/{vol_uuid}/snapshots",
        auth=(USERNAME, PASSWORD),
        json={"name": snapshot_name},
        verify=False
    )
    
    if snap_resp.status_code == 201:
        return f"Snapshot '{snapshot_name}' created successfully on {volume_name}"
    else:
        return f"Failed: {snap_resp.json()}"


@mcp.tool()
def check_snapmirror_status(svm_name: str = None) -> str:
    """Check SnapMirror relationship status for monitoring SVM-DR.
    
    Args:
        svm_name: Optional SVM name to filter relationships
    """
    import requests
    
    params = {"fields": "state,healthy,transfer.state"}
    if svm_name:
        params["list_destinations_info.source_vserver"] = svm_name
    
    response = requests.get(
        f"https://{CLUSTER_IP}/api/snapmirror/relationships",
        auth=(USERNAME, PASSWORD),
        params=params,
        verify=False
    )
    
    relationships = response.json()["records"]
    result = []
    for rel in relationships:
        status = "✅ Healthy" if rel.get("healthy") else "❌ Unhealthy"
        result.append(f"  {rel['source']['path']} → {rel['destination']['path']}: "
                      f"{status} (State: {rel['state']})")
    
    return "\n".join(result) if result else "No SnapMirror relationships found"
```

### Step 4: Add Resources
```python
@mcp.resource("ontap://cluster/health")
def get_cluster_health() -> str:
    """Current cluster health summary."""
    import requests
    
    response = requests.get(
        f"https://{CLUSTER_IP}/api/cluster",
        auth=(USERNAME, PASSWORD),
        params={"fields": "name,version,management_interfaces"},
        verify=False
    )
    return json.dumps(response.json(), indent=2)
```

### Step 5: Add Prompts
```python
@mcp.prompt()
def troubleshoot_space(volume_name: str) -> str:
    """Guided troubleshooting for volume space issues."""
    return f"""You are a NetApp ONTAP storage expert. A user is reporting 
space issues on volume '{volume_name}'. Follow these steps:

1. Use get_volumes to check current space usage
2. Check if autogrow is enabled
3. Check snapshot reserve and actual snapshot usage  
4. Check aggregate free space
5. Provide recommendations: resize, delete old snapshots, or enable autogrow

Be specific with ONTAP CLI commands for each recommendation."""
```

### Step 6: Run the Server
```python
if __name__ == "__main__":
    mcp.run(transport="stdio")  # For local connections (VS Code, Claude Desktop)
```

---

## Slide 22: Configuring MCP Clients

### VS Code (GitHub Copilot) — `.vscode/mcp.json`
```json
{
  "servers": {
    "netapp-ontap": {
      "command": "python",
      "args": ["c:/path/to/netapp_mcp_server.py"],
      "env": {
        "ONTAP_CLUSTER_IP": "10.0.0.1",
        "ONTAP_USERNAME": "admin",
        "ONTAP_PASSWORD": "your-password"
      }
    }
  }
}
```

### Claude Desktop — `claude_desktop_config.json`
```json
{
  "mcpServers": {
    "netapp-ontap": {
      "command": "python",
      "args": ["c:/path/to/netapp_mcp_server.py"],
      "env": {
        "ONTAP_CLUSTER_IP": "10.0.0.1",
        "ONTAP_USERNAME": "admin"
      }
    }
  }
}
```

Once configured, you can open Claude Desktop or VS Code Copilot and say:
> *"Show me all volumes on svm_prod that are over 80% full and create snapshots for each one"*

The AI will use your MCP server's tools to execute this — calling `get_volumes`, filtering, then calling `create_snapshot` for each qualifying volume.

---

## Slide 23: MCP vs. Other Approaches — Comparison

| Feature | Custom API Integration | OpenAI Plugins | MCP |
|---------|----------------------|----------------|-----|
| **Standard** | No (proprietary per app) | OpenAI only | Open standard (any AI app) |
| **Works with** | One specific AI app | ChatGPT only | VS Code, Claude, Cursor, any MCP host |
| **Transport** | Varies | HTTP only | stdio + HTTP/SSE |
| **Discovery** | Manual docs | OpenAPI spec | Auto-discovery via protocol |
| **Bidirectional** | Usually not | No | Yes (server can request from client) |
| **Maintained by** | You | OpenAI | Open community (Anthropic initiated) |
| **Effort to add tool** | New code per AI app | One plugin | One MCP server → all apps |

### Why MCP Wins for NetApp PSC
1. **Write once, use everywhere:** Build one ONTAP MCP server → use it in VS Code, Claude, Cursor, and any future MCP-compatible tool.
2. **Team alignment:** The AI Team and IT Team share the same tool definitions.
3. **Incremental:** Start with 2-3 tools, add more over time.
4. **Secure:** Server runs locally or in your network; no data sent to third parties besides the LLM prompt.

---

# PART 6 — PUTTING IT ALL TOGETHER

---

## Slide 24: The Full AI Architecture Stack

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│              (VS Code / Claude Desktop / Web App)               │
├─────────────────────────────────────────────────────────────────┤
│                         MCP HOST + CLIENT                       │
│          (Manages connections to MCP servers)                   │
├────────────┬────────────┬────────────┬──────────────────────────┤
│  MCP       │  MCP       │  MCP       │  MCP                    │
│  Server:   │  Server:   │  Server:   │  Server:                │
│  ONTAP     │  Active IQ │  Teams     │  JIRA                   │
│            │            │            │                          │
│  Tools:    │  Tools:    │  Tools:    │  Tools:                  │
│  -volumes  │  -risks    │  -send msg │  -create ticket          │
│  -snapshot │  -alerts   │  -channels │  -update status          │
│  -snapmir  │  -recommend│  -search   │  -search issues          │
├────────────┴────────────┴────────────┴──────────────────────────┤
│                    LLM (GPT-4o / Claude)                        │
│         Reasons about user request, selects tools               │
├─────────────────────────────────────────────────────────────────┤
│                RAG Layer (Vector DB + Embeddings)                │
│         NetApp docs, KB articles, runbooks indexed              │
├─────────────────────────────────────────────────────────────────┤
│                   EXTERNAL SYSTEMS                              │
│      ONTAP Clusters / Active IQ / Teams / JIRA / Email          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Slide 25: Real-World Scenario — AI-Powered NetApp Operations

**Scenario:** It's 2 AM. A monitoring alert fires: *"Volume db_prod on SVM finance_svm is 95% full."*

### Without AI (Today)
1. On-call engineer gets paged
2. SSHes into cluster
3. Runs `vol show db_prod -fields size,used,percent-snapshot-space`
4. Runs `snapshot show -volume db_prod`
5. Checks aggregate space: `aggr show`
6. Decides to grow the volume
7. Runs `vol modify -volume db_prod -size +500G`
8. Updates the ticket manually
9. **Time: 30-45 minutes**

### With AI + MCP (Future)
1. Alert triggers the AI agent
2. Agent calls `get_volumes(volume="db_prod")` via MCP
3. Agent calls `check_aggregate_space(aggr="aggr1")` via MCP
4. Agent reasons: "Aggregate has 3TB free, safe to expand"
5. Agent calls `resize_volume(volume="db_prod", size="+500G")` via MCP
6. Agent calls `create_jira_ticket(summary="Auto-expanded db_prod")` via MCP
7. Agent calls `send_teams_message(channel="storage-ops", msg="...")` via MCP
8. **Time: 30 seconds**

---

## Slide 26: Glossary — Quick Reference

| Term | Definition |
|------|-----------|
| **AI** | Artificial Intelligence — machines performing tasks that require human intelligence |
| **ML** | Machine Learning — algorithms that learn patterns from data |
| **Deep Learning** | ML using neural networks with many layers |
| **LLM** | Large Language Model — AI trained on text to understand/generate language |
| **Token** | A chunk of text (~¾ of a word) — the unit LLMs process |
| **Context Window** | Maximum tokens an LLM can process at once (its "memory") |
| **Prompt** | The instruction/question given to an LLM |
| **Temperature** | Controls randomness: 0 = deterministic, 1 = creative |
| **Embedding** | A vector (list of numbers) representing the meaning of text |
| **Vector DB** | Database optimized for storing and searching embeddings |
| **RAG** | Retrieval-Augmented Generation — feeding relevant docs to the LLM |
| **Agent** | AI that can plan, decide, and execute actions autonomously |
| **Skill / Tool** | A specific function an agent can call (e.g., `create_snapshot`) |
| **Plugin** | A bundle of related skills for a specific domain |
| **Connector** | Integration layer connecting AI to an external system |
| **Function Calling** | Mechanism for LLMs to request execution of specific functions |
| **MCP** | Model Context Protocol — universal standard for AI-tool communication |
| **MCP Host** | The AI application (VS Code, Claude Desktop) |
| **MCP Client** | Protocol handler inside the host |
| **MCP Server** | Program that exposes tools/resources via MCP |
| **JSON-RPC** | The message format MCP uses for communication |
| **Hallucination** | When an AI confidently generates wrong information |
| **Fine-tuning** | Further training an LLM on specialized data |
| **Inference** | Using a trained model to make predictions |

---

## Slide 27: Next Steps — Your MCP Journey

### Phase 1: Learn (This Presentation ✅)
- Understand AI fundamentals, LLMs, RAG, MCP
- Speak the same language as the AI Team

### Phase 2: Build Your First MCP Server
1. Install Python + `pip install mcp`
2. Write 3 basic ONTAP tools: `get_volumes`, `get_aggregates`, `create_snapshot`
3. Test with Claude Desktop or VS Code Copilot
4. **Estimated time: 4 hours**

### Phase 3: Expand
- Add more tools: SnapMirror management, SVM-DR operations, export policies
- Add Resources: cluster config, health dashboards
- Add Prompts: troubleshooting workflows, health check playbooks

### Phase 4: Production
- Add authentication and security
- Deploy as HTTP/SSE server for team-wide access
- Integrate with RAG for NetApp documentation search
- Build dashboards and automated runbooks

### Resources
- **MCP Specification:** https://modelcontextprotocol.io
- **MCP Python SDK:** https://github.com/modelcontextprotocol/python-sdk
- **ONTAP REST API Docs:** https://docs.netapp.com/us-en/ontap-automation/
- **MCP Server Examples:** https://github.com/modelcontextprotocol/servers

---

*Presentation prepared for NetApp PSC — Building the bridge between IT Operations and AI*
