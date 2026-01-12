#!/usr/bin/env python3
"""
One-Command AI Code Generator
Usage: python ai_generate.py
Then paste your prompt and press Ctrl+D (Mac/Linux) or Ctrl+Z then Enter (Windows)
"""

import os
import sys
from openai import OpenAI
from pathlib import Path
import re

def extract_code_blocks(text):
    """Extract code blocks from markdown"""
    # Pattern to match ```language\ncode\n```
    pattern = r'```(\w+)?\n(.*?)```'
    matches = re.findall(pattern, text, re.DOTALL)
    return matches

def save_code_to_files(response_text, base_dir="generated_project"):
    """Parse response and save to appropriate files"""
    
    # Create base directory
    Path(base_dir).mkdir(exist_ok=True)
    
    # Try to find file paths in the response
    # Pattern: looking for file paths like backend/server.py or frontend/App.jsx
    lines = response_text.split('\n')
    
    current_file = None
    current_content = []
    files_created = []
    
    for line in lines:
        # Check if line indicates a file path
        if line.strip().startswith('File:') or line.strip().startswith('Path:'):
            # Save previous file if exists
            if current_file:
                save_file(base_dir, current_file, '\n'.join(current_content))
                files_created.append(current_file)
            
            # Extract new file path
            current_file = line.split(':', 1)[1].strip()
            current_content = []
        elif current_file:
            current_content.append(line)
    
    # Save last file
    if current_file:
        save_file(base_dir, current_file, '\n'.join(current_content))
        files_created.append(current_file)
    
    # If no files were detected, extract code blocks and save them
    if not files_created:
        code_blocks = extract_code_blocks(response_text)
        for i, (lang, code) in enumerate(code_blocks):
            ext = lang if lang else 'txt'
            filename = f"code_{i+1}.{ext}"
            filepath = Path(base_dir) / filename
            filepath.write_text(code)
            files_created.append(filename)
            print(f"✅ Created: {filename}")
    
    return files_created

def save_file(base_dir, filepath, content):
    """Save content to file, creating directories as needed"""
    full_path = Path(base_dir) / filepath
    full_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Clean content (remove markdown code blocks if present)
    content = content.strip()
    if content.startswith('```'):
        lines = content.split('\n')
        content = '\n'.join(lines[1:-1]) if len(lines) > 2 else content
    
    full_path.write_text(content)
    print(f"✅ Created: {filepath}")

def generate_code():
    """Main function to generate code from prompt"""
    
    # Check for API key
    api_key = os.getenv('OPENAI_API_KEY')
    
    if not api_key:
        print("❌ Error: OPENAI_API_KEY not found!")
        print("\nSet it with:")
        print("  Mac/Linux: export OPENAI_API_KEY='your-key-here'")
        print("  Windows:   set OPENAI_API_KEY=your-key-here")
        sys.exit(1)
    
    print("🤖 AI Code Generator")
    print("=" * 60)
    print("Paste your prompt below.")
    print("Press Ctrl+D (Mac/Linux) or Ctrl+Z then Enter (Windows) when done.")
    print("=" * 60)
    print()
    
    # Read multi-line input
    try:
        prompt = sys.stdin.read().strip()
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
        sys.exit(0)
    
    if not prompt:
        print("❌ No prompt provided!")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🚀 Generating code with GPT-4o...")
    print("=" * 60)
    
    # Initialize OpenAI client
    client = OpenAI(api_key=api_key)
    
    try:
        # Create enhanced prompt for better file generation
        enhanced_prompt = f"""
{prompt}

IMPORTANT: For each file you create, use this format:
File: path/to/filename.ext
```language
[code here]
```

Create a complete, production-ready implementation with all necessary files.
"""
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": """You are an expert software architect and developer. 
When generating projects:
1. Create complete, production-ready code
2. Use proper project structure
3. Include all necessary files
4. Add detailed comments
5. Follow best practices
6. Format each file clearly with "File: path/to/file.ext" headers"""
                },
                {
                    "role": "user",
                    "content": enhanced_prompt
                }
            ],
            temperature=0.7,
            max_tokens=16000  # Maximum for comprehensive projects
        )
        
        response_text = response.choices[0].message.content
        
        # Print the response
        print("\n" + "=" * 60)
        print("📝 GENERATED CODE:")
        print("=" * 60)
        print(response_text)
        print("\n" + "=" * 60)
        
        # Statistics
        print(f"✅ Generation complete!")
        print(f"📊 Tokens used: {response.usage.total_tokens}")
        print(f"💰 Estimated cost: ${response.usage.total_tokens * 0.00001:.4f}")
        
        # Ask to save
        print("\n" + "=" * 60)
        save_choice = input("💾 Save generated code to files? (y/n): ").strip().lower()
        
        if save_choice == 'y':
            project_name = input("Enter project folder name (default: generated_project): ").strip()
            if not project_name:
                project_name = "generated_project"
            
            print(f"\n📁 Creating project in: {project_name}/")
            files_created = save_code_to_files(response_text, project_name)
            
            if files_created:
                print(f"\n🎉 Success! Created {len(files_created)} files in {project_name}/")
                print("\n📋 Next steps:")
                print(f"1. cd {project_name}")
                print("2. Review the generated files")
                print("3. Install dependencies")
                print("4. Run the application")
            else:
                # Save as single file if no structure detected
                filepath = Path(project_name) / "generated_code.txt"
                filepath.parent.mkdir(exist_ok=True)
                filepath.write_text(response_text)
                print(f"\n💾 Saved to: {filepath}")
        else:
            print("\n✅ Code displayed but not saved")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    generate_code()