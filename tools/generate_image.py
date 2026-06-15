"""Generate an infographic image using OpenAI (gpt-image-1) or Gemini (Imagen)."""

import argparse
import base64
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from utils import error_exit, load_env, output_result

load_env()


def generate_with_openai(prompt: str, size: str = "1024x1024") -> bytes:
    import openai

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        error_exit("OPENAI_API_KEY not set in .env")

    client = openai.OpenAI(api_key=api_key)

    response = client.images.generate(
        model="gpt-image-1",
        prompt=prompt,
        size=size,
        quality="high",
        n=1,
    )

    # gpt-image-1 returns base64
    image_b64 = response.data[0].b64_json
    if image_b64:
        return base64.b64decode(image_b64)

    # Fallback: download from URL if b64_json is absent
    import urllib.request
    with urllib.request.urlopen(response.data[0].url) as f:
        return f.read()


def generate_with_gemini(prompt: str) -> bytes:
    import google.generativeai as genai

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        error_exit("GEMINI_API_KEY not set in .env")

    genai.configure(api_key=api_key)

    # Gemini 2.0 Flash native image generation
    model = genai.GenerativeModel("gemini-2.0-flash-exp-image-generation")

    response = model.generate_content(
        contents=prompt,
        generation_config=genai.types.GenerationConfig(
            response_modalities=["IMAGE", "TEXT"],
        ),
    )

    for part in response.candidates[0].content.parts:
        if hasattr(part, "inline_data") and part.inline_data.mime_type.startswith("image/"):
            return base64.b64decode(part.inline_data.data)

    error_exit("Gemini returned no image data in the response")


def main():
    parser = argparse.ArgumentParser(description="Generate an infographic image.")
    parser.add_argument("--prompt", required=True, help="Image generation prompt describing the infographic")
    parser.add_argument(
        "--provider",
        choices=["openai", "gemini"],
        default="openai",
        help="Image provider: openai (gpt-image-1) or gemini (Gemini 2.0 Flash)",
    )
    parser.add_argument(
        "--size",
        default="1024x1024",
        help="Image size (OpenAI only): 1024x1024, 1536x1024, 1024x1536",
    )
    parser.add_argument("--output", required=True, help="Path to save the generated PNG image")
    args = parser.parse_args()

    if args.provider == "openai":
        image_bytes = generate_with_openai(args.prompt, args.size)
    else:
        image_bytes = generate_with_gemini(args.prompt)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(image_bytes)

    output_result({
        "provider": args.provider,
        "output": str(output_path),
        "size_bytes": len(image_bytes),
    })


if __name__ == "__main__":
    main()
