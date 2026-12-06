import os

import streamlit as st


TASK_TEMPLATES = {
    "Blog writing": (
        "Write a helpful, engaging blog post about the topic provided. "
        "Include a clear title, introduction, organized sections, and conclusion."
    ),
    "Email drafting": (
        "Draft a clear, professional email using the provided details. "
        "Include a subject line, appropriate greeting, and polite sign-off."
    ),
    "Code explanation": (
        "Explain the provided code for a learner. Describe its purpose, "
        "how the important parts work, and any notable assumptions."
    ),
    "Social media post": (
        "Create an engaging, concise social media post from the provided details. "
        "Use a suitable tone and add relevant hashtags when appropriate."
    ),
}

FORMAT_INSTRUCTIONS = {
    "Plain text": "Return plain text without Markdown syntax.",
    "Markdown": "Format the response using clear, readable Markdown.",
    "HTML": (
        "Return a safe HTML fragment using appropriate semantic tags. "
        "Do not include <html>, <head>, or <body> tags."
    ),
}


def generate_with_openai(prompt: str, api_key: str, temperature: float) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
    )
    return response.choices[0].message.content or "No text was returned."


def generate_with_gemini(prompt: str, api_key: str, temperature: float) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=temperature),
    )
    return response.text or "No text was returned."


def generate_demo(task: str, user_input: str, output_format: str, temperature: float) -> str:
    """Create an offline sample without calling a paid API."""
    creativity = "concise and factual" if temperature < 0.4 else "engaging and varied" if temperature < 0.8 else "creative and expressive"

    if task == "Blog writing":
        body = (
            f"# Sample Blog Post: {user_input.strip()}\n\n"
            "## Introduction\n"
            f"This blog explores **{user_input.strip()}** and explains why it is worth understanding.\n\n"
            "## Key Points\n"
            "- Start with a clear idea and useful context.\n"
            "- Explain the topic in simple, structured sections.\n"
            "- Support the explanation with practical examples.\n\n"
            "## Conclusion\n"
            "Understanding the topic helps readers make better decisions and apply new ideas confidently."
        )
    elif task == "Email drafting":
        body = (
            "**Subject:** Request regarding the provided topic\n\n"
            "Dear Recipient,\n\n"
            f"I am writing about {user_input.strip()} and would appreciate a response at your convenience.\n\n"
            "Please let me know if you require any additional information or have questions.\n\n"
            "Kind regards,\n"
            "Your Name"
        )
    elif task == "Code explanation":
        body = (
            "# Code Explanation\n\n"
            "This code begins with its required input or setup. It then performs the main operation, "
            "produces a result, and may return or display that result.\n\n"
            "## Important parts\n"
            "- Variables store values used while the program runs.\n"
            "- Functions organize a task into reusable steps.\n"
            "- Conditions and loops control the program's flow.\n\n"
            f"**Sample code input:**\n```text\n{user_input.strip()}\n```"
        )
    else:
        body = (
            f"✨ {user_input.strip()}\n\n"
            "Small ideas can create big changes. Learn, share, and keep moving forward! 🚀\n\n"
            "#AI #Writing #Learning"
        )

    if output_format == "Plain text":
        return body.replace("#", "").replace("**", "")
    if output_format == "HTML":
        plain = body.replace("#", "").replace("**", "")
        paragraphs = [part.strip() for part in plain.split("\n\n") if part.strip()]
        return "\n".join(f"<p>{paragraph.replace(chr(10), '<br>')}</p>" for paragraph in paragraphs)

    return f"_{creativity.title()} demo response_\n\n{body}"


st.set_page_config(page_title="AI Writing Assistant", page_icon="✍️")
st.title("✍️ AI Writing Assistant")
st.write(
    "Create a first draft for a blog, email, code explanation, or social media post. "
    "Review generated content before using it."
)

with st.sidebar:
    st.header("Settings")
    provider = st.selectbox("AI provider", ["Demo (no API key)", "OpenAI", "Gemini"])

    api_key = ""
    if provider != "Demo (no API key)":
        env_name = "OPENAI_API_KEY" if provider == "OpenAI" else "GEMINI_API_KEY"
        api_key = st.text_input(
            "API key",
            value=os.getenv(env_name, ""),
            type="password",
            help=f"Alternatively, set the {env_name} environment variable.",
        )
    else:
        st.info("Demo mode works without an API key or internet connection.")

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Lower values are more predictable; higher values are more varied.",
    )

task = st.selectbox("Choose a task", list(TASK_TEMPLATES))
output_format = st.selectbox("Output format", list(FORMAT_INSTRUCTIONS))
user_input = st.text_area(
    "Topic, instructions, or code",
    height=190,
    placeholder="Example: Write a friendly email asking to reschedule a meeting...",
)

if st.button("Generate draft", type="primary"):
    if provider != "Demo (no API key)" and not api_key.strip():
        st.error(f"Enter your {provider} API key in the sidebar.")
    elif not user_input.strip():
        st.error("Enter a topic, instructions, or code first.")
    else:
        try:
            if provider == "Demo (no API key)":
                answer = generate_demo(task, user_input, output_format, temperature)
            else:
                prompt = (
                    f"Task instructions:\n{TASK_TEMPLATES[task]}\n\n"
                    f"User's request or content:\n{user_input.strip()}\n\n"
                    f"Output format:\n{FORMAT_INSTRUCTIONS[output_format]}"
                )
                with st.spinner("Generating your draft..."):
                    if provider == "OpenAI":
                        answer = generate_with_openai(prompt, api_key.strip(), temperature)
                    else:
                        answer = generate_with_gemini(prompt, api_key.strip(), temperature)

            st.subheader("Generated draft")
            if output_format == "HTML":
                st.code(answer, language="html")
            else:
                st.markdown(answer)

            st.download_button(
                "Download draft",
                data=answer,
                file_name="writing_assistant_draft.txt",
                mime="text/plain",
            )
        except Exception as error:
            st.error(
                "Generation failed. Check your API key, internet connection, provider "
                f"configuration, and available billing/quota. Details: {error}"
            )
