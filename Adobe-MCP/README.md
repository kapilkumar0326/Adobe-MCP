# Adobe Launch MCP

An AI-powered MCP (Model Context Protocol) server for Adobe Analytics and Adobe Experience Platform Launch.

---

## Features

### Adobe Analytics

- List Report Suites
- Generate SDR (Solution Design Reference)
- Retrieve eVars
- Retrieve Props
- Retrieve Events

### Adobe Launch

- List Web Properties
- List Extensions
- List Rules
- List Data Elements
- Query Data Elements
- Bulk Create Data Elements from JSON Data Layer
- Automatic Duplicate Detection
- Parallel Data Element Creation
- Automatic Verification after Creation

---

## Project Structure

```
adobe_client.py
analytics_api.py
auth.py
config.py
launch_api.py
launch_payload.py
mcp_server.py
mcp_tools.py
models.py
parser.py
requirements.txt
sample_datalayer.json
sdr_generator.py
```

---

## Installation

Clone repository

```bash
git clone <repository-url>
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create your environment file

```bash
cp .env.example .env
```

Update the Adobe credentials inside `.env`.

---

## Start MCP Server

```bash
python mcp_server.py
```

---

## Example Prompts

### Analytics

```
List all report suites
```

```
Generate SDR for report suite xyz
```

### Launch

```
List all Launch Properties
```

```
Show all Data Elements for property ABCD
```

```
Create Data Elements for this Data Layer under property ABCD
```

---

## Current Capabilities

- Adobe Analytics APIs
- Adobe Launch APIs
- Bulk Data Element Generation
- Parallel Processing
- Automatic Verification
- AI-powered MCP Server

---

## Roadmap

- Create Rules
- Create Rule Components
- Library Management
- Publish Libraries
- Property Health Check
- AI Recommendations
- Duplicate Detection
- Naming Convention Validation

---

## Author

Divyansh Agarwal