# Day 1 – Introduction to Agentic AI

Exploring the behaviour of Large Language Models (LLMs) through practical experiments using Groq and LangChain.

## Activity 1: Temperature Experiment

**Objective:** Explore how temperature influences LLM response generation.

**Implementation:** Used the Groq model `openai/gpt-oss-120b` to generate Sweet Crumbs bakery taglines at two temperature settings: `0.2` and `1.2`, with three API calls for each setting.

**Observations:**
- Temperature `0.2` produced more focused and predictable responses.
- Temperature `1.2` produced more varied and creative responses.

**Key Takeaway:** Temperature controls the randomness of token selection during response generation. Lower values generally produce more consistent outputs, while higher values allow greater variation. Temperature does not directly determine factual accuracy.

## Activity 2: Hallucination Experiment

**Objective:** Examine how an LLM responds when relevant factual information is missing.

**Implementation:** Removed the FACTS section from the Sweet Crumbs system prompt while retaining its rules. Asked the model: *"Do you deliver to Kakinada?"*

**Observed Output:**
> I'll check with the owner and let you know right away!

**Key Takeaway:** Hallucination occurs when an LLM generates information that is incorrect or unsupported by available context. In this experiment, the model followed the provided instructions instead of inventing delivery information. Clear instructions can help reduce hallucinations, although they cannot eliminate them completely.

## Activity 3: No Memory Experiment

**Objective:** Understand whether an LLM retains information across independent API calls.

**Implementation:**
- Made two separate `llm.invoke()` calls. The first provided the name "Ravi", and the second asked the model to recall it.
- Passed both messages together in a single `llm.invoke()` call and compared the responses.

**Observations:**
- Across separate calls, the model could not recall the name because the previous message was not included in the second request.
- When both messages were passed together, the model correctly identified the name as Ravi.

**Key Takeaways:**
- LLMs are stateless by default between independent API calls.
- An LLM can use previous messages when they are included in the current request as context.
- Applications can maintain conversation history and implement memory mechanisms to provide relevant information across requests.
- As conversation history grows, token usage, processing time and cost can increase. Techniques such as summarization and trimming help manage context.

## Activity 4: Token Comparison

**Objective:** Compare token consumption for equivalent questions asked in different languages.

**Implementation:**

- Asked the same question, "What are the benefits of drinking water?", in English and Telugu.
- Used the `usage_metadata` returned by LangChain to retrieve and compare the `input_tokens` for both requests.

**Observations:**

| Language | Input Tokens |
|---|---:|
| English | 85 |
| Telugu | 100 |

- The Telugu question consumed 15 more input tokens than the English question in this experiment.
- Token consumption varies depending on the text, language, model and tokenizer.

**Key Takeaways:**

- A token is a unit of text processed by an LLM. It can represent a complete word, part of a word, punctuation or other text units.
- Input tokens represent the information sent to the model, while output tokens represent the generated response.
- Token usage affects API costs, processing time and context window limits.
- Effective prompting focuses on clarity and necessary context rather than blindly minimizing token count.

## Activity 5: Your Business – Bookstore Assistant

**Objective:** Build a simple AI-powered customer-support assistant using business-specific information and instructions.

**Implementation:**

- Created a fictional bookstore called **The Reading Nook**.
- Defined a FACTS section containing information about book categories, pricing, delivery policies and returns.
- Added a RULES section to guide the assistant's behaviour, such as not inventing book availability or prices and not guaranteeing exact delivery dates.
- Created a reusable `ask_bookstore(question)` function to handle customer queries using `llm.invoke()`.
- Tested the assistant with questions about academic books, free delivery and Harry Potter availability.

**Key Takeaways:**

- FACTS provide the information the LLM needs to answer business-related questions.
- RULES guide how the LLM should use that information and respond to customers.
- Clear instructions help reduce unsupported answers and make responses more reliable.
- Reusable functions reduce code duplication and improve maintainability.
- Order processing time and delivery time are different; processing within 2 business days does not guarantee delivery within 2 days.
- Response-length instructions help control how concise the assistant's answers should be.