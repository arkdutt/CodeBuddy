"""
Main entry point for CodeBuddy.

This module provides CLI access to the AI coding agent.
For web interface, use: streamlit run app.py
"""

import sys
import argparse

from agent.graph import run_agent


def main() -> None:
    """
    CLI entry point for CodeBuddy.
    
    Usage:
        python main.py "create a calculator website"
        python main.py --interactive
    """
    parser = argparse.ArgumentParser(
        description="CodeBuddy - AI-powered coding agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py "create a simple calculator website"
  python main.py --interactive
  python main.py "build a Flask todo app" --output-dir ./my_project
        """
    )
    
    parser.add_argument(
        "prompt",
        nargs="?",
        type=str,
        help="Project description prompt"
    )
    
    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    
    parser.add_argument(
        "--output-dir",
        "-o",
        type=str,
        default=None,
        help="Output directory for generated files (default: agent/generated_project)"
    )
    
    parser.add_argument(
        "--web",
        "-w",
        action="store_true",
        help="Launch Streamlit web interface"
    )
    
    args = parser.parse_args()
    
    # Launch web interface if requested
    if args.web:
        import subprocess
        print("🚀 Launching Streamlit web interface...")
        subprocess.run(["streamlit", "run", "app.py"])
        return
    
    # Interactive mode
    if args.interactive:
        print("🤖 CodeBuddy - Interactive Mode")
        print("=" * 50)
        print("Enter your project description (or 'quit' to exit):")
        
        while True:
            prompt = input("\n> ").strip()
            
            if prompt.lower() in ["quit", "exit", "q"]:
                print("👋 Goodbye!")
                break
            
            if not prompt:
                continue
            
            try:
                print("\n🔄 Processing your request...")
                result = run_agent(prompt)
                
                print("\n✅ Project generation completed!")
                print(f"\n📁 Generated files are in: agent/generated_project/")
                
                if "plan" in result:
                    plan = result["plan"]
                    print(f"\n📋 Project: {plan.name}")
                    print(f"📝 Description: {plan.description}")
                
            except Exception as e:
                print(f"\n❌ Error: {str(e)}", file=sys.stderr)
        
        return
    
    # Direct prompt mode
    if not args.prompt:
        parser.print_help()
        sys.exit(1)
    
    try:
        print("🤖 CodeBuddy - Generating Project")
        print("=" * 50)
        print(f"📝 Prompt: {args.prompt}\n")
        
        print("🔄 Processing...")
        result = run_agent(args.prompt)
        
        print("\n✅ Project generation completed!")
        print(f"\n📁 Generated files are in: agent/generated_project/")
        
        if "plan" in result:
            plan = result["plan"]
            print(f"\n📋 Project: {plan.name}")
            print(f"📝 Description: {plan.description}")
            print(f"🛠️  Tech Stack: {plan.techstack}")
            print(f"\n📂 Files created:")
            for file in plan.files:
                print(f"  - {file.path}")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

