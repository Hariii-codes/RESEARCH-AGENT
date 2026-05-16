import json
from langchain_ollama import ChatOllama
from langgraph.types import Send
from .state import AgentState, SearchResult, ExtractedFact, Contradiction, ReportSection
from tools.search import tavily_search
from prompts.prompts import (
    PLANNER_PROMPT, EXTRACTOR_PROMPT, SYNTHESIZER_PROMPT,
    CRITIC_PROMPT, REPORTER_PROMPT
)

llm = ChatOllama(model="qwen3.5:9b", temperature=0.7)

async def planner_node(state: AgentState) -> dict:
    """Decompose the user query into specific sub-questions."""
    replan_count = state.get("replan_count", 0)
    coverage_gaps = state.get("coverage_gaps", [])

    # Emit running event
    running_event = {
        "node": "planner_node",
        "status": "running",
        "message": f"Planning research (round {replan_count + 1})..."
    }

    # Build prompt with coverage gaps if re-planning
    prompt = PLANNER_PROMPT
    if replan_count > 0 and coverage_gaps:
        prompt += f"\n\nThis is a re-plan. Previous coverage gaps: {', '.join(coverage_gaps)}"

    prompt += f"\n\nUser query: {state['user_query']}"

    try:
        response = await llm.ainvoke(prompt)
        content = response.content

        # Parse JSON response
        try:
            result = json.loads(content)
            sub_questions = result.get("sub_questions", [])
        except json.JSONDecodeError:
            # Retry with explicit JSON instruction
            response = await llm.ainvoke(prompt + "\n\nRespond with valid JSON only.")
            result = json.loads(response.content)
            sub_questions = result.get("sub_questions", [])

        # Emit done event
        done_event = {
            "node": "planner_node",
            "status": "done",
            "message": f"Generated {len(sub_questions)} sub-questions",
            "sub_questions": sub_questions
        }

        return {
            "sub_questions": sub_questions,
            "events": [running_event, done_event],
            "user_query": state.get("user_query", ""),
        }

    except Exception as e:
        error_event = {
            "node": "planner_node",
            "status": "error",
            "message": f"Error: {str(e)}"
        }
        # Fallback sub-questions
        fallback_questions = [
            f"What is {state['user_query']}?",
            f"Recent developments in {state['user_query']}",
            f"Key aspects of {state['user_query']}"
        ]
        return {
            "sub_questions": fallback_questions,
            "events": [running_event, error_event],
            "user_query": state.get("user_query", ""),
        }

async def search_node(state: AgentState) -> dict:
    """Perform web search for all sub-questions sequentially."""
    sub_questions = state.get("sub_questions", [])
    all_results = []
    all_events = []

    # Emit running event for first question
    if sub_questions:
        all_events.append({
            "node": "search_node",
            "status": "running",
            "message": f"Searching for {len(sub_questions)} questions..."
        })

    try:
        for i, sub_question in enumerate(sub_questions):
            # Emit progress event
            all_events.append({
                "node": "search_node",
                "status": "running",
                "message": f"Searching ({i+1}/{len(sub_questions)}): {sub_question[:40]}..."
            })

            results = tavily_search(sub_question, max_results=3)
            all_results.extend(results)

            # Emit done event for this question
            all_events.append({
                "node": "search_node",
                "status": "done",
                "message": f"Found {len(results)} results for: {sub_question[:30]}..."
            })

        final_event = {
            "node": "search_node",
            "status": "done",
            "message": f"Completed all searches: {len(all_results)} total results"
        }

        return {
            "search_results": all_results,
            "events": all_events + [final_event],
            "user_query": state.get("user_query", ""),
            "sub_questions": sub_questions,
        }

    except Exception as e:
        error_event = {
            "node": "search_node",
            "status": "error",
            "message": f"Search failed: {str(e)}"
        }
        return {
            "search_results": all_results,
            "events": all_events + [error_event],
            "user_query": state.get("user_query", ""),
            "sub_questions": sub_questions,
        }

async def extractor_node(state: AgentState) -> dict:
    """Extract structured facts from search results."""
    search_results = state.get("search_results", [])

    running_event = {
        "node": "extractor_node",
        "status": "running",
        "message": f"Extracting facts from {len(search_results)} sources..."
    }

    try:
        all_facts = []
        for result in search_results[:3]:  # Process up to 3 results
            prompt = f"{EXTRACTOR_PROMPT}\n\nResearch query: {state['user_query']}\n\n"
            prompt += f"Source title: {result.title}\n"
            prompt += f"Source URL: {result.url}\n"
            prompt += f"Source content: {result.content[:2000]}"

            try:
                response = await llm.ainvoke(prompt)
                content = response.content

                # Parse JSON response
                try:
                    result_data = json.loads(content)
                    facts = result_data.get("facts", [])
                except json.JSONDecodeError:
                    response = await llm.ainvoke(prompt + "\n\nRespond with valid JSON only.")
                    result_data = json.loads(response.content)
                    facts = result_data.get("facts", [])

                for fact_data in facts:
                    all_facts.append(ExtractedFact(
                        fact=fact_data.get("fact", ""),
                        source_url=fact_data.get("source_url", result.url),
                        confidence=fact_data.get("confidence", 0.5),
                        quote=fact_data.get("quote", "")
                    ))

            except Exception as e:
                print(f"Error extracting from result: {e}")
                continue

        done_event = {
            "node": "extractor_node",
            "status": "done",
            "message": f"Extracted {len(all_facts)} facts"
        }

        return {
            "extracted_facts": all_facts,
            "events": [running_event, done_event]
        }

    except Exception as e:
        error_event = {
            "node": "extractor_node",
            "status": "error",
            "message": f"Extraction failed: {str(e)}"
        }
        return {
            "extracted_facts": [],
            "events": [running_event, error_event]
        }

async def synthesizer_node(state: AgentState) -> dict:
    """Synthesize findings into a coherent narrative."""
    facts = state.get("extracted_facts", [])

    running_event = {
        "node": "synthesizer_node",
        "status": "running",
        "message": f"Synthesizing {len(facts)} facts..."
    }

    try:
        # Build facts summary
        facts_summary = "\n\n".join([
            f"Fact: {f.fact}\nSource: {f.source_url}\nConfidence: {f.confidence}"
            for f in facts[:20]
        ])

        prompt = f"{SYNTHESIZER_PROMPT}\n\nResearch question: {state['user_query']}\n\n"
        prompt += f"Extracted facts:\n{facts_summary}"

        response = await llm.ainvoke(prompt)
        content = response.content

        try:
            result = json.loads(content)
            synthesis = result.get("synthesis", "")
            contradictions_data = result.get("contradictions", [])
        except json.JSONDecodeError:
            response = await llm.ainvoke(prompt + "\n\nRespond with valid JSON only.")
            result = json.loads(response.content)
            synthesis = result.get("synthesis", "")
            contradictions_data = result.get("contradictions", [])

        contradictions = [
            Contradiction(**c) for c in contradictions_data
        ]

        done_event = {
            "node": "synthesizer_node",
            "status": "done",
            "message": "Synthesis complete",
            "synthesis": synthesis[:100] + "..."
        }

        return {
            "synthesis": synthesis,
            "contradictions": contradictions,
            "events": [running_event, done_event]
        }

    except Exception as e:
        error_event = {
            "node": "synthesizer_node",
            "status": "error",
            "message": f"Synthesis failed: {str(e)}"
        }
        return {
            "synthesis": "Error during synthesis.",
            "contradictions": [],
            "events": [running_event, error_event]
        }

async def critic_node(state: AgentState) -> dict:
    """Evaluate research quality and decide if re-planning is needed."""
    replan_count = state.get("replan_count", 0)

    running_event = {
        "node": "critic_node",
        "status": "running",
        "message": "Evaluating research quality..."
    }

    try:
        prompt = f"{CRITIC_PROMPT}\n\nResearch question: {state['user_query']}\n\n"
        prompt += f"Synthesis: {state.get('synthesis', '')[:2000]}\n\n"
        prompt += f"Number of facts: {len(state.get('extracted_facts', []))}\n"
        prompt += f"Number of contradictions: {len(state.get('contradictions', []))}\n"
        prompt += f"Previous re-plan count: {replan_count}"

        response = await llm.ainvoke(prompt)
        content = response.content

        try:
            result = json.loads(content)
            confidence_score = result.get("confidence_score", 0.5)
            coverage_gaps = result.get("coverage_gaps", [])
            needs_replan = result.get("needs_replan", False)
        except json.JSONDecodeError:
            response = await llm.ainvoke(prompt + "\n\nRespond with valid JSON only.")
            result = json.loads(response.content)
            confidence_score = result.get("confidence_score", 0.5)
            coverage_gaps = result.get("coverage_gaps", [])
            needs_replan = result.get("needs_replan", False)

        # Hard cap on re-plans
        if needs_replan and replan_count >= 2:
            needs_replan = False

        confidence_label = "High" if confidence_score > 0.8 else "Medium" if confidence_score > 0.6 else "Low"
        done_event = {
            "node": "critic_node",
            "status": "done",
            "message": f"Quality: {confidence_label} ({confidence_score:.2f})"
        }

        return {
            "confidence_score": confidence_score,
            "coverage_gaps": coverage_gaps,
            "needs_replan": needs_replan,
            "replan_count": replan_count + 1,
            "events": [running_event, done_event]
        }

    except Exception as e:
        error_event = {
            "node": "critic_node",
            "status": "error",
            "message": f"Criticism failed: {str(e)}"
        }
        return {
            "confidence_score": 0.5,
            "coverage_gaps": [],
            "needs_replan": False,
            "replan_count": replan_count,
            "events": [running_event, error_event]
        }

async def reporter_node(state: AgentState) -> dict:
    """Generate the final structured report."""
    running_event = {
        "node": "reporter_node",
        "status": "running",
        "message": "Generating final report..."
    }

    try:
        prompt = f"{REPORTER_PROMPT}\n\nResearch question: {state['user_query']}\n\n"
        prompt += f"Synthesis: {state.get('synthesis', '')[:3000]}\n\n"

        # Add key facts
        facts = state.get("extracted_facts", [])[:15]
        if facts:
            prompt += "Key facts:\n"
            for f in facts:
                prompt += f"- {f.fact} (confidence: {f.confidence})\n"

        # Add contradictions
        contradictions = state.get("contradictions", [])
        if contradictions:
            prompt += f"\nContradictions found: {len(contradictions)}\n"

        response = await llm.ainvoke(prompt)
        content = response.content

        try:
            result = json.loads(content)
            sections_data = result.get("sections", [])
        except json.JSONDecodeError:
            response = await llm.ainvoke(prompt + "\n\nRespond with valid JSON only.")
            result = json.loads(response.content)
            sections_data = result.get("sections", [])

        sections = [ReportSection(**s) for s in sections_data]

        done_event = {
            "node": "reporter_node",
            "status": "done",
            "message": f"Report generated with {len(sections)} sections"
        }

        return {
            "report": sections,
            "overall_confidence": state.get("confidence_score", 0.5),
            "events": [running_event, done_event]
        }

    except Exception as e:
        error_event = {
            "node": "reporter_node",
            "status": "error",
            "message": f"Report generation failed: {str(e)}"
        }
        # Return minimal fallback report
        fallback_section = ReportSection(
            heading="Research Summary",
            content=f"Research was conducted on: {state['user_query']}\n\nDue to an error, the full report could not be generated. Key findings from the synthesis: {state.get('synthesis', 'N/A')}",
            confidence=0.3,
            citations=[]
        )
        return {
            "report": [fallback_section],
            "overall_confidence": 0.3,
            "events": [running_event, error_event]
        }
