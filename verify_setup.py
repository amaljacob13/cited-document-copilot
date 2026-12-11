#!/usr/bin/env python3
"""
Verify Document Copilot Setup
Checks all required packages and their versions.
"""

import sys
from typing import List, Tuple

def check_package(module_name: str, display_name: str) -> Tuple[bool, str]:
    """Check if a package is installed and return its version."""
    try:
        module = __import__(module_name)
        version = getattr(module, '__version__', 'unknown')
        return True, version
    except ImportError:
        return False, 'NOT INSTALLED'

def main():
    """Main verification routine."""
    
    print("=" * 70)
    print("DOCUMENT COPILOT - DEPENDENCY VERIFICATION")
    print("=" * 70)
    print()
    
    # Critical packages
    critical_packages = [
        ('langchain', 'LangChain'),
        ('langgraph', 'LangGraph'),
        ('langchain_ollama', 'LangChain-Ollama Integration'),
        ('langchain_chroma', 'LangChain-ChromaDB Integration'),
        ('chromadb', 'ChromaDB'),
        ('pymupdf', 'PyMuPDF'),
        ('fastapi', 'FastAPI'),
        ('pymongo', 'PyMongo'),
        ('ollama', 'Ollama Python Client'),
    ]
    
    # Supporting packages
    supporting_packages = [
        ('uvicorn', 'Uvicorn'),
        ('pydantic', 'Pydantic'),
        ('pydantic_settings', 'Pydantic Settings'),
        ('dotenv', 'Python-dotenv'),
    ]
    
    print("CRITICAL PACKAGES")
    print("-" * 70)
    
    all_critical_ok = True
    for module_name, display_name in critical_packages:
        is_installed, version = check_package(module_name, display_name)
        status = "[OK]" if is_installed else "[MISSING]"
        print(f"{status} {display_name:40s} {version}")
        if not is_installed:
            all_critical_ok = False
    
    print()
    print("SUPPORTING PACKAGES")
    print("-" * 70)
    
    for module_name, display_name in supporting_packages:
        is_installed, version = check_package(module_name, display_name)
        status = "[OK]" if is_installed else "[MISSING]"
        print(f"{status} {display_name:40s} {version}")
    
    print()
    print("=" * 70)
    
    if all_critical_ok:
        print("SUCCESS: ALL CRITICAL PACKAGES INSTALLED!")
        print()
        print("Next steps:")
        print("  1. Configure .env file with your settings")
        print("  2. Start MongoDB (if using local instance)")
        print("  3. Verify Ollama is running: ollama run llama3.1:8b")
        print("  4. Begin implementing the ingestion pipeline")
        return 0
    else:
        print("ERROR: SOME CRITICAL PACKAGES ARE MISSING!")
        print()
        print("Run: pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())
