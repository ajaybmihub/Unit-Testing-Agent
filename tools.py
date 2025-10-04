from langchain.tools import tool
from typing import Dict, List
import json

@tool
def analyze_code_structure(code: str) -> str:
    """
    Analyze the code structure and extract functions, classes, and methods.
    
    Args:
        code: The source code to analyze
    
    Returns:
        JSON string containing functions and classes information
    """
    from utils import CodeAnalyzer
    
    analyzer = CodeAnalyzer()
    
    functions = analyzer.extract_functions(code)
    classes = analyzer.extract_classes(code)
    
    result = {
        'functions': functions,
        'classes': classes,
        'total_testable_units': len(functions) + sum(len(c.get('methods', [])) for c in classes)
    }
    
    return json.dumps(result, indent=2)

@tool
def parse_user_story(user_story: str) -> str:
    """
    Parse user story and extract acceptance criteria and edge cases.
    
    Args:
        user_story: The user story text
    
    Returns:
        JSON string containing parsed story information
    """
    from utils import UserStoryParser
    
    parser = UserStoryParser()
    story_data = parser.parse_story(user_story)
    
    return json.dumps(story_data, indent=2)

@tool
def map_requirements_to_code(code_structure: str, story_data: str) -> str:
    """
    Map acceptance criteria to code functions/methods.
    
    Args:
        code_structure: JSON string from analyze_code_structure
        story_data: JSON string from parse_user_story
    
    Returns:
        JSON string containing requirement mappings
    """
    try:
        code = json.loads(code_structure)
        story = json.loads(story_data)
        
        mappings = []
        all_testable = code['functions'] + [
            {'name': f"{cls['name']}.{method}", 'type': 'method'}
            for cls in code['classes']
            for method in cls.get('methods', [])
        ]
        
        for criterion in story.get('acceptance_criteria', []):
            mapping = {
                'criterion': criterion,
                'mapped_functions': [func['name'] for func in all_testable[:1]],
                'testable': True
            }
            mappings.append(mapping)
        
        result = {
            'mappings': mappings,
            'coverage': len(mappings) > 0,
            'unmapped_criteria': []
        }
        
        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({'error': str(e)})

@tool
def generate_test_cases(requirement_mapping: str, test_framework: str = "pytest") -> str:
    """
    Generate test case structure based on requirement mappings.
    
    Args:
        requirement_mapping: JSON string from map_requirements_to_code
        test_framework: Testing framework to use (default: pytest)
    
    Returns:
        JSON string containing test case structures
    """
    try:
        mappings = json.loads(requirement_mapping)
        
        test_cases = []
        for mapping in mappings.get('mappings', []):
            criterion = mapping['criterion']
            functions = mapping.get('mapped_functions', [])
            
            for func in functions:
                test_case = {
                    'test_name': f"test_{func.replace('.', '_').lower()}_{len(test_cases)}",
                    'function_under_test': func,
                    'description': criterion,
                    'test_type': 'functional',
                    'framework': test_framework
                }
                test_cases.append(test_case)
        
        # Add edge case tests
        test_cases.append({
            'test_name': 'test_edge_case_empty_input',
            'function_under_test': 'various',
            'description': 'Test with empty/null inputs',
            'test_type': 'edge_case',
            'framework': test_framework
        })
        
        test_cases.append({
            'test_name': 'test_edge_case_invalid_input',
            'function_under_test': 'various',
            'description': 'Test with invalid inputs',
            'test_type': 'error_handling',
            'framework': test_framework
        })
        
        return json.dumps({'test_cases': test_cases}, indent=2)
    except Exception as e:
        return json.dumps({'error': str(e)})

@tool
def validate_test_script(test_code: str) -> str:
    """
    Validate the generated test script for syntax and import errors.
    
    Args:
        test_code: The test script code to validate
    
    Returns:
        JSON string containing validation results
    """
    from utils import TestValidator
    
    validator = TestValidator()
    
    syntax_valid, syntax_msg = validator.validate_syntax(test_code)
    imports_valid, missing_imports = validator.check_imports(test_code)
    
    result = {
        'is_runnable': syntax_valid and imports_valid,
        'syntax_valid': syntax_valid,
        'syntax_message': syntax_msg,
        'imports_valid': imports_valid,
        'missing_imports': missing_imports,
        'validation_passed': syntax_valid and imports_valid
    }
    
    return json.dumps(result, indent=2)

@tool
def detect_code_bugs(code: str, requirements: str) -> str:
    """
    Detect potential bugs by comparing code against requirements.
    
    Args:
        code: Source code to analyze
        requirements: Requirements/acceptance criteria
    
    Returns:
        JSON string containing detected bugs and recommendations
    """
    bugs = []
    
    # Check for basic error handling
    if 'try' not in code and 'except' not in code:
        bugs.append({
            'severity': 'MEDIUM',
            'type': 'Missing Error Handling',
            'description': 'Code lacks try-except blocks for error handling',
            'recommendation': 'Add try-except blocks to handle potential exceptions'
        })
    
    # Check for input validation
    if 'if' not in code or 'raise' not in code:
        bugs.append({
            'severity': 'HIGH',
            'type': 'Missing Input Validation',
            'description': 'No input validation detected',
            'recommendation': 'Add validation checks for function parameters'
        })
    
    # Check for None handling
    if 'is None' not in code and 'None' in code:
        bugs.append({
            'severity': 'MEDIUM',
            'type': 'Potential None Reference',
            'description': 'Code may not handle None values properly',
            'recommendation': 'Add None checks before using variables'
        })
    
    result = {
        'bugs_found': len(bugs),
        'bugs': bugs,
        'code_quality_score': max(0, 100 - (len(bugs) * 20))
    }
    
    return json.dumps(result, indent=2)
