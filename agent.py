from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from typing import Dict
import os
from dotenv import load_dotenv

# Import tools
from tools import (
    analyze_code_structure,
    parse_user_story,
    map_requirements_to_code,
    generate_test_cases,
    validate_test_script,
    detect_code_bugs
)

class UnitTestingAgent:
    """Main agent orchestrator for unit test generation using AgentExecutor"""
    
    def __init__(self):
        """Initialize the agent with Gemini API from .env file"""
        # Load environment variables from .env file
        load_dotenv()
        
        # Get API key from environment
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError(
                "GOOGLE_API_KEY not found in environment variables. "
                "Please create a .env file with GOOGLE_API_KEY=your_key_here"
            )
        
        # Initialize Gemini LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.3,
            google_api_key=api_key,
            convert_system_message_to_human=True
        )
        
        # Define all available tools
        self.tools = [
            analyze_code_structure,
            parse_user_story,
            map_requirements_to_code,
            generate_test_cases,
            validate_test_script,
            detect_code_bugs
        ]
        
        # Create the agent
        self.agent = self._create_agent()
        
        # Create AgentExecutor (properly aligned)
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            max_iterations=15,
            max_execution_time=300,
            handle_parsing_errors=True,
            return_intermediate_steps=True
        )
    
    def _create_agent(self):
        """Create the LangChain agent with proper tool calling"""
        
        system_prompt = """You are an expert Unit Testing Agent specialized in generating comprehensive test scripts.

Your primary objectives:
1. Analyze code structure to identify all testable components
2. Parse user stories to extract requirements and acceptance criteria
3. Map each requirement to specific code functions/methods
4. Generate complete, runnable test scripts with proper test cases
5. Validate generated test scripts for correctness
6. Detect bugs and provide actionable solutions

WORKFLOW TO FOLLOW:
Step 1: Use 'analyze_code_structure' tool to extract functions and classes from the provided code
Step 2: Use 'parse_user_story' tool to extract acceptance criteria from user story
Step 3: Use 'map_requirements_to_code' tool to link requirements to code components
Step 4: Use 'generate_test_cases' tool to create test case structures
Step 5: Generate the complete test script in pytest format with:
   - Proper imports (import pytest, from module import function)
   - Test class with descriptive name
   - Individual test methods for each acceptance criterion
   - Test methods for edge cases
   - Test methods for error handling
   - Proper assertions using pytest syntax
Step 6: Use 'validate_test_script' tool to check syntax and imports
Step 7: Use 'detect_code_bugs' tool to find issues in original code

IMPORTANT GUIDELINES:
- Always use the tools in the correct sequence
- Generate COMPLETE, RUNNABLE test scripts (not partial or pseudo-code)
- Include all necessary imports
- Use pytest format with proper class and method structure
- Add docstrings to test methods explaining what they test
- Include assertions for expected behavior
- Cover normal flow, edge cases, and error scenarios
- If validation finds issues, explain them clearly with solutions

Example test script structure:
```python
import pytest
from module_name import function_name

class TestFunctionName:
    '''Test suite for function_name based on user requirements'''
    
    def test_normal_case(self):
        '''Test: Normal operation with valid inputs'''
        result = function_name(valid_input)
        assert result == expected_output
    
    def test_edge_case_empty(self):
        '''Test: Handle empty input'''
        result = function_name([])
        assert result == expected_empty_result
    
    def test_error_invalid_input(self):
        '''Test: Raise error for invalid input'''
        with pytest.raises(ValueError):
            function_name(invalid_input)
```

Always provide complete, production-ready test scripts that can be run immediately.
"""
        
        # Create prompt template with proper message placeholders
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        # Create agent with tool calling capability
        agent = create_tool_calling_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        return agent
    
    def generate_tests(self, code: str, user_story: str) -> Dict:
        """
        Main method to generate unit tests using AgentExecutor
        
        Args:
            code: Source code to test
            user_story: User story with requirements
            
        Returns:
            Dictionary with success status, output, and intermediate steps
        """
        
        input_text = f"""
I need you to generate comprehensive unit tests for the following code and user story.

=== CODE TO TEST ===
```python
{code}
```

=== USER STORY / REQUIREMENTS ===
{user_story}

=== YOUR TASK ===
Please follow the complete workflow:
1. Analyze the code structure using analyze_code_structure tool
2. Parse the user story using parse_user_story tool
3. Map requirements to code using map_requirements_to_code tool
4. Generate test cases using generate_test_cases tool
5. Create a COMPLETE, RUNNABLE pytest test script with:
   - All necessary imports
   - Proper test class structure
   - Test methods for each acceptance criterion
   - Edge case tests
   - Error handling tests
   - Proper assertions
6. Validate the test script using validate_test_script tool
7. Detect any bugs in the original code using detect_code_bugs tool

Provide the final test script as a complete Python file that can be executed immediately.
If there are any issues with the original code, explain them clearly.
"""
        
        try:
            # Execute agent using AgentExecutor
            result = self.agent_executor.invoke({
                "input": input_text
            })
            
            return {
                'success': True,
                'output': result['output'],
                'intermediate_steps': result.get('intermediate_steps', []),
                'steps_count': len(result.get('intermediate_steps', []))
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'output': f"Error generating tests: {str(e)}\n\nPlease check your .env file and ensure GOOGLE_API_KEY is set correctly."
            }
    
    def analyze_only(self, code: str) -> Dict:
        """
        Analyze code structure and detect bugs without generating tests
        
        Args:
            code: Source code to analyze
            
        Returns:
            Dictionary with analysis results
        """
        input_text = f"""
Analyze the following code and provide:
1. Code structure analysis (functions, classes, methods)
2. Potential bugs and issues
3. Code quality assessment
4. Recommendations for improvement

CODE:
```python
{code}
```

Use the analyze_code_structure and detect_code_bugs tools to provide comprehensive analysis.
"""
        
        try:
            result = self.agent_executor.invoke({
                "input": input_text
            })
            
            return {
                'success': True,
                'output': result['output'],
                'intermediate_steps': result.get('intermediate_steps', [])
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'output': f"Error analyzing code: {str(e)}"
            }
