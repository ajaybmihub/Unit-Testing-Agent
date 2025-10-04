import streamlit as st
import json
from typing import Dict, Any
import time
from agent import UnitTestingAgent

# Configure Streamlit page
st.set_page_config(
    page_title="Unit Testing AI Agent",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #ff6b35;
        border-bottom: 2px solid #ff6b35;
        padding-bottom: 0.5rem;
        margin: 1.5rem 0 1rem 0;
    }
    
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .info-box {
        background-color: #cce6ff;
        border: 1px solid #99d6ff;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .step-container {
        background-color: #f8f9fa;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
    
    .metric-card {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 0.5rem 0;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    """Initialize session state variables"""
    if 'agent' not in st.session_state:
        st.session_state.agent = None
    if 'test_results' not in st.session_state:
        st.session_state.test_results = None
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    if 'processing' not in st.session_state:
        st.session_state.processing = False
    if 'last_code' not in st.session_state:
        st.session_state.last_code = ""
    if 'last_story' not in st.session_state:
        st.session_state.last_story = ""

@st.cache_resource
def load_agent():
    """Load and cache the Unit Testing Agent"""
    try:
        return UnitTestingAgent()
    except Exception as e:
        st.error(f"Failed to load agent: {str(e)}")
        return None

def display_json_data(data: Dict, title: str = "Data"):
    """Display JSON data in a formatted, expandable way"""
    with st.expander(f"📋 {title}", expanded=False):
        st.json(data)

def display_intermediate_steps(steps: list):
    """Display intermediate steps in a structured format"""
    if not steps:
        return
    
    st.markdown('<div class="section-header">🔄 Processing Steps</div>', unsafe_allow_html=True)
    
    for i, step in enumerate(steps, 1):
        action = step[0]
        observation = step[1]
        
        with st.expander(f"Step {i}: {action.tool}", expanded=False):
            st.markdown("**Tool Input:**")
            if hasattr(action, 'tool_input'):
                st.code(str(action.tool_input), language="json")
            else:
                st.code(str(action), language="text")
            st.markdown("**Tool Output:**")
            st.text_area("Output", str(observation), height=150, disabled=True, key=f"step_{i}")

def format_test_script(output: str) -> str:
    """Extract and format the test script from agent output"""
    lines = output.split('\n')
    in_code_block = False
    test_script_lines = []
    
    for line in lines:
        if line.strip().startswith('```') and not in_code_block:
            in_code_block = True
            continue
        elif line.strip() == '```' and in_code_block:
            break
        elif in_code_block:
            test_script_lines.append(line)
    
    if test_script_lines:
        return '\n'.join(test_script_lines)
    
    # If no code block found, try to extract pytest-like content
    pytest_lines = []
    for line in lines:
        if any(keyword in line for keyword in ['import pytest', 'def test_', 'assert ', 'class Test']):
            pytest_lines.append(line)
    
    if pytest_lines:
        return '\n'.join(pytest_lines)
    
    return output

def get_sample_inputs():
    """Return sample code and user story for demonstration"""
    sample_code = """def add_numbers(a, b):
    \"\"\"Add two numbers together\"\"\"
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise TypeError("Both arguments must be numbers")
    return a + b

def divide_numbers(a, b):
    \"\"\"Divide two numbers\"\"\"
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b

def calculate_discount(price, discount_percent):
    \"\"\"Calculate discounted price\"\"\"
    if price < 0:
        raise ValueError("Price cannot be negative")
    if discount_percent < 0 or discount_percent > 100:
        raise ValueError("Discount must be between 0 and 100")
    return price * (1 - discount_percent / 100)"""
    
    sample_story = """User Story: Mathematical Calculator Functions
Description: As a developer, I need reliable mathematical functions for basic arithmetic operations in my application.

Acceptance Criteria:
- Functions should perform correct mathematical operations
- Functions should handle integer and float inputs properly
- Functions should raise appropriate errors for invalid inputs
- Division function should prevent division by zero
- Discount function should validate price and percentage ranges
- All functions should return accurate numeric results

Edge Cases:
- Test with zero values
- Test with negative numbers
- Test with very large numbers
- Test with decimal precision
- Test boundary conditions (0%, 100% discount)
- Test invalid input types (strings, None, lists)

Error Handling Requirements:
- TypeError for non-numeric inputs
- ValueError for invalid ranges
- Clear error messages for troubleshooting"""
    
    return sample_code, sample_story

def main():
    """Main application function"""
    init_session_state()
    
    # App Header
    st.markdown('<div class="main-header">🧪 Unit Testing AI Agent</div>', unsafe_allow_html=True)
    st.markdown("**Generate comprehensive unit tests using AI-powered analysis**")
    
    # Sidebar Configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Agent Status
        if st.session_state.agent is None:
            with st.spinner("Loading AI Agent..."):
                st.session_state.agent = load_agent()
        
        if st.session_state.agent:
            st.success("✅ Agent loaded successfully")
            st.info("🤖 Google Gemini AI Ready")
        else:
            st.error("❌ Agent failed to load")
            st.error("Please check your .env file and GOOGLE_API_KEY")
            st.code("# Create .env file with:\nGOOGLE_API_KEY=your_key_here")
            return
        
        st.divider()
        
        # Operation Mode
        operation_mode = st.radio(
            "**Select Operation Mode:**",
            ["🧪 Generate Tests", "🔍 Analyze Code Only"],
            help="Choose whether to generate tests or just analyze code structure"
        )
        
        st.divider()
        
        # Quick Actions
        st.subheader("⚡ Quick Actions")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ Clear", type="secondary", use_container_width=True):
                st.session_state.test_results = None
                st.session_state.analysis_results = None
                st.rerun()
        
        with col2:
            sample_code, sample_story = get_sample_inputs()
            if st.button("📝 Sample", type="secondary", use_container_width=True):
                st.session_state.last_code = sample_code
                st.session_state.last_story = sample_story
                st.rerun()
        
        # Processing Status
        if st.session_state.processing:
            st.warning("🔄 Processing in progress...")
            st.progress(0.5)
        
        # Statistics (if results available)
        if st.session_state.test_results and st.session_state.test_results.get('success'):
            st.divider()
            st.subheader("📊 Last Run Stats")
            results = st.session_state.test_results
            if 'steps_count' in results:
                st.metric("Processing Steps", results['steps_count'])
            if 'intermediate_steps' in results:
                st.metric("Tools Used", len(results['intermediate_steps']))
    
    # Main Content Area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="section-header">📝 Python Code Input</div>', unsafe_allow_html=True)
        
        code_input = st.text_area(
            "**Paste your Python code here:**",
            value=st.session_state.last_code,
            height=350,
            placeholder="def my_function(param1, param2):\n    '''Function description'''\n    # Your code here\n    return result",
            help="Enter the Python code you want to generate tests for. Include functions, classes, or methods."
        )
        
        # Code validation indicator
        if code_input.strip():
            try:
                compile(code_input, '<string>', 'exec')
                st.success("✅ Code syntax is valid")
            except SyntaxError as e:
                st.error(f"❌ Syntax Error: {e.msg} at line {e.lineno}")
            except Exception as e:
                st.warning(f"⚠️ Potential issue: {str(e)}")
    
    with col2:
        st.markdown('<div class="section-header">📋 Requirements & User Story</div>', unsafe_allow_html=True)
        
        user_story_input = st.text_area(
            "**Describe requirements, user story, or acceptance criteria:**",
            value=st.session_state.last_story,
            height=350,
            placeholder="User Story: [Title]\nDescription: [What the code should do]\n\nAcceptance Criteria:\n- [Requirement 1]\n- [Requirement 2]\n\nEdge Cases:\n- [Edge case 1]\n- [Edge case 2]",
            help="Provide detailed requirements, user stories, acceptance criteria, and edge cases for comprehensive test generation."
        )
        
        # Requirements validation
        if user_story_input.strip():
            word_count = len(user_story_input.split())
            if word_count < 10:
                st.warning("⚠️ Consider adding more detail for better test generation")
            else:
                st.success(f"✅ Requirements provided ({word_count} words)")
    
    # Action Buttons Section
    st.markdown('<div class="section-header">🚀 Actions</div>', unsafe_allow_html=True)
    
    button_col1, button_col2, button_col3, button_col4 = st.columns([2, 2, 2, 2])
    
    with button_col1:
        generate_tests = st.button(
            "🧪 Generate Unit Tests",
            type="primary",
            disabled=not (code_input.strip() and user_story_input.strip()) or st.session_state.processing,
            help="Generate comprehensive unit tests based on code and requirements",
            use_container_width=True
        )
    
    with button_col2:
        analyze_code = st.button(
            "🔍 Analyze Code Only",
            disabled=not code_input.strip() or st.session_state.processing,
            help="Analyze code structure and detect potential issues",
            use_container_width=True
        )
    
    with button_col3:
        if st.session_state.test_results and st.session_state.test_results.get('success'):
            test_script = format_test_script(st.session_state.test_results['output'])
            st.download_button(
                "📥 Download Tests",
                data=test_script,
                file_name="test_generated.py",
                mime="text/python",
                help="Download the generated test script",
                use_container_width=True
            )
        else:
            st.button("📥 Download Tests", disabled=True, use_container_width=True)
    
    with button_col4:
        if st.session_state.processing:
            st.info("🔄 Processing...")
        else:
            st.button("⏱️ Ready", disabled=True, use_container_width=True)
    
    # Store current inputs
    st.session_state.last_code = code_input
    st.session_state.last_story = user_story_input
    
    # Processing Logic
    if generate_tests and operation_mode == "🧪 Generate Tests":
        st.session_state.processing = True
        
        with st.spinner("🤖 AI Agent is generating your tests..."):
            # Progress tracking
            progress_container = st.container()
            with progress_container:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # Simulate progress updates with actual status
                for i in range(100):
                    time.sleep(0.03)  # Slightly slower for better UX
                    progress_bar.progress(i + 1)
                    if i < 20:
                        status_text.text("🔍 Analyzing code structure and extracting functions...")
                    elif i < 35:
                        status_text.text("📝 Parsing user story and acceptance criteria...")
                    elif i < 50:
                        status_text.text("🔗 Mapping requirements to code components...")
                    elif i < 70:
                        status_text.text("🧪 Generating comprehensive test cases...")
                    elif i < 85:
                        status_text.text("✅ Creating pytest script with assertions...")
                    else:
                        status_text.text("🔧 Validating test script and checking imports...")
                
                # Clear progress indicators
                progress_bar.empty()
                status_text.empty()
            
            # Generate tests
            try:
                result = st.session_state.agent.generate_tests(code_input, user_story_input)
                st.session_state.test_results = result
            except Exception as e:
                st.session_state.test_results = {
                    'success': False,
                    'error': str(e),
                    'output': f"Error during test generation: {str(e)}"
                }
        
        st.session_state.processing = False
        st.rerun()
    
    elif analyze_code and operation_mode == "🔍 Analyze Code Only":
        st.session_state.processing = True
        
        with st.spinner("🔍 Analyzing your code structure and quality..."):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i in range(100):
                time.sleep(0.02)
                progress_bar.progress(i + 1)
                if i < 40:
                    status_text.text("🔍 Extracting functions and classes...")
                elif i < 70:
                    status_text.text("🐛 Detecting potential bugs and issues...")
                else:
                    status_text.text("📊 Generating quality assessment report...")
            
            try:
                result = st.session_state.agent.analyze_only(code_input)
                st.session_state.analysis_results = result
            except Exception as e:
                st.session_state.analysis_results = {
                    'success': False,
                    'error': str(e),
                    'output': f"Error during analysis: {str(e)}"
                }
            
            progress_bar.empty()
            status_text.empty()
        
        st.session_state.processing = False
        st.rerun()
    
    # Display Results
    if operation_mode == "🧪 Generate Tests" and st.session_state.test_results:
        display_test_results(st.session_state.test_results)
    elif operation_mode == "🔍 Analyze Code Only" and st.session_state.analysis_results:
        display_analysis_results(st.session_state.analysis_results)

def display_test_results(results: Dict[str, Any]):
    """Display test generation results"""
    st.markdown('<div class="section-header">📊 Test Generation Results</div>', unsafe_allow_html=True)
    
    if results['success']:
        st.markdown('<div class="success-box">✅ <strong>Unit tests generated successfully!</strong></div>', unsafe_allow_html=True)
        
        # Extract and display test script
        test_script = format_test_script(results['output'])
        
        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs(["🧪 Generated Tests", "📋 Full Output", "🔄 Processing Steps"])
        
        with tab1:
            st.subheader("Generated Test Script")
            if test_script and len(test_script.strip()) > 50:
                st.code(test_script, language="python")
                
                # Test script metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    test_count = test_script.count('def test_')
                    st.metric("Test Methods", test_count)
                with col2:
                    assertion_count = test_script.count('assert ')
                    st.metric("Assertions", assertion_count)
                with col3:
                    lines_count = len(test_script.split('\n'))
                    st.metric("Lines of Code", lines_count)
            else:
                st.warning("⚠️ No properly formatted test script found in output")
                st.code(results['output'][:1000] + "..." if len(results['output']) > 1000 else results['output'])
        
        with tab2:
            st.subheader("Complete Agent Output")
            st.text_area("Full Response", results['output'], height=400, disabled=True)
        
        with tab3:
            if 'intermediate_steps' in results and results['intermediate_steps']:
                display_intermediate_steps(results['intermediate_steps'])
                st.metric("Processing Steps Completed", len(results['intermediate_steps']))
            else:
                st.info("No intermediate steps recorded for this run")
    
    else:
        st.markdown(f'<div class="error-box">❌ <strong>Error:</strong> {results.get("error", "Unknown error occurred")}</div>', unsafe_allow_html=True)
        
        # Error details and troubleshooting
        if 'output' in results:
            with st.expander("🔧 Error Details & Troubleshooting", expanded=True):
                st.text_area("Error Details:", results['output'], height=200, disabled=True)
                
                st.markdown("**Common Solutions:**")
                st.markdown("""
                - Ensure your `.env` file contains a valid `GOOGLE_API_KEY`
                - Check that your code has valid Python syntax
                - Verify your internet connection for API access
                - Try with simpler code first to test the connection
                - Check if your API key has proper permissions
                """)

def display_analysis_results(results: Dict[str, Any]):
    """Display code analysis results"""
    st.markdown('<div class="section-header">🔍 Code Analysis Results</div>', unsafe_allow_html=True)
    
    if results['success']:
        st.markdown('<div class="success-box">✅ <strong>Code analysis completed successfully!</strong></div>', unsafe_allow_html=True)
        
        # Create tabs for analysis results
        tab1, tab2 = st.tabs(["📊 Analysis Report", "🔄 Processing Steps"])
        
        with tab1:
            st.subheader("Code Quality & Structure Analysis")
            
            # Try to extract structured information from analysis
            analysis_text = results['output']
            
            # Display the analysis in a formatted way
            st.text_area("Analysis Results:", analysis_text, height=500, disabled=True)
            
            # Look for key metrics in the output
            if 'bugs_found' in analysis_text.lower():
                st.subheader("🐛 Issues Detected")
                # Extract bug information if available
                bug_section = analysis_text[analysis_text.lower().find('bugs'):] if 'bugs' in analysis_text.lower() else ""
                if bug_section:
                    st.text(bug_section[:500] + "..." if len(bug_section) > 500 else bug_section)
        
        with tab2:
            if 'intermediate_steps' in results and results['intermediate_steps']:
                display_intermediate_steps(results['intermediate_steps'])
            else:
                st.info("No intermediate steps recorded for this analysis")
    
    else:
        st.markdown(f'<div class="error-box">❌ <strong>Analysis Error:</strong> {results.get("error", "Unknown error occurred")}</div>', unsafe_allow_html=True)
        
        if 'output' in results:
            with st.expander("🔧 Error Details", expanded=True):    
                st.text_area("Error Details:", results['output'], height=200, disabled=True)

# App Footer
def display_footer():
    """Display app footer with information"""
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.9rem; margin-top: 2rem;">
        🧪 <strong>Unit Testing AI Agent</strong> | Built with Streamlit & LangChain | Powered by Google Gemini<br>
        💡 <em>Generate comprehensive unit tests with AI-powered analysis</em>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
    display_footer()
