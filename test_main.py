"""
Unit tests for Ollama Chat Application
"""

import unittest
import json
import os
import tempfile
from unittest.mock import Mock, patch, MagicMock
import sys
import tkinter as tk
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import OllamaClient, ChatApplication


class TestOllamaClient(unittest.TestCase):
    """Test cases for OllamaClient class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.client = OllamaClient()
        
    def test_initialization(self):
        """Test client initialization"""
        self.assertEqual(self.client.base_url, "http://localhost:11434")
        self.assertIsNotNone(self.client.model)
        self.assertEqual(len(self.client.conversation_history), 0)
    
    def test_clear_history(self):
        """Test clearing conversation history"""
        # Add some messages to history
        self.client.conversation_history = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"}
        ]
        
        self.client.clear_history()
        self.assertEqual(len(self.client.conversation_history), 0)
    
    def test_get_history(self):
        """Test getting conversation history"""
        test_history = [
            {"role": "user", "content": "Test message"},
            {"role": "assistant", "content": "Test response"}
        ]
        self.client.conversation_history = test_history
        
        history = self.client.get_history()
        self.assertEqual(history, test_history)
    
    @patch('requests.post')
    def test_send_message_success(self, mock_post):
        """Test successful message sending"""
        # Mock successful API response
        mock_response = Mock()
        mock_response.json.return_value = {"response": "Hello! How can I help you?"}
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response
        
        response = self.client.send_message("Hello")
        
        self.assertEqual(response, "Hello! How can I help you?")
        self.assertEqual(len(self.client.conversation_history), 2)
        self.assertEqual(self.client.conversation_history[0]["content"], "Hello")
        self.assertEqual(self.client.conversation_history[1]["content"], "Hello! How can I help you?")
    
    @patch('requests.post')
    def test_send_message_failure(self, mock_post):
        """Test message sending failure"""
        # Mock API error
        mock_post.side_effect = Exception("Connection error")
        
        response = self.client.send_message("Hello")
        
        self.assertIn("Error communicating with Ollama", response)
    
    def test_build_context(self):
        """Test context building from history"""
        self.client.conversation_history = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"},
            {"role": "user", "content": "How are you?"}
        ]
        
        context = self.client._build_context()
        
        self.assertIn("Hello", context)
        self.assertIn("Hi there!", context)
        # The last message shouldn't be in context (it's the current one)
        self.assertNotIn("How are you?", context)
    
    def test_save_conversation(self):
        """Test saving conversation to file"""
        self.client.conversation_history = [
            {"role": "user", "content": "Test save"},
            {"role": "assistant", "content": "Save successful"}
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_path = f.name
        
        try:
            self.client.save_conversation(temp_path)
            
            # Verify file contents
            with open(temp_path, 'r') as f:
                data = json.load(f)
            
            self.assertEqual(data["model"], self.client.model)
            self.assertEqual(len(data["messages"]), 2)
            self.assertEqual(data["messages"][0]["content"], "Test save")
        finally:
            os.unlink(temp_path)
    
    def test_load_conversation(self):
        """Test loading conversation from file"""
        test_data = {
            "model": "test-model",
            "timestamp": "2024-01-01T00:00:00",
            "messages": [
                {"role": "user", "content": "Loaded message"},
                {"role": "assistant", "content": "Loaded response"}
            ]
        }
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            json.dump(test_data, f)
            temp_path = f.name
        
        try:
            data = self.client.load_conversation(temp_path)
            
            self.assertEqual(len(self.client.conversation_history), 2)
            self.assertEqual(self.client.conversation_history[0]["content"], "Loaded message")
            self.assertEqual(data["messages"], test_data["messages"])
        finally:
            os.unlink(temp_path)


class TestChatApplication(unittest.TestCase):
    """Test cases for ChatApplication GUI"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.root = tk.Tk()
        self.app = ChatApplication(self.root)
    
    def tearDown(self):
        """Clean up after tests"""
        self.root.destroy()
    
    def test_initialization(self):
        """Test application initialization"""
        self.assertIsNotNone(self.app.client)
        self.assertIsNotNone(self.app.chat_display)
        self.assertIsNotNone(self.app.input_field)
        self.assertIsNotNone(self.app.send_btn)
    
    def test_display_message(self):
        """Test message display functionality"""
        self.app._display_message("user", "Test message")
        
        content = self.app.chat_display.get("1.0", tk.END)
        self.assertIn("Test message", content)
        self.assertIn("You:", content)
    
    def test_clear_chat_functionality(self):
        """Test clear chat functionality"""
        # Add some messages
        self.app._display_message("user", "Message 1")
        self.app._display_message("assistant", "Response 1")
        
        # Mock the messagebox to return Yes
        with patch('tkinter.messagebox.askyesno', return_value=True):
            self.app._clear_chat()
        
        content = self.app.chat_display.get("1.0", tk.END).strip()
        # After clearing, should only have the new welcome message
        self.assertIn("Chat cleared", content)
        self.assertEqual(len(self.app.client.conversation_history), 0)
    
    def test_send_message_empty(self):
        """Test sending empty message"""
        self.app.input_field.insert(0, "")
        self.app._send_message()
        
        # Should not add empty message to display
        content = self.app.chat_display.get("1.0", tk.END)
        self.assertNotIn("You: \n", content)
    
    @patch('main.threading.Thread')
    def test_send_message_with_content(self, mock_thread):
        """Test sending message with content"""
        # Insert message
        self.app.input_field.insert(0, "Hello AI")
        
        # Send message
        self.app._send_message()
        
        # Check if input was cleared
        self.assertEqual(self.app.input_field.get(), "")
        
        # Check if message was displayed
        content = self.app.chat_display.get("1.0", tk.END)
        self.assertIn("Hello AI", content)
        
        # Check if thread was started
        mock_thread.assert_called_once()
    
    def test_status_updates(self):
        """Test status bar updates"""
        initial_status = self.app.status_var.get()
        self.assertEqual(initial_status, "Ready")
        
        # Simulate sending message
        self.app.input_field.insert(0, "Test")
        with patch('main.threading.Thread'):
            self.app._send_message()
        
        # Status should change
        self.assertEqual(self.app.status_var.get(), "AI is thinking...")


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete application"""
    
    @patch('requests.post')
    def test_full_conversation_flow(self, mock_post):
        """Test a complete conversation flow"""
        # Setup mock responses
        mock_response = Mock()
        mock_response.json.return_value = {"response": "I'm doing well, thank you!"}
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response
        
        # Create client
        client = OllamaClient()
        
        # Send multiple messages
        response1 = client.send_message("Hello")
        response2 = client.send_message("How are you?")
        
        # Check conversation history
        history = client.get_history()
        self.assertEqual(len(history), 4)  # 2 user messages + 2 assistant responses
        
        # Save and load conversation
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_path = f.name
        
        try:
            client.save_conversation(temp_path)
            
            # Create new client and load
            new_client = OllamaClient()
            new_client.load_conversation(temp_path)
            
            # Verify history is preserved
            self.assertEqual(len(new_client.get_history()), 4)
        finally:
            os.unlink(temp_path)


def run_tests():
    """Run all tests and return results"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestOllamaClient))
    suite.addTests(loader.loadTestsFromTestCase(TestChatApplication))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    return result


if __name__ == "__main__":
    run_tests()
