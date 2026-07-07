import os

from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from tools import web_search, scrape_url


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

if not groq_api_key:
    raise ValueError(
        "GROQ_API_KEY is missing. "
        "Please add it to your .env file."
    )


# =========================================================
# MODEL SETUP - GROQ
# =========================================================

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    api_key=groq_api_key,
)


# =========================================================
# 1. SEARCH AGENT
# =========================================================

def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
    )


# =========================================================
# 2. READER AGENT
# =========================================================

def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
    )


# =========================================================
# 3. WRITER CHAIN
# =========================================================

writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are an expert research writer.

Your responsibilities:
- Analyze gathered research carefully
- Identify important facts and patterns
- Write clear and structured reports
- Avoid unsupported claims
- Preserve source URLs
- Produce professional research reports
"""
    ),
    (
        "human",
        """
Write a detailed research report on the topic below.

Topic:
{topic}

Research Gathered:
{research}

Structure the report as:

# Introduction

# Key Findings

Provide at least 3 well-explained findings.

For each finding:
- Explain the finding
- Provide supporting evidence
- Explain why it matters

# Analysis

Provide deeper interpretation of the research.

# Conclusion

Summarize the most important insights.

# Sources

List all URLs found in the research.

Requirements:
- Be detailed
- Be factual
- Be professional
- Do not invent sources
- Do not invent statistics
- Only use information supported by the research
"""
    ),
])

writer_chain = (
    writer_prompt
    | llm
    | StrOutputParser()
)


# =========================================================
# 4. CRITIC CHAIN
# =========================================================

critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are a sharp and constructive research critic.

Evaluate reports strictly.

Check:
- factual grounding
- research depth
- source quality
- logical consistency
- structure
- clarity
- unsupported claims
- missing perspectives

Be honest, specific, and constructive.
"""
    ),
    (
        "human",
        """
Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

Missing Information:
- ...
- ...

One line verdict:
...
"""
    ),
])

critic_chain = (
    critic_prompt
    | llm
    | StrOutputParser()
)