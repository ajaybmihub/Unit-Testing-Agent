import re
import ast
from typing import Dict, List, Tuple
import subprocess
import sys

class CodeAnalyzer:
    """Analyze code structure and extract testable components"""
    
    @staticmethod
    def extract_functions(code: str) -> List[Dict]:
        """Extract all functions from code"""
        try:
            tree = ast.parse(code)
            functions = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_info = {
                        'name': node.name,
                        'args': [arg.arg for arg in node.args.args],
                        'lineno': node.lineno,
                        'docstring': ast.get_docstring(node) or ""
                    }
                    functions.append(func_info)
            
            return functions
        except Exception as e:
            return [{"error": f"Failed to parse code: {str(e)}"}]
    
    @staticmethod
    def extract_classes(code: str) -> List[Dict]:
        """Extract all classes from code"""
        try:
            tree = ast.parse(code)
            classes = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    methods = []
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef):
                            methods.append(item.name)
                    
                    class_info = {
                        'name': node.name,
                        'methods': methods,
                        'lineno': node.lineno,
                        'docstring': ast.get_docstring(node) or ""
                    }
                    classes.append(class_info)
            
            return classes
        except Exception as e:
            return [{"error": f"Failed to parse code: {str(e)}"}]

class TestValidator:
    """Validate generated test scripts"""
    
    @staticmethod
    def validate_syntax(test_code: str) -> Tuple[bool, str]:
        """Check if test code has valid Python syntax"""
        try:
            ast.parse(test_code)
            return True, "Syntax is valid"
        except SyntaxError as e:
            return False, f"Syntax Error at line {e.lineno}: {e.msg}"
    
    @staticmethod
    def check_imports(test_code: str) -> Tuple[bool, List[str]]:
        """Check if all imports are available"""
        try:
            tree = ast.parse(test_code)
            imports = []
            missing = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.append(node.module)
            
            # Check if imports are available
            for imp in imports:
                try:
                    __import__(imp.split('.')[0])
                except ImportError:
                    missing.append(imp)
            
            return len(missing) == 0, missing
        except Exception as e:
            return False, [f"Error checking imports: {str(e)}"]

class UserStoryParser:
    """Parse user stories and extract acceptance criteria"""
    
    @staticmethod
    def parse_story(user_story: str) -> Dict:
        """Extract structured information from user story"""
        story_data = {
            'title': '',
            'description': '',
            'acceptance_criteria': [],
            'edge_cases': []
        }
        
        lines = user_story.strip().split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Detect sections
            if re.match(r'^(user story|title):', line, re.IGNORECASE):
                story_data['title'] = re.sub(r'^(user story|title):\s*', '', line, flags=re.IGNORECASE)
            elif re.match(r'^(description|as a):', line, re.IGNORECASE):
                story_data['description'] = re.sub(r'^(description|as a):\s*', '', line, flags=re.IGNORECASE)
                current_section = 'description'
            elif re.match(r'^acceptance criteria:', line, re.IGNORECASE):
                current_section = 'acceptance_criteria'
            elif re.match(r'^edge cases?:', line, re.IGNORECASE):
                current_section = 'edge_cases'
            elif line.startswith('-') or line.startswith('•'):
                criterion = line.lstrip('-•').strip()
                if current_section == 'acceptance_criteria':
                    story_data['acceptance_criteria'].append(criterion)
                elif current_section == 'edge_cases':
                    story_data['edge_cases'].append(criterion)
            elif current_section == 'description':
                story_data['description'] += ' ' + line
        
        return story_data