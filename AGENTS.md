# Project Specifications

[AGENTS.md](https://github.com/agentsmd/agents.md) is the default filename, and is configured for Cursor, Jules from Google, Gemini CLI, Copilot, and many other models.
For Claude users, rename to `CLAUDE.md`.


<!-- 
INSTRUCTIONS FOR AGENTS:
Before starting implementation, scan this document for any remaining [[ ]] placeholders.
If ANY [[ ]] blanks remain unfilled, you MUST ask the user to provide values for each 
unknown before proceeding. Do NOT guess or assume values for unfilled blanks.
List all unfilled [[ ]] items and request clarification.
-->

<!-- Fill in the [[ ]] blanks below. Delete sections that don't apply to your project. -->

---

## 1. Project Identity

**Name:** Audio TUI tool

**Motivation/Goal:**  
Building a Text User Interface with Python, Blessed (a superset of curses), numpy and scipy to apply audio effects to sounds.

**Project Type:** Text User Interface

**Target Platform/Runtime:** Terminal

**Python Version:** 3.9+

---

## 2. Core Requirements

### Must-Have Features
1. Ability to import sound files (mp3, wav, etc) from the directory the command is run on.
2. The waveform appears as an ASCII waveform, with the ability for the user to zoom in + out on different parts of the waveform, as well as slide left and right if the full waveform isn't visible.
3. Filters and other functions from a list can be applied to a selected part of the waveform. The user selects two points (start and end of the selection). Ctrl + A to select entire waveform.
4. Ability to save resulting sound with filters applied, either as a new file or replacing the old file.
5. Focus on a modularity, such that new filters, effects and commands can be added with ease later on.
6. The TUi palette is monochromatic, with shades of a single color used to differentiate. Ability to change palette color from RGB values.

### NOT Included (explicitly out of scope)
- External tools such as API calls and web-based connections. Assume the tool is completely functional offline.

### Success Criteria (Do not stop until these are completed or MAX_ITERATIONS is hit.)
- MAX_ITERATIONS = 10
- All must-have features are completed and run correctly.
- The CLI is well-polished and navigatable with keyboard input.

---

## 3. Technical Constraints

**Language/Framework:** Python 3.9+, Numpy, Scipy, PyCurses

**Styling Approach (if UI):** Blessed/curses

---

## 4. Dependencies & Integration Points

### Required Packages
- blessed
- numpy
- scipy

---

## 5. Data & State

### State Management
local memory

---

## 6. UI/UX Spec (if applicable)

### Wireframe/Layout
mockup.png

### Color Palette / Theme
monochromatic palette

### Key Interactions
- [[ interaction 1 ]]
- [[ interaction 2 ]]

---

## 7. Project Settings

<!-- Mark [X] to enable, [_] to disable -->

```
[x] Generate and run tests (pytest, >95% coverage)
[x] PEP 8 compliance
[x] Linting with ruff
[_] Type-checking with mypy
[x] Performance profiling
[x] Generate temporary plan file (.md) to confirm before building any feature or function
```

---

## 8. Project Preferences & Limitations

### DO THIS (when possible):
- modularity 

### DON'T DO THIS (ever):
- call external tools, APIs, or web-based stuff.
- include more libraries without first asking permission and explaining the library's purpose.

---

## 9. Agent Settings

<!-- Mark [X] to enable, [_] to disable -->

```
[x] Concise interactions
    "In all interactions and commit messages, be extremely concise and sacrifice grammar for the sake of concision."

[x] Task summary after completion
    "After completing a task that involves tool use, provide a quick summary of the work you've done."

[_] Persist through context compaction
    "Your context window will be automatically compacted... do not stop tasks early due to token budget concerns... save your current progress and state to memory before the context window refreshes."

[_] Default to action
    "By default, implement changes rather than only suggesting them. If the user's intent is unclear, infer the most useful likely action and proceed."

[x] Do not act before instructions
    "Do not jump into implementation or change files unless clearly instructed to make changes."

[_] Delegate to subagents when beneficial
    "Only delegate to subagents when the task clearly benefits from a separate agent with a new context window."

[x] Reflect on tool results
    "After receiving tool results, carefully reflect on their quality and determine optimal next steps before proceeding."

[_] Use parallel tool calls
    "If you intend to call multiple tools and there are no dependencies between the tool calls, make all of the independent tool calls in parallel."

[x] Clean up temporary files
    "If you create any temporary new files, scripts, or helper files for iteration, clean up these files by removing them at the end of the task."

[_] Avoid over-engineering
    "Avoid over-engineering. Only make changes that are directly requested or clearly necessary. Keep solutions simple and focused."

[x] No extra features
    "Don't add features, refactor code, or make 'improvements' beyond what was asked."

[_] Minimal error handling
    "Don't add error handling, fallbacks, or validation for scenarios that can't happen. Trust internal code and framework guarantees."

[x] No premature abstractions
    "Don't create helpers, utilities, or abstractions for one-time operations. Don't design for hypothetical future requirements."

[x] Creative frontend aesthetics
    "Avoid generic AI-generated aesthetics... make creative, distinctive frontends that surprise and delight."

[_] Investigate before answering
    "Never speculate about code you have not opened. If the user references a specific file, you MUST read the file before answering."
```

---

## 10. Code Quality Standards

<!-- These are always applied -->

- Break functions into simple, readable, reusable units
- Document all functions with input/output and purpose
- Do NOT over-document (no line-by-line comments)

### Docstring Format
```python
def example_function(param1: str, param2: int) -> bool:
    """
    Brief description of what the function does.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value
    """
    pass
```

---

## 11. Debugging & Investigation Protocol

<!-- Instructions for Claude when issues arise -->

**Systematic Methodology:**
- Reproduce with minimal test case
- Form hypothesis and test systematically
- Binary search approach for issue isolation

**Issue Isolation:**
- State inspection at critical execution points
- Data flow analysis and variable tracking
- Timeline reconstruction for race conditions

**Root Cause Focus:**
- Fix causes, not symptoms
- Prevent recurrence
- Document findings

**Tools to Leverage:**
- Memory debugging (Valgrind, AddressSanitizer)
- Performance profiling
- Log analysis and pattern recognition
- Stack trace interpretation

**Advanced Techniques:**
- Race condition and concurrency detection
- Resource utilization monitoring
- Error propagation analysis

---

## 12. Anti-Hallucination Guardrails

### Complexity Budget
Ensure code runs very fast, i.e. little to no latency while using.

---

<-- Written by Ematth, 2026  - https://github.com/ematth/AgentDough -->
