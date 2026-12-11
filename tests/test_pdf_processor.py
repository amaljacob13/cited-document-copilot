"""Tests for PDF processor module."""

import sys
from pathlib import Path

# Add backend to Python path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from ingestion import PDFProcessor, ProcessingResult


def test_pdf_processor_basic():
    """Test basic PDF processor initialization."""
    print("=" * 70)
    print("TEST: PDF Processor Initialization")
    print("=" * 70)
    
    processor = PDFProcessor()
    print("✓ PDFProcessor initialized successfully")
    print(f"  - Min text length: {processor.min_text_length}")
    print()


def test_process_nonexistent_file():
    """Test processing a non-existent file."""
    print("=" * 70)
    print("TEST: Non-existent File Handling")
    print("=" * 70)
    
    processor = PDFProcessor()
    result = processor.process_pdf("nonexistent.pdf")
    
    assert not result.success, "Should fail for non-existent file"
    assert "not found" in result.error_message.lower()
    print("✓ Correctly handled non-existent file")
    print(f"  - Error: {result.error_message}")
    print()


def test_process_invalid_extension():
    """Test processing a file with invalid extension."""
    print("=" * 70)
    print("TEST: Invalid Extension Handling")
    print("=" * 70)
    
    processor = PDFProcessor()
    
    # Create a temporary non-PDF file
    test_file = Path("test_file.txt")
    test_file.write_text("This is not a PDF")
    
    try:
        result = processor.process_pdf(str(test_file))
        
        assert not result.success, "Should fail for non-PDF file"
        assert "invalid file type" in result.error_message.lower()
        print("✓ Correctly rejected non-PDF file")
        print(f"  - Error: {result.error_message}")
        print()
    finally:
        test_file.unlink()


def test_validate_pdf():
    """Test PDF validation."""
    print("=" * 70)
    print("TEST: PDF Validation")
    print("=" * 70)
    
    processor = PDFProcessor()
    
    # Test non-existent file
    is_valid, error = processor.validate_pdf("nonexistent.pdf")
    assert not is_valid
    print("✓ Validation correctly failed for non-existent file")
    print(f"  - Error: {error}")
    print()


def run_all_tests():
    """Run all PDF processor tests."""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 20 + "PDF PROCESSOR TESTS" + " " * 29 + "║")
    print("╚" + "=" * 68 + "╝")
    print("\n")
    
    tests = [
        test_pdf_processor_basic,
        test_process_nonexistent_file,
        test_process_invalid_extension,
        test_validate_pdf,
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            failed += 1
            print(f"✗ FAILED: {test_func.__name__}")
            print(f"  Error: {e}\n")
        except Exception as e:
            failed += 1
            print(f"✗ ERROR: {test_func.__name__}")
            print(f"  Exception: {e}\n")
    
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total:  {passed + failed}")
    print("=" * 70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
